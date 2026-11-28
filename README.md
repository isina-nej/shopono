# Shopono

فاز اول فروشگاه‌ساز Shopono بر پایه Frappe و ERPNext در مسیر
`infrastructure/` آماده شده است.

## معماری اجراشده

- یک image مشترک Frappe/ERPNext
- یک Bench مشترک برای همه Siteها
- MariaDB با دیتابیس مستقل برای هر Site
- Redis جدا برای cache و queue
- WebSocket، Scheduler و Workerهای short/long
- Nginx روی پورت توسعه 8089

راهنمای اجرای Docker در
[`infrastructure/README.md`](infrastructure/README.md) قرار دارد.
