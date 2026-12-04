import importlib.util
import json
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("a1",ROOT/"scripts/a1-acceptance.py")
a=importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)

class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        a.REPORT.clear()

    def test_errors_are_redacted(self):
        def secret_error():
            raise RuntimeError("secret-password")
        self.assertFalse(a.checked("test",secret_error))
        self.assertEqual(a.REPORT,[{"check":"test","status":"FAIL","detail":"RuntimeError"}])

    def test_guest_must_be_denied_on_all_routes(self):
        with patch.object(a,"http_get",return_value=(403,b"")):
            self.assertIn("blocked",a.guest_denied())
        with patch.object(a,"http_get",side_effect=[(403,b""),(417,b""),(403,b"")]):
            with self.assertRaises(RuntimeError):
                a.guest_denied()

    def test_database_probe_rejects_missing_or_false_evidence(self):
        good={"distinct_databases":True,"distinct_users":True,"own_read":True,"cross_read_denied_both_directions":True}
        with patch.object(a.p,"model"), patch.object(a.p,"validate_model"), patch.object(a,"safe_exec",return_value=False), \
             patch.object(a,"apps",return_value={"frappe","erpnext","payments","webshop","builder"}), patch.object(a,"ping"), \
             patch.object(a.p,"compose",return_value=SimpleNamespace(stdout=json.dumps(good))) as cmd:
            self.assertIn("both directions",a.db_isolation(ROOT,["alpha.localhost","beta.localhost"]))
            self.assertIn("env/bin/python",cmd.call_args.args)
            cmd.return_value.stdout=json.dumps({**good,"cross_read_denied_both_directions":False})
            with self.assertRaises(RuntimeError):
                a.db_isolation(ROOT,["alpha.localhost","beta.localhost"])
            with self.assertRaises(RuntimeError):
                a.db_isolation(ROOT,["alpha.localhost","alpha.localhost"])

    def test_http_real_loopback(self):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200 if self.headers.get("Host","").startswith("example.localhost:") else 400)
                self.end_headers()
                self.wfile.write(b'{"message":"pong"}')
            def log_message(self,*args):
                pass
        with HTTPServer(("127.0.0.1",0),Handler) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True)
            thread.start()
            try:
                self.assertEqual(a.ping("example.localhost",server.server_port),"HTTP 200 pong")
            finally:
                server.shutdown()
                thread.join()

    def test_native_stage_redacts_subprocess_output(self):
        def fail():
            raise subprocess.CalledProcessError(1,["secret-arg"],output="password=secret",stderr="ModuleNotFoundError: secret")
        with self.assertRaises(a.NativeFailure) as ctx:
            a.native_stage("run Frappe tests",fail)
        self.assertEqual(str(ctx.exception),"run Frappe tests: CalledProcessError (exit 1); error types: ModuleNotFoundError")

    def test_enable_native_tests_uses_python_literal(self):
        import ast
        with patch.object(a,"test_compose") as call:
            a.enable_native_tests()
            args=call.call_args.args
            self.assertEqual(args[-4:-1],("set-config","-p","allow_tests"))
            self.assertIs(ast.literal_eval(args[-1]),True)
            self.assertEqual(call.call_args.kwargs,{"capture":True})

    def test_db_script_compiles(self):
        compile(a.DB_CHECK,"<database_probe>","exec")

    def test_native_test_refuses_existing_workspace(self):
        with patch.object(a,"TEST_WORK",ROOT):
            with self.assertRaises(a.NativeFailure):
                a.native_tests()

    def test_password_reprompts_and_rejects_duplicate(self):
        with patch.object(a.p,"password",side_effect=[ValueError("private"),"a"*16,"b"*16]) as prompt:
            self.assertEqual(a.acceptance_password("b","a"*16),"b"*16)
            self.assertEqual(prompt.call_count,3)

    def test_resume_reuses_only_verified_successful_synthetic_a(self):
        site="a1-dbdaa50fa0-a.localhost"
        job="job123"
        with patch.object(a.p,"call_operator",return_value={"job":job,"tenant":site,"status":"Succeeded"}) as op, \
             patch.object(a,"apps",return_value={"frappe","erpnext","payments","webshop","builder"}), patch.object(a,"ping"):
            self.assertEqual(a.resume_site_a(ROOT,ROOT,job),site)
            op.return_value["status"]="Failed"
            with self.assertRaises(RuntimeError):
                a.resume_site_a(ROOT,ROOT,job)
            op.return_value.update(status="Succeeded",tenant="other.localhost")
            with self.assertRaises(RuntimeError):
                a.resume_site_a(ROOT,ROOT,job)

    def test_resume_creates_only_b(self):
        site="a1-dbdaa50fa0-a.localhost"
        new="a1-0123456789-b.localhost"
        with patch.object(a,"verify_platform"),patch.object(a,"platform_readonly"),patch.object(a,"same_running_workdir"), \
             patch.object(a.p,"model"),patch.object(a.p,"validate_model"),patch.object(a,"safe_exec",return_value=False), \
             patch.object(a,"resume_site_a",return_value=site),patch.object(a,"acceptance_password",return_value="b"*16) as prompt, \
             patch.object(a.secrets,"token_hex",return_value="0123456789"), \
             patch.object(a.p,"compose",return_value=SimpleNamespace(stdout=json.dumps({"tenant":new,"job":"jobB","status":"Queued"}))), \
             patch.object(a.p,"provision_job") as provision, \
             patch.object(a.p,"call_operator",return_value={"tenant":new,"status":"Succeeded"}), \
             patch.object(a,"db_isolation",return_value="verified") as probe:
            self.assertEqual(a.provision_pair(ROOT,ROOT,"jobA"),"verified")
            prompt.assert_called_once_with("b")
            provision.assert_called_once()
            probe.assert_called_once_with(ROOT.resolve(),[site,new])

    def test_provision_pair_requires_correct_running_workspace(self):
        with patch.object(a,"verify_platform"),patch.object(a,"platform_readonly"), \
             patch.object(a,"same_running_workdir",side_effect=RuntimeError),patch.object(a.p,"provision_job") as provision:
            with self.assertRaises(RuntimeError):
                a.provision_pair(ROOT,ROOT)
            provision.assert_not_called()

if __name__=="__main__":
    unittest.main()
