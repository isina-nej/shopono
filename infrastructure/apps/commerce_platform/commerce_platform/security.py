import frappe
from commerce_platform.policy import PLATFORM_SITE, ROLES, OWNER

def assert_platform():
    if (frappe.local.site != PLATFORM_SITE
            or frappe.get_common_site_config().get("server_script_enabled")
            or any(app in frappe.get_installed_apps() for app in ("shop", "webshop", "erpnext", "builder"))):
        frappe.throw("Control plane requires its own dedicated Frappe-only Site with server scripts disabled.",
                     frappe.PermissionError)

def require_operator(owner_only=False):
    assert_platform()
    roles = (OWNER,) if owner_only else ROLES
    if frappe.session.user != "Administrator" and not set(roles).intersection(frappe.get_roles()):
        frappe.throw("Platform access denied.", frappe.PermissionError)

def require_local():
    assert_platform()
    if getattr(frappe.local, "request", None) is not None or frappe.session.user != "Administrator":
        frappe.throw("Local Administrator CLI required.", frappe.PermissionError)
