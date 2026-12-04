"""Transactional domain operations. Only API/CLI adapters are entry points."""
import frappe
from commerce_platform import policy

TENANT = "Shopono Tenant"
JOB = "Shopono Provisioning Job"
AUDIT = "Shopono Audit Event"

def audit(tenant, job, action, attempt=0):
    frappe.get_doc({"doctype": AUDIT, "tenant": tenant, "job": job, "action": action,
                    "actor": frappe.session.user, "attempt": attempt}).insert(ignore_permissions=True)

def create_request(slug, display_name):
    site = policy.site_for(slug)
    display_name = policy.label(display_name)
    # Unique site_name and unique job. Concurrent duplicate insert fails atomically.
    if frappe.db.exists(TENANT, site):
        frappe.throw("Store hostname already reserved.")
    tenant = frappe.get_doc({"doctype": TENANT, "site_name": site, "display_name": display_name,
                             "status": "Requested"}).insert(ignore_permissions=True)
    job = frappe.get_doc({"doctype": JOB, "tenant": tenant.name, "status": "Queued",
                          "attempt": 0}).insert(ignore_permissions=True)
    audit(tenant.name, job.name, "Requested")
    return {"tenant": tenant.name, "job": job.name, "status": job.status}

def locked(job_name):
    # Always lock job then tenant, including retry/finish. No early commits.
    row = frappe.db.get_value(JOB, job_name, ["name", "tenant"], as_dict=True, for_update=True)
    if not row:
        frappe.throw("Provisioning job not found.")
    frappe.db.get_value(TENANT, row.tenant, "name", for_update=True)
    return (frappe.get_doc(TENANT, row.tenant, for_update=True),
            frappe.get_doc(JOB, row.name, for_update=True))

def change(job_name, action, attempt=None, evidence=None):
    tenant, job = locked(job_name)
    new_tenant, new_job = policy.transition(tenant.status, job.status, action)
    if action in ("success", "fail") and (type(attempt) is not int or attempt != job.attempt):
        frappe.throw("Stale job attempt.")
    if action == "success":
        job.result_summary = policy.validate_evidence(evidence)
    elif action == "fail":
        job.result_summary = "Operator runtime checks failed; inspect local sanitized logs."
    else:
        job.result_summary = ""
    if action == "claim":
        job.attempt += 1
    tenant.status = new_tenant
    job.status = new_job
    tenant.save(ignore_permissions=True)
    job.save(ignore_permissions=True)
    audit(tenant.name, job.name, action.capitalize(), job.attempt)
    return {"tenant": tenant.name, "job": job.name, "status": job.status, "attempt": job.attempt}


def assign_merchant_identity(tenant_name, email):
    email=policy.owner_identity(email)
    job_name=frappe.db.get_value(JOB,{"tenant":tenant_name},"name")
    if not job_name:
        frappe.throw("Provisioning job not found.")
    tenant,job=locked(job_name)
    if tenant.status!="Provisioned" or job.status!="Succeeded":
        frappe.throw("Only verified provisioned Sites can receive an owner identity.")
    if tenant.merchant_owner_email:
        if tenant.merchant_owner_email==email:
            return {"tenant":tenant.name,"status":"Owner identity recorded"}
        frappe.throw("Owner transfer requires a separate reviewed workflow.")
    tenant.merchant_owner_email=email
    tenant.save(ignore_permissions=True)
    audit(tenant.name,job.name,"OwnerIdentityRecorded",job.attempt)
    return {"tenant":tenant.name,"status":"Owner identity recorded"}
