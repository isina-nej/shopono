app_name = "commerce_merchant"
app_title = "Shopono Merchant"
app_publisher = "Shopono"
app_description = "Tenant-local merchant and customer experience"
app_email = "contact@shopono.invalid"
app_license = "Unlicensed"
required_apps = ["erpnext", "webshop"]
before_install = "commerce_merchant.security.assert_merchant_site"
