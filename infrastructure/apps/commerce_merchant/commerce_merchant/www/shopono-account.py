from commerce_merchant.views import customer_context

no_cache = 1

def get_context(context):
    customer_context(context)
