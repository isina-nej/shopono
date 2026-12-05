import importlib.util
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("panel_lab", ROOT / "scripts/panel-lab.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)

class PanelLabTests(unittest.TestCase):
    def test_prepare_private_isolated_pair_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("compose.yaml", "nginx.conf", "scripts/configure.sh", "scripts/provision.py"):
                dest = root / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes((ROOT / name).read_bytes())
            work = root / ".panel-lab"
            env = lab.prepare(root, work)
            self.assertEqual(lab.validate(work), env)
            self.assertEqual(stat.S_IMODE((work / ".env").stat().st_mode), 0o600)
            self.assertTrue(env["COMPOSE_PROJECT_NAME"].startswith("shopono-panel-lab-"))
            self.assertIn("127.0.0.1:${HTTP_PORT:-8094}:8080", (work / "compose.yaml").read_text())
            self.assertIn("commerce_merchant", (work / "scripts/provision.py").read_text())
            self.assertIn("return site in ('panel-a.localhost', 'panel-b.localhost')", (work / "scripts/provision.py").read_text())
            self.assertIn("panel-a.localhost $host;", (work / "nginx.conf").read_text())
            self.assertIn("panel-b.localhost $host;", (work / "nginx.conf").read_text())
            self.assertIn("server_script_enabled 0", (work / "scripts/configure.sh").read_text())
            self.assertEqual((root / "compose.yaml").read_bytes(), (ROOT / "compose.yaml").read_bytes())
            with self.assertRaises(RuntimeError):
                lab.prepare(root, work)
            (work / ".env").chmod(0o644)
            with self.assertRaises(RuntimeError):
                lab.validate(work)

    def test_identity_rejects_normal_stack(self):
        with self.assertRaises(RuntimeError):
            lab.identity("shopono-phase-zero")

    def test_persona_and_replay_fail_closed(self):
        a,b = lab.SITES
        with patch.object(lab, "route_status", side_effect=[200,403,403,403]), patch.object(lab, "logged_user", return_value="Guest"):
            lab.check_persona(a,b,"merchant","sid=private")
        with patch.object(lab, "route_status", side_effect=[200,403,200,403]), patch.object(lab, "logged_user", return_value="Guest"):
            with self.assertRaises(RuntimeError):
                lab.check_persona(a,b,"merchant","sid=private")
        with patch.object(lab, "route_status", side_effect=[200,403]), patch.object(lab, "logged_user", return_value="other@example.invalid"):
            with self.assertRaises(RuntimeError):
                lab.check_persona(a,b,"customer","sid=private")

    def test_admin_login_rejected_before_http(self):
        with patch.object(lab, "request") as req:
            with self.assertRaises(RuntimeError):
                lab.login(lab.SITES[0], "Administrator", "private")
            req.assert_not_called()
