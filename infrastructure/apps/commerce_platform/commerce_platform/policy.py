"""Pure policy; no Frappe, network or privileged OS access."""
import re

PLATFORM_SITE = "platform-dev.localhost"
OWNER = "Shopono Platform Owner"
OPERATOR = "Shopono Platform Operator"
ROLES = (OWNER, OPERATOR)
STATES = ("Requested", "Provisioning", "Provisioned", "Failed")
JOB_STATES = ("Queued", "Running", "Succeeded", "Failed")
SLUG = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,46}[a-z0-9])?\Z")
RESERVED = {"platform", "platform-dev", "shop-lab", "admin", "localhost", "api",
            "www", "mail", "assets", "redis", "mariadb", "backend"}

def site_for(slug):
    if not isinstance(slug, str) or not SLUG.fullmatch(slug) or slug in RESERVED:
        raise ValueError("Use a non-reserved lowercase store slug (1–48 letters, digits or hyphens).")
    return slug + ".localhost"

def label(value):
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > 120:
        raise ValueError("Store name must be 1–120 characters.")
    if any(ord(c) < 32 or c in "<>" for c in value):
        raise ValueError("Invalid store name.")
    return value.strip()

def transition(tenant_state, job_state, action):
    rules = {
        ("Requested", "Queued", "claim"): ("Provisioning", "Running"),
        ("Provisioning", "Running", "success"): ("Provisioned", "Succeeded"),
        ("Provisioning", "Running", "fail"): ("Failed", "Failed"),
        ("Failed", "Failed", "retry"): ("Requested", "Queued"),
    }
    try:
        return rules[(tenant_state, job_state, action)]
    except KeyError:
        raise ValueError("Invalid lifecycle transition.") from None

def validate_evidence(evidence):
    # The host bridge attests these checks; this is not remote cryptographic attestation.
    expected = {"site_ready", "distinct_database", "distinct_database_user", "required_apps", "http_ping"}
    if not isinstance(evidence, dict) or set(evidence) != expected or any(v is not True for v in evidence.values()):
        raise ValueError("All five runtime verification checks must pass.")
    return "Site ready; distinct DB/user; required apps; HTTP ping passed."


def draft_plan(code, display_name, price_irr, interval, product_limit, storage_mib):
    """Draft commercial offer only; no entitlement or payment state is implied."""
    if not isinstance(code,str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,39}",code):
        raise ValueError("Invalid plan code.")
    if interval not in ("Monthly","Yearly"):
        raise ValueError("Invalid billing interval.")
    bounds=((price_irr,0,1_000_000_000_000),(product_limit,1,1_000_000),(storage_mib,1,1_048_576))
    if any(type(value) is not int or not low<=value<=high for value,low,high in bounds):
        raise ValueError("Invalid plan price or limits.")
    return {"plan_code":code,"display_name":label(display_name),"price_irr":price_irr,
            "billing_interval":interval,"product_limit":product_limit,"storage_mib":storage_mib,
            "status":"Draft"}
