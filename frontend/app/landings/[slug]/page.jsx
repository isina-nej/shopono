import {notFound} from "next/navigation";
import {alternativeLandings} from "../../../lib/landings.mjs";
import OrbitLanding from "../../../components/orbit-landing";
import LandingAlternative from "../../../components/landing-alternative";
import ClassicHome from "../../../components/classic-home";
import CreativeHome from "../../../components/creative-home";
import {LandingSwitch} from "../../../components/landing-collection";
export const dynamicParams=false;
export function generateStaticParams(){return alternativeLandings.map(l=>({slug:l.slug}))}
export async function generateMetadata({params}){const {slug}=await params;return {title:alternativeLandings.find(l=>l.slug===slug)?.name||"طرح صفحه اصلی"}}
export default async function Page({params}){const {slug}=await params;if(!alternativeLandings.some(l=>l.slug===slug))notFound();if(slug==="classic")return <div className="classic-archive"><LandingSwitch current={slug}/><ClassicHome/></div>;if(slug==="creative")return <><LandingSwitch current={slug}/><CreativeHome/></>;return slug==="orbit"?<OrbitLanding/>:<LandingAlternative slug={slug}/>}
