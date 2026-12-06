"""Offline checks for tenant-local panel security. No Frappe service required."""
import importlib
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "commerce_merchant"))
from commerce_merchant import policy

class PermissionDenied(Exception):
    pass

class PanelPolicyTests(unittest.TestCase):
    def test_site_boundary(self):
        apps = policy.REQUIRED_APPS
        self.assertTrue(policy.site_allowed("a1-test.localhost", apps, False))
        for site in policy.FORBIDDEN_SITES:
            self.assertFalse(policy.site_allowed(site, apps, False))
        for bad in (apps | {"commerce_platform"}, apps | {"shop"}, apps - {"webshop"}):
            self.assertFalse(policy.site_allowed("a1-test.localhost", bad, False))
        self.assertFalse(policy.site_allowed("a1-test.localhost", apps, True))

    def test_persona_matrix(self):
        for role in policy.MERCHANT_ROLES:
            self.assertTrue(policy.allows("staff@example.invalid", "System User", [role], "merchant"))
            self.assertFalse(policy.allows("staff@example.invalid", "System User", [role], "customer"))
        self.assertTrue(policy.allows("buyer@example.invalid", "Website User", ["Customer"], "customer"))
        self.assertFalse(policy.allows("buyer@example.invalid", "Website User", ["Customer"], "merchant"))
        for roles in (["Customer", "Desk User"], ["Customer", "System Manager"], ["Customer", "Sales User"], ["Customer", "Shopono Platform Owner"]):
            self.assertFalse(policy.allows("buyer@example.invalid", "Website User", roles, "customer"))
        self.assertFalse(policy.allows("Guest", "Website User", ["Customer"], "customer"))
        self.assertFalse(policy.allows("staff@example.invalid", "System User", ["Shopono Platform Operator", "Sales User"], "merchant"))
        self.assertFalse(policy.allows("staff@example.invalid", "System User", [], "merchant"))
        self.assertFalse(policy.allows("staff@example.invalid", "System User", ["Sales User"], "unknown"))

class PanelViewTests(unittest.TestCase):
    def setUp(self):
        f = self.f = Mock()
        f.local.site = "a1-test.localhost"
        f.conf = {}
        f.session.user = "staff@example.invalid"
        f.get_common_site_config.return_value = {}
        f.get_installed_apps.return_value = list(policy.REQUIRED_APPS) + ["commerce_merchant"]
        f.get_roles.return_value = ["Sales User"]
        f.db.get_value.return_value = SimpleNamespace(user_type="System User", enabled=1)
        f.PermissionError = PermissionDenied
        f.throw.side_effect = lambda msg, exc: (_ for _ in ()).throw(exc(msg))
        self.modules = patch.dict(sys.modules, {"frappe": f})
        self.modules.start()
        self.addCleanup(self.modules.stop)
        self.security = importlib.reload(importlib.import_module("commerce_merchant.security"))
        self.views = importlib.reload(importlib.import_module("commerce_merchant.views"))

    def test_permission_filtered_queries(self):
        self.f.has_permission.side_effect = lambda dt, action: dt == "Item"
        self.f.get_list.return_value = [{"name": "SKU-1"}]
        ctx = SimpleNamespace()
        self.views.merchant_context(ctx)
        self.assertEqual(ctx.no_cache, 1)
        self.assertEqual(ctx.sections, [{"title": "محصولات", "route": "/app/item", "recent": ["SKU-1"]}])
        self.f.get_list.assert_called_once_with("Item", fields=["name"], order_by="modified desc, name asc", page_length=5)
        self.f.get_all.assert_not_called()

    def test_denials_precede_queries(self):
        for site, enabled, user in (("platform-dev.localhost", 1, "staff@example.invalid"),
                                     ("a1-test.localhost", 0, "staff@example.invalid"),
                                     ("a1-test.localhost", 1, "Guest")):
            self.f.local.site = site
            self.f.session.user = user
            self.f.db.get_value.return_value.enabled = enabled
            with self.assertRaises(PermissionDenied):
                self.views.merchant_context(SimpleNamespace())
        self.f.get_list.assert_not_called()

    def test_customer_navigation_is_not_unfiltered_data(self):
        self.f.session.user = "buyer@example.invalid"
        self.f.get_roles.return_value = ["Customer"]
        self.f.db.get_value.return_value = SimpleNamespace(user_type="Website User", enabled=1)
        ctx = SimpleNamespace()
        self.views.customer_context(ctx)
        self.assertEqual(ctx.no_cache, 1)
        self.assertEqual([x["route"] for x in ctx.links], ["/all-products", "/cart", "/orders", "/invoices", "/me"])
        with self.assertRaises(PermissionDenied):
            self.views.merchant_context(SimpleNamespace())
        self.f.get_list.assert_not_called()
        self.f.get_all.assert_not_called()

    def test_native_page_controllers_discoverable_and_enforce_roles(self):
        # Frappe v16.61.0 TemplatePage replaces hyphens with underscores.
        for route, audience in (("shopono-merchant", "merchant"), ("shopono-account", "customer")):
            module_name = route.replace("-", "_")
            www = ROOT / "apps" / "commerce_merchant" / "commerce_merchant" / "www"
            self.assertTrue((www / (module_name + ".py")).is_file())
            self.assertFalse((www / (route + ".py")).exists())
            module = importlib.reload(importlib.import_module("commerce_merchant.www." + module_name))
            self.assertEqual(module.no_cache, 1)
            self.f.session.user = "Guest"
            with self.assertRaises(PermissionDenied):
                module.get_context(SimpleNamespace())
            self.f.session.user = "staff@example.invalid"
            self.f.get_roles.return_value = ["Sales User"]
            self.f.db.get_value.return_value = SimpleNamespace(user_type="System User", enabled=1)
            self.f.has_permission.return_value = True
            self.f.get_list.return_value = [{"name": "SKU-1"}]
            if audience == "merchant":
                ctx = SimpleNamespace()
                module.get_context(ctx)
                self.assertEqual(len(ctx.sections), 4)
                self.assertEqual(ctx.no_cache, 1)
                self.assertEqual([x["route"] for x in ctx.sections], ["/app/item", "/app/sales-order", "/app/customer", "/app/warehouse"])
            else:
                with self.assertRaises(PermissionDenied):
                    module.get_context(SimpleNamespace())
                self.f.session.user = "buyer@example.invalid"
                self.f.get_roles.return_value = ["Customer"]
                self.f.db.get_value.return_value = SimpleNamespace(user_type="Website User", enabled=1)
                ctx = SimpleNamespace()
                module.get_context(ctx)
                self.assertEqual(ctx.no_cache, 1)
                self.assertEqual(len(ctx.links), 5)
        self.f.get_all.assert_not_called()
