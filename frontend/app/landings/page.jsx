import {LandingCards,LandingSwitch} from "../../components/landing-collection";
export const metadata={title:"گالری طراحی صفحه اصلی"};
export default function Page(){return <><LandingSwitch current="gallery"/><div className="shell page-intro"><span className="eyebrow">DESIGN EXPLORATION</span><h1>صفحه اصلی، چهار روایت.</h1><p>طراحی‌های متفاوت برای برند شاپونو را مقایسه کن. این انتخاب تنها یک پیش‌نمایش است و تنظیمات سایت زنده را تغییر نمی‌دهد.</p></div><LandingCards/></>}
