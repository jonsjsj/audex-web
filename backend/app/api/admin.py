"""Self-update — the Settings page's "Update now" button.

A running container can't safely replace itself mid-sequence: the moment it
stops ITSELF, the process carrying out the rest of the steps (rm, create,
start) dies with it. So this pulls the new image, then hands the actual
stop/remove/recreate/start off to a short-lived helper container — spawned
via the Docker socket, outside audex-web's own process tree, so it survives
audex-web going down mid-swap.

Needs the host's own Docker socket bind-mounted into THIS container (see
docker-compose.yml's `docker_sock` bind) — a clean 400 when it isn't, not a
crash. Homelab-scale trust model: this app has no separate admin role, so
any signed-in person can trigger it, same as every other write endpoint here.
"""
import asyncio
import json
import os
import re
import socket
import time

import httpx
from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import get_current_identity
from app.core import activity
from app.core.config import settings

router = APIRouter(prefix="/api/admin", tags=["admin"])


def is_update_admin(identity) -> bool:
    """Whether this person may run the self-update. The update talks to the host's
    Docker socket, which is root on that host, so when UPDATE_ADMINS is set only the
    names in it qualify (matched against the ABS username and the email, case ignored)."""
    allowed = {a.strip().lower() for a in (settings.UPDATE_ADMINS or "").split(",") if a.strip()}
    if not allowed:
        return True
    names = {(getattr(identity, "abs_username", None) or "").lower(), (getattr(identity, "email", None) or "").lower()}
    return bool(allowed & (names - {""}))


async def require_update_admin(identity=Depends(get_current_identity)):
    if not is_update_admin(identity):
        raise HTTPException(403, "Only an update admin can update Webdex.")
    return identity

# Where the updater records its progress. Lives in the data volume so the
# freshly-recreated container can read back what its predecessor's swap did —
# the whole point of the status endpoint is to survive the restart. Plain
# space-separated text ("<state> <step> <target> <epoch>") so the helper, a
# minimal curl-image shell with no jq, can write it without JSON escaping.
_STATUS_FILE = "update_status.txt"
# Why the last attempt failed, in words (one line) — read back by the status endpoint so the Settings page can say
# WHAT went wrong instead of a step name.
_ERROR_FILE = "update_error.txt"
# An attempt that has been "in progress" this long is treated as dead (the container was replaced, or it crashed),
# so it never blocks the next try.
_STALE_AFTER_S = 15 * 60
# The running background update, held so it isn't garbage-collected mid-flight.
_running: set[asyncio.Task] = set()


def _client() -> httpx.AsyncClient:
    # The "docker" host in base_url is never actually resolved — all traffic
    # goes over the Unix socket transport instead; it just needs to be A
    # valid hostname for httpx's URL parsing. Timeout is generous: pulling a
    # fresh image can take a while and must not be cut off mid-download.
    transport = httpx.AsyncHTTPTransport(uds=settings.DOCKER_SOCK)
    return httpx.AsyncClient(transport=transport, base_url="http://docker", timeout=300)


def _status_path() -> str:
    return os.path.join(settings.DATA_DIR, _STATUS_FILE)


def _write_status(state: str, step: str, target: str) -> None:
    try:
        with open(_status_path(), "w") as f:
            f.write(f"{state} {step} {target} {int(time.time())}")
    except OSError:
        pass  # best-effort; a missing status file just reads back as "idle"


def _error_path() -> str:
    return os.path.join(settings.DATA_DIR, _ERROR_FILE)


def _write_error(message: str) -> None:
    try:
        with open(_error_path(), "w") as f:
            f.write(" ".join(message.split())[:500])
    except OSError:
        pass


def _read_error() -> str | None:
    try:
        with open(_error_path()) as f:
            return f.read().strip() or None
    except OSError:
        return None


def user_env(container_env: list[str], image_env: set[str]) -> list[str]:
    """The environment to carry into the re-created container: what the person set, not what the old image
    baked in, and never APP_VERSION (stamped at build — carrying it makes the new code report the old version)."""
    return [e for e in container_env if e not in image_env and not e.startswith("APP_VERSION=")]


async def _pull_image(client: httpx.AsyncClient, image: str, tag: str) -> None:
    """Pull an image via the Docker API, raising a DESCRIPTIVE error if the
    registry rejects it. This is the single most common self-update failure
    (private/renamed package, wrong tag, no network) and the old fire-and-forget
    helper swallowed it silently with `curl -s`, leaving the button to look
    like it worked while nothing changed. A pull error is surfaced as JSON
    lines with an `error` field even when the HTTP status is 200."""
    try:
        resp = await client.post("/images/create", params={"fromImage": image, "tag": tag})
    except httpx.HTTPError as e:
        raise HTTPException(502, f"Couldn't reach the Docker daemon to pull {image}:{tag}: {e}")
    if resp.status_code != 200:
        raise HTTPException(502, f"Docker refused to pull {image}:{tag} (HTTP {resp.status_code}): {resp.text[:300]}")
    for line in resp.text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if obj.get("error"):
            raise HTTPException(502, f"Pull of {image}:{tag} failed: {obj['error']}")


