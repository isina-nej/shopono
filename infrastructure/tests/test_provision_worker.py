import importlib.util
from pathlib import Path
import json
import stat
import tempfile
import unittest
from unittest.mock import patch
import subprocess

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("worker",ROOT/"scripts/provision-worker.py")
w=importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)

class WorkerTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.state=w.private_dir(Path(self.temp.name)/"state")
        self.row={"name":"jobA","tenant":"test-a.localhost","attempt":0,"status":"Queued"}
    def test_success_and_private_credentials(self):
        with patch.object(w.p,"provision_job") as provision, patch.object(w.p,"call_operator",return_value={"status":"Succeeded","tenant":"test-a.localhost","attempt":1}):
            w.process_one(ROOT,ROOT,self.state,self.row,900)
        self.assertEqual(w.pending_journals(self.state),[])
        path=self.state/"jobA.credential.json"
        self.assertEqual(stat.S_IMODE(path.stat().st_mode),0o600)
        self.assertGreaterEqual(len(json.loads(path.read_text())["administrator_password"]),16)
        provision.assert_called_once()
        with self.assertRaises(FileExistsError):
            w.process_one(ROOT,ROOT,self.state,self.row,900)
        provision.assert_called_once()
    def test_timeout_blocks_next_job(self):
        with patch.object(w.p,"provision_job",side_effect=subprocess.TimeoutExpired("private",1)) as provision:
            with self.assertRaises(subprocess.TimeoutExpired):
                w.process_one(ROOT,ROOT,self.state,self.row,900)
            self.assertEqual(len(w.pending_journals(self.state)),1)
            with self.assertRaises(RuntimeError):
                w.process_one(ROOT,ROOT,self.state,{**self.row,"name":"jobB"},900)
            provision.assert_called_once()
    def test_wrong_attempt_blocks_completion(self):
        with patch.object(w.p,"provision_job"),patch.object(w.p,"call_operator",return_value={"status":"Succeeded","tenant":"test-a.localhost","attempt":0}):
            with self.assertRaises(RuntimeError):
                w.process_one(ROOT,ROOT,self.state,self.row,900)
        self.assertTrue(w.pending_journals(self.state))
    def test_private_dir_rejects_public_mode(self):
        self.state.chmod(0o755)
        with self.assertRaises(RuntimeError):
            w.private_dir(self.state)
    def test_queue_retries_only_read(self):
        from types import SimpleNamespace
        with patch.object(w.p,"compose",side_effect=[subprocess.TimeoutExpired("private",1),SimpleNamespace(stdout=json.dumps({"jobs":[self.row]}))]) as call,patch.object(w.time,"sleep"):
            self.assertEqual(w.queue(ROOT),[self.row])
            self.assertEqual(call.call_count,2)
            self.assertEqual(call.call_args.args[:5],("exec","-T","backend","env/bin/python","-c"))
            self.assertIn("frappe.get_all",call.call_args.args[5])


    def test_explicit_empty_queue_and_invalid_output(self):
        from types import SimpleNamespace
        with patch.object(w.p,"compose",return_value=SimpleNamespace(stdout='{"jobs":[]}')):
            self.assertEqual(w.queue(ROOT),[])
        for raw in ("", "[]", "null", '{"jobs":null}', '{"jobs":[],"extra":1}', "noise\n{\"jobs\":[]}"):
            with self.subTest(raw=raw),self.assertRaises((ValueError,RuntimeError)):
                w.decode_queue(raw)

    def test_queue_rejects_duplicate_and_invalid_rows(self):
        for rows in ([self.row,self.row],[{**self.row,"attempt":True}],[{**self.row,"tenant":"../other"}],[{**self.row,"name":None}]):
            with self.subTest(rows=rows),self.assertRaises(RuntimeError):
                w.decode_queue(json.dumps({"jobs":rows}))

    def test_queue_script_emits_empty_envelope_and_rolls_back(self):
        from types import ModuleType,SimpleNamespace
        from unittest.mock import Mock
        import contextlib
        import io
        import sys
        frappe=ModuleType("frappe")
        frappe.init=Mock()
        frappe.connect=Mock()
        frappe.get_installed_apps=Mock(return_value=["frappe","commerce_platform"])
        frappe.get_all=Mock(return_value=[])
        frappe.db=SimpleNamespace(rollback=Mock())
        frappe.destroy=Mock()
        package=ModuleType("commerce_platform")
        security=ModuleType("commerce_platform.security")
        security.require_local=Mock()
        buf=io.StringIO()
        with patch.dict(sys.modules,{"frappe":frappe,"commerce_platform":package,
                                    "commerce_platform.security":security}),patch("os.chdir"),contextlib.redirect_stdout(buf):
            exec(compile(w.QUEUE_QUERY,"<queue-query>","exec"),{})
        self.assertEqual(json.loads(buf.getvalue()),{"jobs":[]})
        frappe.init.assert_called_once_with("platform-dev.localhost")
        security.require_local.assert_called_once()
        frappe.db.rollback.assert_called_once()
        frappe.destroy.assert_called_once()

    def test_stage_redacts_output(self):
        def fail():
            raise ValueError("private secret")
        with self.assertRaises(w.WorkerStageError) as ctx:
            w.stage("queue read",fail)
        self.assertEqual(str(ctx.exception),"queue read: ValueError")
