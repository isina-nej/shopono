"""Native Frappe session and Site checks; fail closed before querying records."""
import frappe
from commerce_merchant import policy

def assert_merchant_site():
    scripts_enabled = bool(frappe.get_common_site_config().get("server_script_enabled") or frappe.conf.get("server_script_enabled"))
    if not policy.site_allowed(frappe.local.site, frappe.get_installed_apps(), scripts_enabled):
        frappe.throw("Shopono Merchant requires an independent Webshop Site with server scripts disabled.", frappe.PermissionError)

def require_audience(audience):
    assert_merchant_site()
    user = frappe.session.user
    if not user or user == "Guest":
        frappe.throw("Sign in required.", frappe.PermissionError)
    account = frappe.db.get_value("User", user, ["user_type", "enabled"], as_dict=True)
    if not account or not account.enabled or not policy.allows(user, account.user_type, frappe.get_roles(user), audience):
        frappe.throw("Shopono access denied.", frappe.PermissionError)
