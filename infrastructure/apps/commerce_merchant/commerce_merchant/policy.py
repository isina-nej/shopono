"""Pure access policy; no request parameters can select a Site or role."""
MERCHANT_ROLES = frozenset({"Sales User", "Sales Manager", "Stock User", "Stock Manager"})
REQUIRED_APPS = frozenset({"frappe", "erpnext", "webshop", "payments", "builder"})
PLATFORM_ROLES = frozenset({"Shopono Platform Owner", "Shopono Platform Operator"})
FORBIDDEN_SITES = frozenset({"platform.localhost", "platform-dev.localhost", "shop-lab.localhost"})

def site_allowed(site, apps, scripts_enabled):
    return (isinstance(site, str) and site not in FORBIDDEN_SITES
            and REQUIRED_APPS <= set(apps)
            and not set(apps).intersection({"commerce_platform", "shop"})
            and not scripts_enabled)

def allows(user, user_type, roles, audience):
    roles = set(roles)
    if not user or user == "Guest" or roles.intersection(PLATFORM_ROLES):
        return False
    if audience == "merchant":
        return user_type == "System User" and (user == "Administrator" or bool(roles & MERCHANT_ROLES))
    if audience == "customer":
        return user != "Administrator" and user_type == "Website User" and "Customer" in roles and not roles & (MERCHANT_ROLES | {"System Manager", "Desk User"})
    return False

# Fixed native DocTypes and destinations. Permission checks still apply to every list.
MERCHANT_SECTIONS = (
    ("Item", "محصولات", "/app/item"),
    ("Sales Order", "سفارش‌ها", "/app/sales-order"),
    ("Customer", "مشتریان", "/app/customer"),
    ("Warehouse", "انبارها", "/app/warehouse"),
)
CUSTOMER_LINKS = (
    ("فروشگاه", "/all-products"),
    ("سبد خرید", "/cart"),
    ("سفارش‌های من", "/orders"),
    ("فاکتورهای من", "/invoices"),
    ("حساب کاربری", "/me"),
)
