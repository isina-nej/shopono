"""Offline tests for provisioning decisions and source invariants. No live Docker."""
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import os

ROOT = Path(__file__).resolve().parents[1]

def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

p = load("provision", "provision.py")
b = load("build_image", "build-image.py")

class ProvisionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.bench = Path(self.temp.name)
        (self.bench / "sites").mkdir()
        self.addCleanup(patch.stopall)
        patch.object(p, "BENCH", self.bench).start()
        self.root = "r" * 32
        self.admin = "a" * 32
        self.site = "fashion.localhost"

    def test_hostname(self):
        for name in ("fashion.localhost", "a.b.localhost", "my-store.localhost"):
            self.assertTrue(p.valid_site(name))
        for name in ("localhost", "../x.localhost", "A.localhost", "-x.localhost",
                     "x-.localhost", "x.example.com", "x.localhost/", "x..localhost",
                     "x.localhost\n", "a" * 64 + ".localhost"):
            self.assertFalse(p.valid_site(name), name)

    def test_password_policy(self):
        for value in ("", "short", "change-this-admin-password", "a" * 20 + "\n"):
            with self.assertRaises(ValueError):
                p.validate_password(value, "test")
        with self.assertRaises(ValueError):
            p.provision(self.site, self.root, self.root)

    def test_provision_installs_in_order_and_marks_ready(self):
        def fake_run(args, **kwargs):
            self.assertNotIn("--force", args)
            self.assertNotIn("--set-default", args)
            (self.bench / "sites" / self.site).mkdir()
            self.assertEqual([args[i + 1] for i, v in enumerate(args) if v == "--install-app"],
                             list(p.APPS[1:]))
        with patch.object(p.subprocess, "run", side_effect=fake_run), \
             patch.object(p, "installed", return_value=set(p.APPS)):
            p.provision(self.site, self.root, self.admin)
        self.assertTrue((self.bench / "sites" / self.site / ".shopono-ready").is_file())

    def test_existing_unmarked_refused(self):
        (self.bench / "sites" / self.site).mkdir()
        with patch.object(p.subprocess, "run") as run:
            with self.assertRaises(ValueError):
                p.provision(self.site, self.root, self.admin)
            run.assert_not_called()

    def test_existing_ready_idempotent(self):
        d = self.bench / "sites" / self.site
        d.mkdir()
        (d / ".shopono-ready").touch()
        with patch.object(p, "installed", return_value=set(p.APPS)), \
             patch.object(p.subprocess, "run") as run:
            p.provision(self.site, self.root, self.admin)
            run.assert_not_called()

    def test_require_new_refuses_existing_ready_site(self):
        d = self.bench / "sites" / self.site
        d.mkdir()
        (d / ".shopono-ready").touch()
        with patch.dict(os.environ, {"SHOPONO_REQUIRE_NEW": "1"}), patch.object(p.subprocess, "run") as run:
            with self.assertRaises(ValueError):
                p.provision(self.site, self.root, self.admin)
            run.assert_not_called()

    def test_failed_install_no_marker(self):
        def fail(*args, **kwargs):
            (self.bench / "sites" / self.site).mkdir()
            raise subprocess.CalledProcessError(1, ["bench"])
        with patch.object(p.subprocess, "run", side_effect=fail):
            with self.assertRaises(subprocess.CalledProcessError):
                p.provision(self.site, self.root, self.admin)
        self.assertFalse((self.bench / "sites" / self.site / ".shopono-ready").exists())

    def test_missing_apps_no_marker(self):
        def fake_run(*args, **kwargs):
            (self.bench / "sites" / self.site).mkdir()
        with patch.object(p.subprocess, "run", side_effect=fake_run), \
             patch.object(p, "installed", return_value={"frappe"}):
            with self.assertRaises(ValueError):
                p.provision(self.site, self.root, self.admin)
        self.assertFalse((self.bench / "sites" / self.site / ".shopono-ready").exists())

