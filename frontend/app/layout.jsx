import "@fontsource-variable/vazirmatn";
import "lenis/dist/lenis.css";
import MotionShell from "../components/v2-motion";
import "./globals.css";
import "./v2.css";
import "./v3.css";
import {Header,Footer} from "../components/site";
export const metadata={title:{default:"شاپونو | فروشگاهت، به سبک خودت",template:"%s | شاپونو"},description:"نسخه نمایشی وب‌سایت رسمی شاپونو؛ انتخاب مسیر فروشگاه آماده، نیمه‌اختصاصی یا اختصاصی.",robots:{index:false,follow:false}};
export default function RootLayout({children}){return <html lang="fa" dir="rtl"><body><a href="#main" className="skip-link">رفتن به محتوای اصلی</a><MotionShell><Header/><main id="main">{children}</main><Footer/></MotionShell></body></html>}
