"use client";
import {createContext,useContext,useEffect,useState,useSyncExternalStore} from "react";
import {MotionConfig,motion,useScroll} from "motion/react";
import Lenis from "lenis";
const Context=createContext(false);
const reducedQuery='(prefers-reduced-motion: reduce)';
function subscribeReduced(listener){const m=window.matchMedia(reducedQuery);m.addEventListener('change',listener);return()=>m.removeEventListener('change',listener)}
const readReduced=()=>window.matchMedia(reducedQuery).matches;
const serverReduced=()=>false;
export function useStill(){return useContext(Context)}
export default function MotionShell({children}){
 const reduced=useSyncExternalStore(subscribeReduced,readReduced,serverReduced); const [paused,setPaused]=useState(false); const still=Boolean(reduced||paused); const {scrollYProgress}=useScroll();
 useEffect(()=>{if(still||readReduced())return; const lenis=new Lenis({autoRaf:true,smoothWheel:true,syncTouch:false,anchors:true});return()=>lenis.destroy()},[still]);
 return <Context.Provider value={still}><MotionConfig reducedMotion={still?"always":"user"}><div data-motion={still?"off":"on"} className="v2-root"><motion.div className="v2-progress" style={{scaleX:still?0:scrollYProgress}} aria-hidden="true"/><button type="button" className="v2-pause" aria-pressed={still} disabled={Boolean(reduced)} onClick={()=>setPaused(v=>!v)}>{still?"حرکت: خاموش":"توقف حرکت"}</button>{children}</div></MotionConfig></Context.Provider>
}
export function Reveal({children,className=""}){const still=useStill();return <motion.div className={className} initial={false} whileInView={still?{}:{y:[24,0],opacity:[.25,1]}} viewport={{once:true,amount:.15}} transition={{duration:.7,ease:[.22,1,.36,1]}}>{children}</motion.div>}