class SourceTests(unittest.TestCase):
    def test_manifests_match(self):
        lock = json.loads((ROOT / "dependencies.lock.json").read_text())
        self.assertEqual(json.loads((ROOT / "apps.json").read_text()),
                         [{"url": x["url"], "branch": x["branch"]} for x in lock["apps"]])
        for x in [lock["frappe"], lock["upstream_build"], *lock["apps"]]:
            self.assertRegex(x["commit"], r"^[a-f0-9]{40}$")

    def test_moved_ref_refused(self):
        lock = json.loads((ROOT / "dependencies.lock.json").read_text())
        with patch.object(b, "resolve_ref", return_value="0" * 40):
            with self.assertRaises(RuntimeError):
                b.verify(lock)

    def test_wkhtmltopdf_download_retry_patch(self):
        original = "curl -fsSLO https://github.com/wkhtmltopdf/packaging/releases/download/$WKHTMLTOPDF_VERSION/$downloaded_file"
        source = "FROM base\n" + original + "\nRUN curl -fsSLO https://example.invalid/other\n"
        patched = b.harden_download(source)
        self.assertIn("--retry 4 --retry-all-errors --retry-delay 2", patched)
        self.assertIn("--connect-timeout 30 --max-time 300", patched)
        self.assertIn("curl -fsSLO https://example.invalid/other", patched)
        self.assertNotIn("--insecure", patched)
        self.assertNotIn(" -k ", patched)
        self.assertEqual(patched.count("https://github.com/wkhtmltopdf/packaging/releases/download/$WKHTMLTOPDF_VERSION/$downloaded_file"), 1)
        with self.assertRaises(RuntimeError):
            b.harden_download("FROM base")
        with self.assertRaises(RuntimeError):
            b.harden_download(original + "\n" + original)

    def test_uv_download_settings_and_cache_mount(self):
        anchor = "RUN --mount=type=secret,id=apps_json,target=/opt/frappe/apps.json,uid=1000,gid=0"
        marker = '  : "${CACHE_BUST}" && '
        fixture = anchor + " " + "\\" + "\n" + marker + "\\" + "\n  bench init"
        clean = b.harden_python_downloads(fixture)
        cached = b.harden_python_downloads(fixture, True)
        for patched in (clean, cached):
            for setting in ("UV_HTTP_CONNECT_TIMEOUT=45", "UV_HTTP_TIMEOUT=120",
                            "UV_HTTP_RETRIES=8", "UV_CONCURRENT_DOWNLOADS=4",
                            "UV_CONCURRENT_BUILDS=2"):
                self.assertIn(setting, patched)
            self.assertIn(marker, patched)
            self.assertIn("bench init", patched)
            self.assertNotIn("UV_INSECURE_HOST", patched)
            self.assertNotIn("UV_INDEX_URL", patched)
            self.assertNotIn("UV_NO_VERIFY", patched)
        self.assertNotIn("--mount=type=cache", clean)
        self.assertIn("--mount=type=cache,id=shopono-uv-builder-v1", cached)
        self.assertIn("uid=1000,gid=0,mode=0700,sharing=locked", cached)
        self.assertIn("UV_CACHE_DIR=/home/frappe/.cache/shopono-uv UV_LINK_MODE=copy", cached)
        with self.assertRaises(RuntimeError):
            b.harden_python_downloads("FROM base")
        with self.assertRaises(RuntimeError):
            b.harden_python_downloads(fixture + "\n" + fixture)

    def test_lab_derivative_recipe_is_local_and_targeted(self):
        recipe = b.LAB_DOCKERFILE
        self.assertTrue(recipe.startswith("FROM shopono/shop-lab:fb328208\n"))
        self.assertNotIn("# syntax=", recipe)
        self.assertIn("uv pip install --no-deps", recipe)
        self.assertIn("yarn run production --apps webshop", recipe)
        self.assertIn("env/bin/python -m pip uninstall -y shop", recipe)
        self.assertIn("asset-check.py verify", recipe)
        compile(b.LAB_ASSET_CHECK, "<asset-check>", "exec")

    def test_lab_lock_matches_recorded_compatible_refs(self):
        lock = json.loads((ROOT / "dependencies.lock.json").read_text())
        self.assertEqual({x["url"]:x["commit"] for x in [lock["frappe"], *lock["apps"]]}, b.LAB_COMPATIBLE_LOCK)

    def test_lab_base_requires_recorded_image(self):
        from types import SimpleNamespace
        with patch.object(b,"run",return_value=SimpleNamespace(stdout="sha256:"+b.LAB_DIGEST+"\n")):
            b.verify_lab_base()
        with patch.object(b,"run",return_value=SimpleNamespace(stdout="sha256:"+"0"*64)):
            with self.assertRaises(RuntimeError):
                b.verify_lab_base()

    def test_build_cache_explicit_opt_in(self):
        self.assertEqual(b.cache_flags(False), ["--no-cache"])
        self.assertEqual(b.cache_flags(True), [])

    def test_shell_syntax(self):
        for path in (ROOT / "scripts").glob("*.sh"):
            subprocess.run(["bash", "-n", str(path)], check=True)

    def test_nginx_routing_guards(self):
        nginx = (ROOT / "nginx.conf").read_text()
        self.assertEqual(nginx.count("proxy_set_header X-Frappe-Site-Name $shopono_site;"), 2)
        self.assertIn("if (!-f $document_root/$shopono_site/.shopono-ready)", nginx)
        self.assertIn("internal;", nginx)

if __name__ == "__main__":
    unittest.main()
