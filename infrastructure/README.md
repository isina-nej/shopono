# Shopono Frappe Commerce

این پوشه اسکلت اجرایی فاز اول نقشه‌راه است. یک Bench مشترک، MariaDB، دو Redis،
Nginx، وب‌سوکت، Scheduler و Workerهای کوتاه و طولانی دارد. هر فروشگاه با
`bench new-site` یک Site و دیتابیس مستقل می‌گیرد.

## شروع

```bash
cd /home/sina/Documents/project/shopono/infrastructure
cp .env.example .env
chmod +x scripts/*.sh
docker compose pull
docker compose up -d mariadb redis-cache redis-queue configurator
docker compose run --rm backend bash scripts/create-site.sh
docker compose up -d
```

آدرس محلی `http://127.0.0.1:8089` است. برای ساخت فروشگاه‌های مستقل:

```bash
./scripts/create-tenant.sh fashion.localhost
./scripts/create-tenant.sh mobile.localhost
./scripts/create-tenant.sh gold.localhost
```

## نکته معماری

`platform.localhost` و هر tenant یک Site مستقل هستند. دسترسی Super Admin باید
بعداً در App اختصاصی `commerce_platform` از APIهای محدود و audit log پیاده‌سازی
شود. فعلاً هیچ داده‌ای بین دیتابیس‌های tenant مشترک نیست.

نسخه‌های Webshop، Payments و Builder در مرحله بعد به image سفارشی اضافه می‌شوند.
این کار باید هنگام build image انجام شود، نه با نصب دستی داخل کانتینر زنده.

قالب Dockerfile این image در `images/custom/Dockerfile` قرار دارد. قبل از
استفاده تجاری، شاخه‌های واقعی سازگار با نسخه Frappe را در آن ثابت و image را
با CI بسازید.
