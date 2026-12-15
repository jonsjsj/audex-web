"""Self-update reaches the host's Docker socket (root on that host), so UPDATE_ADMINS must limit who can run it."""
import asyncio
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace

os.environ.setdefault("DATABASE_URL", f"sqlite+aiosqlite:///{tempfile.mkdtemp()}/t.db")
os.environ.setdefault("SECRET_KEY", "x" * 40)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi import HTTPException  # noqa: E402

from app.api import admin  # noqa: E402
from app.core.config import settings  # noqa: E402


def person(abs_username=None, email=None):
    return SimpleNamespace(abs_username=abs_username, email=email)


class UpdateAdmins(unittest.TestCase):
    def setUp(self):
        self._old = settings.UPDATE_ADMINS

    def tearDown(self):
        settings.UPDATE_ADMINS = self._old

    def test_blank_keeps_old_behaviour(self):
        settings.UPDATE_ADMINS = ""
        self.assertTrue(admin.is_update_admin(person("anyone")))

    def test_only_listed_names_case_ignored(self):
        settings.UPDATE_ADMINS = " Owner , boss@example.org"
        self.assertTrue(admin.is_update_admin(person("owner")))
        self.assertTrue(admin.is_update_admin(person("someone", "BOSS@example.org")))
        self.assertFalse(admin.is_update_admin(person("guest", "guest@example.org")))
        self.assertFalse(admin.is_update_admin(person(None, None)))

    def test_trigger_dependency_refuses_others(self):
        settings.UPDATE_ADMINS = "owner"
        with self.assertRaises(HTTPException) as cm:
            asyncio.run(admin.require_update_admin(person("guest")))
        self.assertEqual(cm.exception.status_code, 403)
        me = person("owner")
        self.assertIs(asyncio.run(admin.require_update_admin(me)), me)

    def test_available_is_false_for_non_admins(self):
        settings.UPDATE_ADMINS = "owner"
        r = asyncio.run(admin.update_available(person("guest")))
        self.assertFalse(r["available"])


if __name__ == "__main__":
    unittest.main()
