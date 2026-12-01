"""Non-whitelisted functions for local bench execute; no HTTP entrypoint."""
from commerce_platform.security import require_local
from commerce_platform import service

def inspect(job):
    require_local()
    import frappe
    doc = frappe.get_doc(service.JOB, job)
    return {"tenant": doc.tenant, "job": doc.name, "status": doc.status, "attempt": doc.attempt}

def claim(job):
    require_local()
    return service.change(job, "claim")

def finish(job, attempt, evidence):
    require_local()
    return service.change(job, "success", attempt, evidence)

def fail(job, attempt):
    require_local()
    return service.change(job, "fail", attempt)
