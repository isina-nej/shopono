"use client";
import {useEffect,useRef,useState} from "react";
import Link from "next/link";
import {motion,useMotionValueEvent,useScroll,useTransform} from "motion/react";
import {useStill} from "./v2-motion";
import {ButtonLink} from "./site";
import {ProductArt,StorePreview} from "./store-preview";
import {stores} from "../lib/catalog.mjs";
import {chapterIndex,chapters,sample} from "../lib/cinematic.mjs";

function useDesktop(){
  const [desktop,setDesktop]=useState(false);
  useEffect(()=>{
    const media=window.matchMedia("(min-width: 1000px) and (min-height: 640px) and (pointer: fine)");
    const update=()=>setDesktop(media.matches);
    update();
    media.addEventListener("change",update);
    return()=>media.removeEventListener("change",update);
  },[]);
  return desktop;
}
function useChannel(progress,name){return useTransform(progress,p=>sample(name,p))}
function Panel({store,kind}){
  if(kind==="products")return <div className="v3-panel-content"><div className="v3-panel-top"><span>02 / CATALOG</span><span>↗</span></div><strong>محصولات</strong><div className="v3-product-stack">{store.products.slice(0,3).map((item,i)=><div key={item}><ProductArt tone={store.tone} kind={i}/><span>{item}</span></div>)}</div><div className="v3-panel-rule"/></div>;
  return <div className="v3-panel-content"><div className="v3-panel-top"><span>03 / CONTROL</span><span>✳</span></div><strong>مدیریت فروشگاه</strong><div className="v3-dash-chart">{[30,48,38,64,55,83,70,95].map((h,i)=><i key={i} style={{height:h+"%"}}/>)}</div><div className="v3-dash-label"><span>سفارش‌ها</span><span>موجودی</span></div><div className="v3-panel-rule"/><small>پیش‌نمایش مفهومی</small></div>;
}
export default function CinematicHero(){
  const still=useStill();
  const desktop=useDesktop();
  const active=desktop&&!still;
  const section=useRef(null);
  const [selected,setSelected]=useState(0);
  const [chapter,setChapter]=useState(0);
  const store=stores[selected];
  const {scrollYProgress:progress}=useScroll({target:section,offset:["start start","end end"]});
  useMotionValueEvent(progress,"change",p=>setChapter(chapterIndex(p)));
  const rotateY=useChannel(progress,"turn"),rotateX=useChannel(progress,"tilt");
  const scale=useChannel(progress,"scale"),left=useChannel(progress,"left"),right=useChannel(progress,"right");
  const depth=useChannel(progress,"depth"),wings=useChannel(progress,"wings"),platform=useChannel(progress,"platform"),wash=useChannel(progress,"wash");
  const leftTransform=useTransform(()=> "translate3d("+left.get()+"px,-26px,"+depth.get()+"px) rotateY(-12deg)");
  const rightTransform=useTransform(()=> "translate3d("+right.get()+"px,26px,"+depth.get()+"px) rotateY(12deg)");
  const view=chapters[active?chapter:0];
  return <section ref={section} className="v3-hero" data-cinematic={active?"active":"static"} data-chapter={view.id} aria-label="معرفی شاپونو">
    <div className="v3-sticky">
      <div className="v3-grain" aria-hidden="true"/>
      <div className="v3-scene-top" dir="ltr"><span>SHOPONO / DIGITAL COMMERCE</span><span>DESIGN STUDY — 003</span></div>
      <div className="shell v3-composition">
        <div className="v3-copy">
          <span className="v3-kicker"><i/> استودیو تجارت دیجیتال</span>
          <h1>فقط فروشگاه نساز.<br/><em>یک برند بساز.</em></h1>
          <p>از یک طرح آماده تا تجربه‌ای کاملاً اختصاصی؛ فروشگاه آنلاینت را به سبک خودت بساز.</p>
          <div className="actions"><ButtonLink href="/stores/">انتخاب فروشگاه</ButtonLink><ButtonLink secondary href="/request/">راهنمای انتخاب</ButtonLink></div>
          <small>نسخه نمایشی · خرید واقعی هنوز فعال نیست</small>
        </div>
        <div className="v3-stage">
          <div className="v3-stage-floor" aria-hidden="true"/>
          <motion.div className="v3-camera" aria-hidden="true" style={active?{scale}:undefined}>
            <motion.div className="v3-rig" style={active?{rotateY,rotateX}:undefined}>
              <motion.div className="v3-wing v3-wing-left" style={active?{transform:leftTransform,opacity:wings}:undefined}><Panel store={store} kind="products"/></motion.div>
              <motion.div className="v3-wing v3-wing-right" style={active?{transform:rightTransform,opacity:wings}:undefined}><Panel store={store} kind="control"/></motion.div>
              <div className="v3-device"><div className="v3-device-edge"/><div className="v2-float-main v3-screen"><StorePreview store={store} large/></div><div className="v3-device-brand" dir="ltr">shopono<span>.</span></div></div>
            </motion.div>
          </motion.div>
          <motion.div className="v3-stage-caption" style={active?{opacity:platform}:undefined}><span dir="ltr">{view.number} / 04</span><span>{view.title}</span><small>{view.description}</small></motion.div>
        </div>
      </div>
      <motion.div className="v3-wash" aria-hidden="true" style={active?{opacity:wash}:{opacity:0}}/>
      <div className="shell v3-hero-bottom">
        <div className="v3-selector" role="group" aria-label="انتخاب طرح هرو">{stores.map((s,i)=><button type="button" key={s.slug} aria-pressed={i===selected} onClick={()=>setSelected(i)}>{s.name}</button>)}</div>
        <div className="v3-scroll-note"><span dir="ltr">SCROLL TO EXPLORE</span><span aria-hidden="true">↓</span><motion.i style={{scaleX:active?progress:0}}/></div>
      </div>
    </div>
  </section>;
}