@router.get("/update/available")
async def update_available(identity=Depends(get_current_identity)):
    return {"available": os.path.exists(settings.DOCKER_SOCK) and is_update_admin(identity)}


@router.get("/update/status")
async def update_status(identity=Depends(require_update_admin)):
    result = await _update_status_raw()
    if result.get("state") in ("success", "failed"):
        step = result.get("step") or ""
        await activity.record(
            identity.id, "update", "Update result", result["state"] == "success",
            f"{'finished' if result['state'] == 'success' else 'failed at step: ' + step} (v{result.get('target') or '?'})",
            dedupe_s=3600,
        )
    return result


async def _update_status_raw():
    """The most recent self-update attempt's outcome, so the Settings page can
    show success/failure after the swap instead of guessing. `state` is one of
    idle | in_progress | success | failed; `step` names where a failure landed."""
    path = _status_path()
    if not os.path.exists(path):
        return {"state": "idle", "step": None, "target": None, "at": None}
    try:
        with open(path) as f:
            parts = f.read().strip().split()
    except OSError:
        return {"state": "idle", "step": None, "target": None, "at": None}
    state = parts[0] if len(parts) > 0 else "idle"
    step = parts[1] if len(parts) > 1 else None
    target = parts[2] if len(parts) > 2 else None
    at = int(parts[3]) if len(parts) > 3 and parts[3].isdigit() else None
    return {"state": state, "step": step, "target": target, "at": at, "error": _read_error() if state == "failed" else None}


def _parse_version(v: str) -> tuple[int, ...]:
    parts = re.findall(r"\d+", v or "")
    return tuple(int(p) for p in parts) or (0,)


def _version_newer(latest: str, current: str) -> bool:
    return _parse_version(latest) > _parse_version(current)


def _changelog_entry_for(md: str, version: str) -> str | None:
    """The one `## [x.y.z] ...` section matching `version`, body only (no
    other releases' entries leak into what the button shows)."""
    sections = re.split(r"^## \[", md, flags=re.MULTILINE)
    for section in sections[1:]:
        head, _, body = section.partition("]")
        if head.strip() == version:
            return body.strip()
    return None


@router.get("/update/check")
async def update_check(identity=Depends(get_current_identity)):
    """Compares the running version against VERSION on the repo's default
    branch — the same file CI stamps every image with (see .github/
    workflows/build.yml) — so "update available" reflects an actual newer
    release, not just "the self-update capability exists." The Settings
    button is only enabled when this says so."""
    current = settings.APP_VERSION
    base = f"https://raw.githubusercontent.com/{settings.UPDATE_REPO}/main"
    latest = None
    changelog_entry = None
    error = None  # why the check itself failed — shown instead of a misleading "up to date"
    try:
        async with httpx.AsyncClient(timeout=10, follow_redirects=True) as client:
            vr = await client.get(f"{base}/VERSION")
            if vr.status_code == 200:
                latest = vr.text.strip()
            else:
                error = f"GitHub answered {activity.describe_status(vr.status_code)} for {settings.UPDATE_REPO}/VERSION"
            if latest:
                cr = await client.get(f"{base}/CHANGELOG.md")
                if cr.status_code == 200:
                    changelog_entry = _changelog_entry_for(cr.text, latest)
    except httpx.HTTPError as e:
        error = f"Couldn't reach GitHub: {activity.describe_error(e)}"

    available = bool(latest) and _version_newer(latest, current)
    await activity.record(
        identity.id, "update", "Check for updates", error is None,
        error or (f"v{latest} is available (running v{current})" if available else f"up to date (v{current})"),
        dedupe_s=30,
    )
    return {
        "currentVersion": current,
        "latestVersion": latest,
        "updateAvailable": available,
        "changelogEntry": changelog_entry,
        "error": error,
        "checkedAt": int(time.time() * 1000),
    }


