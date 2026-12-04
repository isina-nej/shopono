"""Offline checks for the isolated Frappe Shop evaluation workspace."""
import importlib.util
import json
import os
from pathlib import Path
import stat
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("shop_lab", ROOT / "scripts/shop-lab.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)

class LabTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.dest = Path(self.temp.name) / "workspace"

    def test_prepare_isolated(self):
        original = (ROOT / "scripts/configure.sh").read_bytes()
        lab.prepare(ROOT, self.dest)
        self.assertEqual(original, (ROOT / "scripts/configure.sh").read_bytes())
        self.assertNotIn(b"server_script_enabled", original)
        self.assertIn("server_script_enabled 1", (self.dest / "scripts/configure.sh").read_text())
        self.assertIn("name: shopono-shop-lab", (self.dest / "compose.yaml").read_text())
        self.assertIn("shop-lab.localhost $host;", (self.dest / "nginx.conf").read_text())
        self.assertIn("return site == 'shop-lab.localhost'", (self.dest / "scripts/provision.py").read_text())
        lock = json.loads((self.dest / "dependencies.lock.json").read_text())
        self.assertEqual([x["url"].rsplit("/",1)[-1] for x in lock["apps"]],
                         ["erpnext", "payments", "builder", "shop"])
        self.assertEqual(lock["apps"][-1]["commit"], lab.SHOP["commit"])
        self.assertEqual(stat.S_IMODE((self.dest / ".env").stat().st_mode), 0o600)
        self.assertEqual(len(lab.validate(self.dest)), 64)

    def test_refuses_overwrite(self):
        lab.prepare(ROOT, self.dest)
        before = (self.dest / ".env").read_bytes()
        with self.assertRaises(RuntimeError):
            lab.prepare(ROOT, self.dest)
        self.assertEqual(before, (self.dest / ".env").read_bytes())

    def test_refuses_changed_identity(self):
        lab.prepare(ROOT, self.dest)
        path = self.dest / ".env"
        path.write_text(path.read_text().replace("shopono-shop-lab", "shopono-phase-zero"))
        with self.assertRaises(RuntimeError):
            lab.validate(self.dest)

    def test_environment_overrides_removed(self):
        with patch.dict(os.environ, {"COMPOSE_PROJECT_NAME": "merchant", "COMPOSE_FILE": "bad",
                                    "FRAPPE_IMAGE": "other", "HTTP_PORT": "8090",
                                    "DB_ROOT_PASSWORD": "fake", "ADMIN_PASSWORD": "fake"}):
            env = lab.clean_env()
            for key in ("COMPOSE_PROJECT_NAME", "COMPOSE_FILE", "FRAPPE_IMAGE",
                        "HTTP_PORT", "DB_ROOT_PASSWORD", "ADMIN_PASSWORD"):
                self.assertNotIn(key, env)

    def test_base_change_fails_closed(self):
        for text in ("missing", "same same"):
            with self.assertRaises(RuntimeError):
                lab.replace_once(text, "same", "other")

    @unittest.skipUnless(shutil.which("docker"), "Docker CLI unavailable")
    def test_native_compose_model(self):
        if subprocess.run(["docker", "compose", "version"], capture_output=True).returncode:
            self.skipTest("Compose unavailable")
        lab.prepare(ROOT, self.dest)
        model = json.loads(lab.run(["docker", "compose", "-p", lab.PROJECT,
                                    "--env-file", ".env", "-f", "compose.yaml",
                                    "--profile", "ops", "config", "--format", "json"],
                                   lab=self.dest, capture=True).stdout)
        lab.validate_model(model)
        model["volumes"]["sites-data"]["name"] = "shopono-phase-zero_sites-data"
        with self.assertRaises(RuntimeError):
            lab.validate_model(model)

if __name__ == "__main__":
    unittest.main()
