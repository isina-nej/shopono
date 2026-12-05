import {notFound} from "next/navigation";
import {alternativeLandings} from "../../../lib/landings.mjs";
import OrbitLanding from "../../../components/orbit-landing";
import LandingAlternative from "../../../components/landing-alternative";
export const dynamicParams=false;
export function generateStaticParams(){return alternativeLandings.map(l=>({slug:l.slug}))}
export async function generateMetadata({params}){const {slug}=await params;return {title:alternativeLandings.find(l=>l.slug===slug)?.name||"طرح صفحه اصلی"}}
export default async function Page({params}){const {slug}=await params;if(!alternativeLandings.some(l=>l.slug===slug))notFound();return slug==="orbit"?<OrbitLanding/>:<LandingAlternative slug={slug}/>}
