import importlib.util
import json
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("platform_dev",ROOT/"scripts/platform-dev.py")
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)

class PlatformTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)/"workspace"

    def test_prepare(self):
        original=(ROOT/"scripts/configure.sh").read_bytes()
        p.prepare(ROOT,self.work)
        p.validate(self.work)
        self.assertEqual(original,(ROOT/"scripts/configure.sh").read_bytes())
        self.assertIn("server_script_enabled 0",(self.work/"scripts/configure.sh").read_text())
        self.assertIn('("frappe", "commerce_platform")',(self.work/"scripts/provision.py").read_text())
        self.assertIn("platform-dev.localhost $host;",(self.work/"nginx.conf").read_text())
        self.assertEqual(stat.S_IMODE((self.work/".env").stat().st_mode),0o600)
        with self.assertRaises(RuntimeError):
            p.prepare(ROOT,self.work)

    def test_reject_modified_identity(self):
        p.prepare(ROOT,self.work)
        env=self.work/".env"
        env.write_text(env.read_text().replace("shopono-platform-dev","shopono-shop-lab"))
        with self.assertRaises(RuntimeError):
            p.validate(self.work)

    @unittest.skipUnless(shutil.which("docker"),"Docker CLI unavailable")
    def test_native_model(self):
        if subprocess.run(["docker","compose","version"],capture_output=True).returncode:
            self.skipTest("Compose unavailable")
        p.prepare(ROOT,self.work)
        model=p.model(self.work,p.PROJECT)
        p.validate_model(model,p.PROJECT,p.IMAGE,p.PORT)
        model["volumes"]["sites-data"]["name"]="shopono-shop-lab_sites-data"
        with self.assertRaises(RuntimeError):
            p.validate_model(model,p.PROJECT,p.IMAGE,p.PORT)

    def test_app_permissions(self):
        pkg=ROOT/"apps/commerce_platform/commerce_platform/platform_control"
        for path in (pkg/"doctype").glob("*/*.json"):
            doc=json.loads(path.read_text())
            self.assertEqual({x["role"] for x in doc["permissions"]},{"Shopono Platform Owner","Shopono Platform Operator"})
            for perm in doc["permissions"]:
                for key in ("create","write","delete","share"):
                    self.assertFalse(perm.get(key))
        self.assertNotIn("@frappe.whitelist",(pkg.parent/"operator.py").read_text())

    def test_operator_kwargs_python_literal(self):
        import ast
        from types import SimpleNamespace
        with patch.object(p,"compose",return_value=SimpleNamespace(stdout='{"status":"Succeeded"}')) as call:
            evidence={"http_ping":True}
            result=p.call_operator("finish",{"job":"abc","attempt":1,"evidence":evidence})
            args=call.call_args.args
            self.assertEqual(ast.literal_eval(args[args.index("--kwargs")+1])["evidence"],evidence)
            self.assertEqual(result["status"],"Succeeded")

if __name__=="__main__":
    unittest.main()
