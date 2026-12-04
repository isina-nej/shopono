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
        with patch.object(w.p,"compose",side_effect=[subprocess.TimeoutExpired("private",1),SimpleNamespace(stdout=json.dumps([self.row]))]) as call,patch.object(w.time,"sleep"):
            self.assertEqual(w.queue(ROOT),[self.row])
            self.assertEqual(call.call_count,2)
            self.assertIn("frappe.get_all",call.call_args.args)
