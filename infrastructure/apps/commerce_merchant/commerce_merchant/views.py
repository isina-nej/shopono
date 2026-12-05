"""Read-only view models. ERPNext/Frappe remain the source of truth."""
import frappe
from commerce_merchant import policy
from commerce_merchant.security import require_audience

def merchant_context(context):
    require_audience("merchant")
    context.no_cache = 1
    context.title = "مدیریت فروشگاه شاپونو"
    sections = []
    for doctype, title, route in policy.MERCHANT_SECTIONS:
        if not frappe.has_permission(doctype, "read"):
            continue
        # get_list enforces the current user's Frappe record permissions; no get_all.
        rows = frappe.get_list(doctype, fields=["name"], order_by="modified desc, name asc", page_length=5)
        sections.append({"title": title, "route": route, "recent": [row["name"] for row in rows]})
    context.sections = sections

def customer_context(context):
    require_audience("customer")
    context.no_cache = 1
    context.title = "حساب کاربری شاپونو"
    # Delegate order, invoice, cart and profile authorization to the native portal.
    # No customer IDs, cross-Site queries, or unfiltered commerce data.
    context.links = [{"title": title, "route": route} for title, route in policy.CUSTOMER_LINKS]
