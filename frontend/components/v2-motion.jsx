"use client";
import {createContext,useContext,useEffect,useState} from "react";
import {MotionConfig,motion,useScroll} from "motion/react";
import Lenis from "lenis";
import {usePathname} from "next/navigation";
const Context=createContext(false);
export function useStill(){return useContext(Context)}
export default function MotionShell({children}){
 const pathname=usePathname();const classic=pathname?.replace(/\/$/,"")==="/landings/classic";
 // Render the same static shell during SSR and hydration; read OS preference after mount.
 const [reduced,setReduced]=useState(null);const [paused,setPaused]=useState(false);const still=Boolean(classic||reduced!==false||paused); const {scrollYProgress}=useScroll();
 useEffect(()=>{const media=matchMedia("(prefers-reduced-motion: reduce)");const update=()=>setReduced(media.matches);update();media.addEventListener("change",update);return()=>media.removeEventListener("change",update)},[]);
 useEffect(()=>{if(still)return; const lenis=new Lenis({autoRaf:true,smoothWheel:true,syncTouch:false,anchors:true});return()=>lenis.destroy()},[still]);
 if(classic)return <Context.Provider value={true}>{children}</Context.Provider>;
 return <Context.Provider value={still}><MotionConfig reducedMotion={still?"always":"user"}><div data-motion={still?"off":"on"} className="v2-root"><motion.div className="v2-progress" style={{scaleX:still?0:scrollYProgress}} aria-hidden="true"/><button type="button" className="v2-pause" aria-pressed={still} disabled={reduced!==false} onClick={()=>setPaused(v=>!v)}>{still?"حرکت: خاموش":"توقف حرکت"}</button>{children}</div></MotionConfig></Context.Provider>
}
export function Reveal({children,className=""}){const still=useStill();return <motion.div className={className} initial={false} whileInView={still?{}:{y:[24,0],opacity:[.25,1]}} viewport={{once:true,amount:.15}} transition={{duration:.7,ease:[.22,1,.36,1]}}>{children}</motion.div>}
