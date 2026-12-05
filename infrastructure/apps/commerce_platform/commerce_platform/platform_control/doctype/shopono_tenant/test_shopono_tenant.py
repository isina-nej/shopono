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
        self.addCleanup(frappe.db.rollback)
        if not frappe.conf.get('allow_tests'):
            self.fail('Test Site must explicitly allow tests')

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

    def make_user(self, role=None):
        email = "a1-" + uuid.uuid4().hex + "@example.invalid"
        doc = frappe.get_doc({"doctype":"User", "email":email, "first_name":"A1 Test",
                              "enabled":1, "send_welcome_email":0, "user_type":"System User"})
        if role:
            doc.append("roles", {"role":role})
        doc.insert(ignore_permissions=True)
        return email

    def test_native_role_boundaries(self):
        owner = self.make_user(policy.OWNER)
        operator_user = self.make_user(policy.OPERATOR)
        outsider = self.make_user()
        request = api.request_store("test-" + uuid.uuid4().hex[:12], "Role test")
        job = request["job"]
        operator.claim(job)
        operator.fail(job, 1)
        for user in (owner, operator_user):
            frappe.set_user(user)
            self.assertIn("counts", api.overview())
            self.assertTrue(frappe.has_permission(service.TENANT, "read", doc=request["tenant"]))
            for dt in (service.TENANT, service.JOB, service.AUDIT):
                for perm in ("create", "write", "delete", "share"):
                    self.assertFalse(frappe.has_permission(dt, perm), (dt, perm))
            with self.assertRaises(frappe.PermissionError):
                operator.inspect(job)
        with self.assertRaises(frappe.PermissionError):
            api.retry(job)
        frappe.set_user(outsider)
        with self.assertRaises(frappe.PermissionError):
            api.overview()
        with self.assertRaises(frappe.PermissionError):
            api.request_store("test-" + uuid.uuid4().hex[:12], "Denied")
        self.assertFalse(frappe.has_permission(service.TENANT, "read", doc=request["tenant"]))
        frappe.set_user(owner)
        self.assertEqual(api.retry(job)["status"], "Queued")


    def test_draft_plan_owner_only(self):
        owner=self.make_user(policy.OWNER)
        operator_user=self.make_user(policy.OPERATOR)
        args=("plan-"+uuid.uuid4().hex[:12],"Synthetic plan",100000,"Monthly",100,500)
        frappe.set_user(operator_user)
        with self.assertRaises(frappe.PermissionError):
            api.create_draft_plan(*args)
        frappe.set_user(owner)
        result=api.create_draft_plan(*args)
        self.assertEqual(result["status"],"Draft")
        self.assertEqual(frappe.db.get_value("Shopono Plan",result["plan"],"price_irr"),100000)
        with self.assertRaises(frappe.ValidationError):
            api.create_draft_plan(*args)


    def test_owner_identity_is_not_transfer_or_login(self):
        request=api.request_store("test-"+uuid.uuid4().hex[:12],"Ownership test")
        job=request["job"]
        owner=self.make_user(policy.OWNER)
        operator_user=self.make_user(policy.OPERATOR)
        operator.claim(job)
        evidence=dict.fromkeys(("site_ready","distinct_database","distinct_database_user","required_apps","http_ping"),True)
        operator.finish(job,1,evidence)
        frappe.set_user(operator_user)
        with self.assertRaises(frappe.PermissionError):
            api.assign_merchant_identity(request["tenant"],"owner@example.invalid")
        frappe.set_user(owner)
        self.assertEqual(api.assign_merchant_identity(request["tenant"],"owner@example.invalid")["status"],"Owner identity recorded")
        self.assertEqual(api.assign_merchant_identity(request["tenant"],"owner@example.invalid")["status"],"Owner identity recorded")
        with self.assertRaises(frappe.ValidationError):
            api.assign_merchant_identity(request["tenant"],"other@example.invalid")
        self.assertEqual(frappe.db.get_value(service.TENANT,request["tenant"],"merchant_owner_email"),"owner@example.invalid")

    def test_theme_catalog_is_draft_only(self):
        owner=self.make_user(policy.OWNER)
        operator_user=self.make_user(policy.OPERATOR)
        args=("theme-"+uuid.uuid4().hex[:12],"1.0.0","Test package","Webshop","a"*64)
        frappe.set_user(operator_user)
        with self.assertRaises(frappe.PermissionError):
            api.register_theme_draft(*args)
        frappe.set_user(owner)
        result=api.register_theme_draft(*args)
        self.assertEqual(result["status"],"Draft")
        with self.assertRaises(frappe.ValidationError):
            api.register_theme_draft(*args)

    def test_onboarding_overview_reports_identity_without_email(self):
        request = api.request_store("test-" + uuid.uuid4().hex[:12], "Overview test")
        job = request["job"]
        operator.claim(job)
        evidence = dict.fromkeys(("site_ready", "distinct_database", "distinct_database_user", "required_apps", "http_ping"), True)
        operator.finish(job, 1, evidence)
        api.assign_merchant_identity(request["tenant"], "private@example.invalid")
        for role in (policy.OWNER, policy.OPERATOR):
            frappe.set_user("Administrator")
            user = self.make_user(role)
            frappe.set_user(user)
            result = api.overview()
            row = next(r for r in result["onboarding"] if r["tenant"] == request["tenant"])
            self.assertEqual(row, {"tenant": request["tenant"], "display_name": "Overview test",
                                   "status": "Provisioned", "identity_recorded": True})
            self.assertEqual(set(result["draft_counts"]), {"plans", "themes"})
        frappe.set_user("Guest")
        with self.assertRaises(frappe.PermissionError):
            api.overview()
