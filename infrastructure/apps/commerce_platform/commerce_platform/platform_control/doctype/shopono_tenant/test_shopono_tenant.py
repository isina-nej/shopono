"""Native Frappe integration tests; run only on a disposable platform test Site."""
import uuid
import frappe
from frappe.tests import IntegrationTestCase
from commerce_platform import api, operator, service, policy

class TestShoponoTenant(IntegrationTestCase):
    def setUp(self):
        super().setUp()
        if frappe.local.site != policy.PLATFORM_SITE:
            self.skipTest("Dedicated platform Site required")
        self.old_user = frappe.session.user
        frappe.set_user("Administrator")
        self.addCleanup(frappe.set_user, self.old_user)

    def test_transactional_lifecycle(self):
        slug = "test-" + uuid.uuid4().hex[:12]
        request = api.request_store(slug, "Synthetic store")
        with self.assertRaises(frappe.ValidationError):
            api.request_store(slug, "Duplicate")
        job = request["job"]
        claimed = operator.claim(job)
        self.assertEqual(claimed["attempt"], 1)
        with self.assertRaises(ValueError):
            operator.claim(job)
        with self.assertRaises(frappe.ValidationError):
            operator.finish(job, 0, {})
        with self.assertRaises(ValueError):
            operator.finish(job, 1, {})
        self.assertEqual(operator.fail(job, 1)["status"], "Failed")
        self.assertEqual(api.retry(job)["status"], "Queued")
        self.assertEqual(operator.claim(job)["attempt"], 2)
        evidence = dict.fromkeys(("site_ready","distinct_database","distinct_database_user","required_apps","http_ping"),True)
        self.assertEqual(operator.finish(job, 2, evidence)["status"], "Succeeded")
        self.assertEqual(frappe.db.get_value(service.TENANT, request["tenant"], "status"), "Provisioned")
        self.assertEqual(frappe.db.count(service.AUDIT, {"tenant":request["tenant"]}), 6)

    def test_guest_denied(self):
        frappe.set_user("Guest")
        with self.assertRaises(frappe.PermissionError):
            api.overview()
        with self.assertRaises(frappe.PermissionError):
            api.request_store("bad","Bad")
        with self.assertRaises(frappe.PermissionError):
            operator.inspect("anything")
