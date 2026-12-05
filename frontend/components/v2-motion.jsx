"use client";
import {createContext,useContext,useEffect,useState} from "react";
import {MotionConfig,motion,useScroll,useReducedMotion} from "motion/react";
import Lenis from "lenis";
import {usePathname} from "next/navigation";
const Context=createContext(false);
export function useStill(){return useContext(Context)}
export default function MotionShell({children}){
 const pathname=usePathname();const classic=pathname?.replace(/\/$/,"")==="/landings/classic";
 const reduced=useReducedMotion(); const [paused,setPaused]=useState(false); const still=Boolean(classic||reduced||paused); const {scrollYProgress}=useScroll();
 useEffect(()=>{if(still)return; const lenis=new Lenis({autoRaf:true,smoothWheel:true,syncTouch:false,anchors:true});return()=>lenis.destroy()},[still]);
 if(classic)return <Context.Provider value={true}>{children}</Context.Provider>;
 return <Context.Provider value={still}><MotionConfig reducedMotion={still?"always":"user"}><div data-motion={still?"off":"on"} className="v2-root"><motion.div className="v2-progress" style={{scaleX:still?0:scrollYProgress}} aria-hidden="true"/><button type="button" className="v2-pause" aria-pressed={still} disabled={Boolean(reduced)} onClick={()=>setPaused(v=>!v)}>{still?"حرکت: خاموش":"توقف حرکت"}</button>{children}</div></MotionConfig></Context.Provider>
}
export function Reveal({children,className=""}){const still=useStill();return <motion.div className={className} initial={false} whileInView={still?{}:{y:[24,0],opacity:[.25,1]}} viewport={{once:true,amount:.15}} transition={{duration:.7,ease:[.22,1,.36,1]}}>{children}</motion.div>}
