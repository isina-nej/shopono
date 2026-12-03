import {notFound} from "next/navigation";import {stores} from "../../../lib/catalog.mjs";import Demo from "../../../components/demo";import {PageIntro,ButtonLink} from "../../../components/site";
export function generateStaticParams(){return stores.map(s=>({slug:s.slug}))}
export const dynamicParams=false;
export default async function Page({params}){const {slug}=await params;const store=stores.find(s=>s.slug===slug);if(!store)notFound();return <><PageIntro eyebrow="DEMO / پیش‌نمایش" title={"پیش‌نمایش "+store.name} description="این نمایش محلی است و به محصولات، سبد خرید یا اطلاعات واقعی متصل نیست."><ButtonLink href={"/stores/"+store.slug+"/"} secondary>بازگشت به جزئیات</ButtonLink></PageIntro><section className="shell section compact"><Demo store={store}/></section></>}
