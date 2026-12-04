import frappe
from commerce_platform.policy import ROLES
from commerce_platform.security import assert_platform

def before_install():
    assert_platform()
    for role in ROLES:
        if not frappe.db.exists("Role", role):
            frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": 1}).insert(ignore_permissions=True)

def after_install():
    assert_platform()
    # Do not silently grant platform roles to merchants or create default passwords.
    for role in ROLES:
        if not frappe.db.exists("Role", role):
            frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": 1}).insert(ignore_permissions=True)
