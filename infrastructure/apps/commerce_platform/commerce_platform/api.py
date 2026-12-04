"""Desk API; never runs shell commands and never accepts credentials."""
import frappe
from commerce_platform.security import require_operator
from commerce_platform import service

@frappe.whitelist(methods=["GET"])
def overview() -> dict:
    require_operator()
    return {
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
