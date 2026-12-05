from commerce_merchant.views import merchant_context

no_cache = 1

def get_context(context):
    merchant_context(context)
