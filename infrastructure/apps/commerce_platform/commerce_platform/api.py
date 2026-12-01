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
