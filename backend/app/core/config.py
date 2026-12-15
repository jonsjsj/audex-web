"""audex-web configuration — env-driven, matching the alignment-service/Codex pattern:
no config UI in v0, edit the .env and restart. Everything the app needs to talk to
Audiobookshelf, Codex, and an OIDC identity provider lives here."""
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


def _shipped_version() -> str | None:
    """The version this build was stamped with: /app/VERSION in the image, the repo's VERSION in a checkout.
    Preferred over the APP_VERSION environment variable, which a re-created container can carry stale."""
    here = Path(__file__).resolve()
    for candidate in (here.parents[2] / "VERSION", here.parents[3] / "VERSION"):
        try:
            text = candidate.read_text().strip()
        except (OSError, IndexError):
            continue
        if text:
            return text
    return None


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_VERSION: str = "0.1.0"

    # ── Audiobookshelf — the library + progress source of truth ────────────
    ABS_URL: str = ""  # e.g. http://192.168.68.250:13378 (LAN, server-side only)

    # ── Codex — sync parity target (see the plan §4: /api/progress pushes here).
    # The instance URL is server-wide (a household shares one Codex); the token
    # is NOT — it's per-identity (Identity.codex_token_encrypted, set via
    # POST /api/auth/link/codex), same as the mobile app's own per-person
    # Settings → Codex sync. ──
    CODEX_URL: str = ""  # e.g. https://codex.bellaybestia.no

    # ── audex-align gateway (read-along maps), reached via Codex or directly ──
    ALIGN_GATEWAY_URL: str = ""  # defaults to f"{CODEX_URL}/audex/align" when blank

    # ── Session + credential encryption ─────────────────────────────────────
    SECRET_KEY: str = "change-me-dev-only"
    SESSION_COOKIE: str = "audexweb_session"
    SESSION_DAYS: int = 30
    # Cookies need Secure=false on plain-HTTP local dev; true behind HTTPS (prod).
    SESSION_COOKIE_SECURE: bool = True

    # ── OIDC (Authentik) — SSO is the default sign-in; see core/oidc.py ─────
    OIDC_ISSUER: str = ""
    OIDC_CLIENT_ID: str = ""
    OIDC_CLIENT_SECRET: str = ""
    OIDC_REDIRECT_URI: str = ""  # defaults to <origin>/api/auth/oidc/callback
    OIDC_SCOPES: str = "openid email profile"
    # LAN-direct base for server-side discovery/token/userinfo calls (avoids a
    # round-trip through the public reverse proxy for backend-to-IdP traffic).
    OIDC_INTERNAL_BASE: str = ""

    DATABASE_URL: str = "sqlite+aiosqlite:////data/audexweb.db"
    DATA_DIR: str = "/data"

    # ── Self-update (Settings → Update now) — see api/admin.py. Only works
    # when the host bind-mounts its own Docker socket in (docker-compose.yml
    # documents this); harmless/unused otherwise. This app is a single-user
    # homelab tool with no separate admin role. The socket is root on the
    # host, so UPDATE_ADMINS (comma-separated ABS usernames or emails, case
    # ignored) limits who may see and press the button. Blank keeps the old
    # behaviour: any signed-in person can.
    DOCKER_SOCK: str = "/var/run/docker.sock"
    UPDATE_ADMINS: str = ""
    UPDATE_IMAGE: str = "ghcr.io/jonsjsj/audex-web:latest"
    UPDATE_CONTAINER_NAME: str = "audex-web"
    UPDATE_REPO: str = "jonsjsj/audex-web"  # owner/repo — where VERSION/CHANGELOG.md are checked

    # ── Problem reports (Settings → "Report a problem", + automatic crash
    # capture) — filed as GitHub issues. No personal data leaves this
    # server: see api/report.py's anon_code() — a book is identified only by
    # a one-way 10-digit hash of its ABS item id, keyed by SECRET_KEY.
    REPORT_GITHUB_TOKEN: str = ""  # a PAT with `repo` scope on REPORT_GITHUB_REPO; blank disables reporting
    REPORT_GITHUB_REPO: str = "jonsjsj/audex-web"


settings = Settings()
_shipped = _shipped_version()
if _shipped:
    settings.APP_VERSION = _shipped


def oidc_active() -> bool:
    return bool(settings.OIDC_ISSUER and settings.OIDC_CLIENT_ID and settings.OIDC_CLIENT_SECRET)


def align_gateway_url() -> str:
    return (settings.ALIGN_GATEWAY_URL or f"{settings.CODEX_URL.rstrip('/')}/audex/align").rstrip("/")
