import "./globals.css";
import {Header,Footer} from "../components/site";
export const metadata={title:{default:"شاپونو | فروشگاهت، به سبک خودت",template:"%s | شاپونو"},description:"نسخه نمایشی وب‌سایت رسمی شاپونو؛ انتخاب مسیر فروشگاه آماده، نیمه‌اختصاصی یا اختصاصی.",robots:{index:false,follow:false}};
export default function RootLayout({children}){return <html lang="fa" dir="rtl"><body><a href="#main" className="skip-link">رفتن به محتوای اصلی</a><Header/><main id="main">{children}</main><Footer/></body></html>}