@router.post("/update")
async def trigger_update(identity=Depends(require_update_admin)):
    """Starts the update and returns AT ONCE. Downloading a new image takes a minute or more — far longer than a
    reverse proxy will hold a request open, and the page used to sit on "Updating…" with nothing to show for it
    (and give up waiting before a slow pull finished). The work runs in the background and records where it is
    (`pulling`, then the swap steps) for GET /update/status, which the Settings page watches."""
    if not os.path.exists(settings.DOCKER_SOCK):
        raise HTTPException(400, "No Docker socket mounted — can't self-update from inside the container.")
    current = await _update_status_raw()
    if current["state"] == "in_progress" and current["at"] and time.time() - current["at"] < _STALE_AFTER_S:
        return {"ok": True, "message": "An update is already running — watching it."}
    tag = settings.UPDATE_IMAGE.rpartition(":")[2] if ":" in settings.UPDATE_IMAGE else "latest"
    _write_status("in_progress", "pulling", tag)
    _write_error("")
    task = asyncio.create_task(_update_in_background(identity.id, tag))
    _running.add(task)
    task.add_done_callback(_running.discard)
    return {"ok": True, "message": "Downloading the new version…"}


async def _update_in_background(identity_id: int, tag: str) -> None:
    try:
        await _do_update()
    except HTTPException as e:
        reason = str(e.detail)
    except httpx.HTTPError as e:
        reason = activity.describe_error(e)
    except Exception as e:  # never leave the page waiting on a task that died quietly
        reason = f"{e.__class__.__name__}: {e}"
    else:
        await activity.record(identity_id, "update", "Update", True, "New image pulled; swapping the container now.")
        return
    _write_error(reason)
    if (await _update_status_raw())["state"] != "failed":  # the helper steps record their own, more exact step
        _write_status("failed", "download" if "pull" in reason.lower() else "prepare", tag)
    await activity.record(identity_id, "update", "Update", False, reason)


