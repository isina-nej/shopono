"""Desk API; never runs shell commands and never accepts credentials."""
import frappe
from commerce_platform.security import require_operator
from commerce_platform import service

@frappe.whitelist(methods=["GET"])
def overview() -> dict:
    require_operator()
    stores = frappe.get_all(service.TENANT, fields=["name", "display_name", "status", "merchant_owner_email"],
                            order_by="creation desc, name asc", limit_page_length=30)
    return {
        "onboarding": [{"tenant": row.name, "display_name": row.display_name, "status": row.status,
                        "identity_recorded": bool(row.merchant_owner_email)} for row in stores],
        "draft_counts": {"plans": frappe.db.count("Shopono Plan", {"status": "Draft"}),
                         "themes": frappe.db.count("Shopono Theme Package", {"status": "Draft"})},
        "counts": {s: frappe.db.count(service.TENANT, {"status": s})
                   for s in ("Requested", "Provisioning", "Provisioned", "Failed")},
        "jobs": frappe.get_all(service.JOB, fields=["name", "tenant", "status", "attempt"],
                               order_by="creation desc", limit_page_length=30),
    }

@frappe.whitelist(methods=["POST"])
def request_store(slug: str, display_name: str) -> dict:
    require_operator()
    try:
        return service.create_request(slug, display_name)
    except ValueError as exc:
        frappe.throw(str(exc))

@frappe.whitelist(methods=["POST"])
def retry(job: str) -> dict:
    require_operator(owner_only=True)
    try:
        return service.change(job, "retry")
    except ValueError as exc:
        frappe.throw(str(exc))


@frappe.whitelist(methods=["POST"])
def create_draft_plan(code: str, display_name: str, price_irr: int, interval: str,
                      product_limit: int, storage_mib: int) -> dict:
    """Owner-only creation; a draft never grants access or initiates payment."""
    require_operator(owner_only=True)
    from commerce_platform import policy
    try:
        values=policy.draft_plan(code,display_name,price_irr,interval,product_limit,storage_mib)
    except ValueError as exc:
        frappe.throw(str(exc))
    if frappe.db.exists("Shopono Plan",code):
        frappe.throw("Plan code already reserved.")
    doc=frappe.get_doc({"doctype":"Shopono Plan",**values}).insert(ignore_permissions=True)
    return {"plan":doc.name,"status":doc.status}


@frappe.whitelist(methods=["POST"])
def register_theme_draft(code: str, version: str, display_name: str, engine: str, checksum: str) -> dict:
    require_operator(owner_only=True)
    from commerce_platform import policy
    try:
        values=policy.theme_draft(code,version,display_name,engine,checksum)
    except ValueError as exc:
        frappe.throw(str(exc))
    if frappe.db.exists("Shopono Theme Package",values["package_id"]):
        frappe.throw("Theme version already reserved.")
    doc=frappe.get_doc({"doctype":"Shopono Theme Package",**values}).insert(ignore_permissions=True)
    return {"package":doc.name,"status":doc.status}


@frappe.whitelist(methods=["POST"])
def assign_merchant_identity(tenant: str, email: str) -> dict:
    """Reserve owner identity only; no merchant login or role is granted here."""
    require_operator(owner_only=True)
    try:
        return service.assign_merchant_identity(tenant,email)
    except ValueError as exc:
        frappe.throw(str(exc))