async def _do_update():
    if not os.path.exists(settings.DOCKER_SOCK):
        raise HTTPException(400, "No Docker socket mounted — can't self-update from inside the container.")

    name = settings.UPDATE_CONTAINER_NAME
    image, _, tag = settings.UPDATE_IMAGE.rpartition(":")
    if not image:
        image, tag = tag, "latest"

    async with _client() as client:
        # Self-inspect: clone the running container's own Env/HostConfig so
        # the helper recreates an IDENTICAL container on the new image — no
        # secrets duplicated in this code, they're read back from the
        # container that's already running with them.
        r = await client.get(f"/containers/{name}/json")
        if r.status_code != 200:
            # Not called what UPDATE_CONTAINER_NAME says (a Portainer stack names it "<stack>-<service>-1"):
            # inside a container the hostname IS its own id, so look ourselves up by that instead.
            own = await client.get(f"/containers/{socket.gethostname()}/json")
            if own.status_code == 200:
                r = own
                name = (own.json().get("Name") or name).lstrip("/")
        helper_name = f"{name}-updater"
        if r.status_code != 200:
            raise HTTPException(
                502,
                f"Couldn't find the running container named \"{name}\" "
                f"(Docker returned {r.status_code}). If your container has a different "
                f"name, set UPDATE_CONTAINER_NAME to match it.",
            )
        info = r.json()
        cfg = info.get("Config") or {}
        host_cfg = info.get("HostConfig") or {}
        binds = host_cfg.get("Binds") or []
        # The network(s) it is on matter as much as its volumes: a container on a stack/proxy network that is
        # re-created on the default bridge loses its reverse proxy and any service it reaches by name (Codex…).
        # Keep the primary network (with its service-name aliases) at create time, and re-attach any others
        # once it is running (see the helper script).
        networks = (info.get("NetworkSettings") or {}).get("Networks") or {}
        net_mode = host_cfg.get("NetworkMode") or "default"
        own_id = info.get("Id") or ""
        # Environment: only what the person SET. A container's inspected Env also contains everything its IMAGE
        # baked in (PATH, PYTHON_VERSION, and APP_VERSION — the version stamped at build). Copying those into the
        # new container overrides the NEW image's values with the old ones: the new code then ran labelled as the
        # old version, so the app kept offering the same update and looked like it couldn't update.
        image_env: set[str] = set()
        image_ref = info.get("Image")
        if image_ref:
            ir = await client.get(f"/images/{image_ref}/json")
            if ir.status_code == 200:
                image_env = set(((ir.json() or {}).get("Config") or {}).get("Env") or [])
        env = user_env(cfg.get("Env") or [], image_env)
        spec = {
            "Image": settings.UPDATE_IMAGE,
            "Env": env,
            "ExposedPorts": cfg.get("ExposedPorts") or {},
            "Labels": cfg.get("Labels") or {},
            "HostConfig": {
                "Binds": binds,
                "PortBindings": host_cfg.get("PortBindings") or {},
                "RestartPolicy": host_cfg.get("RestartPolicy") or {"Name": "unless-stopped"},
                "NetworkMode": net_mode,
                "ExtraHosts": host_cfg.get("ExtraHosts") or [],
                "Dns": host_cfg.get("Dns") or [],
            },
        }
        if net_mode not in ("default", "bridge", "host", "none") and not net_mode.startswith("container:"):
            aliases = [a for a in (networks.get(net_mode, {}).get("Aliases") or []) if a and not own_id.startswith(a)]
            spec["NetworkingConfig"] = {"EndpointsConfig": {net_mode: {"Aliases": aliases}}}
        extra_networks = [
            n for n in networks
            if n != net_mode and n not in ("bridge", "host", "none") and not net_mode.startswith("container:")
        ]

        # 1) Pull the NEW app image up front, IN THIS PROCESS, so a failed pull
        # (private/renamed package, wrong tag, no network) is reported to the
        # user right here instead of silently no-opping inside the helper. This
        # is the fix for "the button says it updated but nothing changed."
        await _pull_image(client, image, tag)

        # 2) Pull the tiny curl helper image (also checked) — POST
        # /containers/create 404s on an image that isn't already local.
        await _pull_image(client, "curlimages/curl", "latest")

        # Best-effort: a leftover helper from a previous failed attempt would
        # otherwise 409 the create below (AutoRemove normally cleans this up,
        # but don't assume it always ran).
        await client.delete(f"/containers/{helper_name}", params={"force": "true"})

        # Give the helper the same /data mount the app has, so it can write the
        # step-by-step result where the recreated container will read it back.
        # A Bind is "<source>:<target>[:opts]"; the source may be a host path
        # OR a named volume — either works as the helper's own bind source.
        data_source = None
        for b in binds:
            parts = b.split(":")
            if len(parts) >= 2 and parts[1] == settings.DATA_DIR:
                data_source = parts[0]
                break
        status_file = f"{settings.DATA_DIR}/{_STATUS_FILE}" if data_source else "/tmp/_ignore"

        _write_status("in_progress", "queued", tag)

        sock = settings.DOCKER_SOCK
        # Plain-text status ("<state> <step> <target> <epoch>") — no JSON to
        # escape in a bare curl-image shell. `curl -f` makes each step fail the
        # script on an HTTP error (the old `curl -s` swallowed them), and the
        # `|| { … }` records exactly which step broke before exiting. The image
        # is already pulled above, so the helper only does the self-recreate the
        # app can't do from inside itself.
        script = "\n".join([
            f'S="{status_file}"',
            f'w(){{ echo "$1 $2 {tag} $(date +%s)" > "$S" 2>/dev/null || true; }}',
            "sleep 2",
            "w in_progress stop",
            f"curl -fsS --unix-socket {sock} -X POST http://localhost/containers/{name}/stop || {{ w failed stop; exit 1; }}",
            "w in_progress remove",
            f"curl -fsS --unix-socket {sock} -X DELETE http://localhost/containers/{name} || {{ w failed remove; exit 1; }}",
            "w in_progress create",
            f'curl -fsS --unix-socket {sock} -X POST "http://localhost/containers/create?name={name}" -H "Content-Type: application/json" -d "$SPEC" || {{ w failed create; exit 1; }}',
            "w in_progress start",
            f"curl -fsS --unix-socket {sock} -X POST http://localhost/containers/{name}/start || {{ w failed start; exit 1; }}",
            # Re-attach the container's other networks (best-effort — the primary one is already set at create).
            *[
                f"curl -fsS --unix-socket {sock} -X POST http://localhost/networks/{n}/connect "
                f"-H 'Content-Type: application/json' -d '{{\"Container\":\"{name}\"}}' || true"
                for n in extra_networks
            ],
            "w success done",
        ])
        helper_binds = [f"{sock}:{sock}"]
        if data_source:
            helper_binds.append(f"{data_source}:{settings.DATA_DIR}")
        helper_body = {
            "Image": "curlimages/curl:latest",
            # Run as root: curlimages/curl defaults to the non-root "curl" user
            # (UID 100), which can't open the Docker socket (root:docker, mode
            # 660) — so EVERY socket call failed. The old `curl -s` swallowed
            # that (the button silently no-opped); this is the actual reason
            # self-update never worked. The app container already runs as root
            # to use the same socket, so this is no extra privilege.
            "User": "0",
            "Env": [f"SPEC={json.dumps(spec)}"],
            "Cmd": ["sh", "-c", script],
            "HostConfig": {"Binds": helper_binds, "AutoRemove": True},
        }
        cr = await client.post("/containers/create", params={"name": helper_name}, json=helper_body)
        if cr.status_code not in (200, 201):
            _write_status("failed", "helper_create", tag)
            raise HTTPException(502, f"Couldn't start the updater: {cr.text}")
        helper_id = cr.json()["Id"]
        sr = await client.post(f"/containers/{helper_id}/start")
        if sr.status_code != 204:
            _write_status("failed", "helper_start", tag)
            raise HTTPException(502, "Updater container failed to start.")

    return {"ok": True, "message": "New image pulled — swapping now. This page will briefly go offline while it restarts."}
