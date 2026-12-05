import {createOrbit} from "./orbit.js";

// Pure reversible storyboard. Time and pointer are optional, never needed for scroll choreography.
const clamp=(v,min=0,max=1)=>Math.min(max,Math.max(min,Number.isFinite(v)?v:min));
const frames=[
  {p:0,turn:25,tilt:22,spread:1.04,scale:1,chapter:"01 / IGNITION"},
  {p:.28,turn:112,tilt:34,spread:1.58,scale:1.04,chapter:"02 / SEPARATE"},
  {p:.58,turn:205,tilt:12,spread:1.9,scale:1.12,chapter:"03 / ORCHESTRATE"},
  {p:1,turn:315,tilt:30,spread:1.08,scale:1.15,chapter:"04 / YOUR WORLD"}
];
export function poseAt(progress,seconds=0,x=0,y=0){
  const p=clamp(progress),t=Math.max(0,Number.isFinite(seconds)?seconds:0);
  let i=frames.findIndex(f=>f.p>p);if(i<0)i=frames.length-1;
  const a=frames[Math.max(0,i-1)],b=frames[i],raw=clamp((p-a.p)/(b.p-a.p||1)),q=raw*raw*(3-2*raw);
  const lerp=k=>a[k]+(b[k]-a[k])*q;
  return {turn:lerp("turn")+t*19+clamp(x,-1,1)*18,tilt:lerp("tilt")+clamp(y,-1,1)*12,
    spread:lerp("spread")+.07*Math.sin(t*1.8),scale:lerp("scale"),chapter:frames.filter(f=>f.p<=p+1e-8).at(-1).chapter};
}

// Scroll is the clock: element-local, reversible, and independent of elapsed time.
export function sceneProgress(top,height,view,inset=0,stickyHeight=0){
  if(stickyHeight>0)return clamp((inset-top)/Math.max(1,height-stickyHeight));
  return entranceProgress(top,view,inset);
}
// Begin only when the target's top is already 24% into the usable viewport.
// Finish near the upper third, while the target remains in view.
// The optional tail cap lets the final section finish at the bottom of the document.
export function entranceProgress(top,view,inset=0,height=0,remaining=Infinity){
  const usable=Math.max(1,view-inset);
  const start=inset+usable*.76;
  const naturalEnd=inset+usable*.25;
  if(top>=view)return 0;
  if(top+Math.max(0,height)<=inset&&height>0)return 1;
  const distance=Math.max(1,start-naturalEnd);
  const limit=Number.isFinite(remaining)?Math.max(0,remaining):Infinity;
  // A fixed natural start; only compress the tail if the document cannot scroll far enough.
  const end=Math.max(naturalEnd,top-limit);
  return clamp((start-top)/Math.max(1,Math.min(distance,start-end)));
}
export function staggerProgress(p,index,count=3){
  const delay=count>1?.24*clamp(index/(count-1)):0;
  return clamp((clamp(p)-delay)/(1-delay));
}
const smooth=p=>p*p*(3-2*p);
// Three hold windows: reveal each world while centered, move the strip only between them.
export function galleryPose(progress){
  const p=clamp(progress);
  const slide=p<=.24?0:p<.38?smooth(clamp((p-.24)/.14)):p<=.62?1:p<.76?1+smooth(clamp((p-.62)/.14)):2;
  const ranges=[[0,.24],[.38,.62],[.76,1]];
  return {slide,active:Math.round(slide),worlds:ranges.map(([a,b])=>clamp((p-a)/(b-a)))};
}
// offsetTop/offsetHeight describe layout, not the current animated transform.
// This prevents an element from moving its own trigger and causing jitter.
function layoutTop(el){
  let y=0;
  for(let n=el;n;n=n.offsetParent)y+=n.offsetTop;
  return y-scrollY;
}
function visibleFraction(rect,view,inset=0){
  const h=Math.max(1,rect.height);
  return Math.max(0,Math.min(rect.bottom,view)-Math.max(rect.top,inset))/Math.min(h,Math.max(1,view-inset));
}
const chapterFa=["۰۱ / بیداری","۰۲ / جداسازی","۰۳ / هماهنگی","۰۴ / جهان تو"];
export function mountExperience({isPaused}){
  const root=document.documentElement,$=s=>document.querySelector(s),hero=$(".hero"),visual=$(".visual"),canvas=$("#orbit"),engine=$(".lab-engine"),mode=$(".lab-mode"),chapter=$("#lab-chapter"),cursor=$(".lab-cursor"),preview=$(".preview-stage"),progressBar=$(".lab-progress");
  const fine=matchMedia("(pointer:fine) and (hover:hover)"), reduced=matchMedia("(prefers-reduced-motion: reduce)");
  let renderer=null,frame=0,visible=true,active=true,last=0,elapsed=0,x=0,y=0,tx=0,ty=0;
  let previousPaused=true,needsDraw=true;
  const scenes=[...document.querySelectorAll("[data-scroll-scene]")];
  const steps=[...document.querySelectorAll(".journey-card")];
  const worlds=[...document.querySelectorAll(".world")];
  const gallery=$(".lab-gallery"),sticky=$(".gallery-sticky"),nav=$(".nav"),rail=$(".gallery-window");
  const tabs=[...document.querySelectorAll("[data-gallery-world]")];
  // Animate the actual visible content, not the top of a section that can be a screen earlier.
  const targets=[
    [".manifesto-grid h2","--title-p"],[".manifesto-grid > div","--copy-p"],
    [".journey-head h2","--title-p"],[".journey-head p","--copy-p"],
    [".studio-head h2","--title-p"],[".studio-head p","--copy-p"],
    [".studio .controls","--controls-p"],[".studio .preview-stage","--preview-p"],
    [".arch-intro h2","--title-p"],[".arch-intro p","--copy-p"],
    [".diagram .core","--core-p"],[".diagram .connectors","--wire-p"],
    [".diagram .tenants > div:nth-child(1)","--tenant-p"],
    [".diagram .tenants > div:nth-child(2)","--tenant-p"],
    [".diagram .tenants > div:nth-child(3)","--tenant-p"],
    [".closing h2","--title-p"],[".closing p","--copy-p"]
  ].map(([selector,prop])=>({el:$(selector),prop,selector}));
  const loops=[$(".visual"),$(".rail"),$(".connectors")];
  const intro=[...document.querySelectorAll(".hero-copy h1>span,.hero-copy p,.hero-copy .actions")];
  let lastScroll=NaN,lastLang="",lastPause=null;
  function updateStory(paused){
    const vh=innerHeight,navH=nav.offsetHeight;
    const remaining=Math.max(0,root.scrollHeight-vh-scrollY);
    const pin=getComputedStyle(sticky).position==="sticky";
    const railRect=rail.getBoundingClientRect();
    const nativeRail=!pin&&!paused&&rail.scrollWidth>rail.clientWidth+2;
    const center=railRect.left+railRect.width/2;
    const desktopSteps=getComputedStyle($(".journey-stack")).gridTemplateColumns.split(" ").length===3;
    const progressFor=el=>paused?1:entranceProgress(layoutTop(el),vh,navH,el.offsetHeight,remaining);
    // Read geometry before changing styles to avoid repeated synchronous layout.
    const sectionValues=scenes.map(section=>{
      const r=section.getBoundingClientRect();
      return {section,p:paused?1:sceneProgress(r.top,r.height,vh,navH,section===gallery&&pin?sticky.offsetHeight:0),entry:progressFor(section)};
    });
    const targetValues=targets.map(t=>({...t,p:progressFor(t.el)}));
    const stepValues=steps.map((el,i)=>({el,p:desktopSteps?staggerProgress(progressFor(el),i):progressFor(el),art:desktopSteps?staggerProgress(progressFor(el.querySelector(".step-art")),i):progressFor(el.querySelector(".step-art"))}));
    const worldValues=worlds.map(el=>{const r=el.getBoundingClientRect();const overlap=Math.max(0,Math.min(r.right,railRect.right)-Math.max(r.left,railRect.left));const fraction=clamp(overlap/Math.max(1,Math.min(r.width,railRect.width)));return {el,p:progressFor(el.querySelector(".world-art")),fraction,centerDistance:Math.abs(r.left+r.width/2-center)}});
    const loopValues=[...loops,...intro].map(el=>({el,visible:!paused&&visibleFraction(el.getBoundingClientRect(),vh,navH)>=(intro.includes(el)?.5:.2)}));
    for(const {section,p,entry} of sectionValues){
      set(section,"--scene-p",p.toFixed(5));set(section,"--entry",entry.toFixed(5));section.dataset.sceneProgress=p.toFixed(4);
      if(section===gallery){
        const shot=galleryPose(p);
        set(section,"--gallery-x",((root.dir==="rtl"?1:-1)*shot.slide*100/3).toFixed(5)+"%");
        const selected=pin?shot.active:nativeRail?worldValues.reduce((best,w,i)=>w.centerDistance<worldValues[best].centerDistance?i:best,0):worldValues.reduce((best,w,i)=>w.p>worldValues[best].p?i:best,0);
        section.dataset.activeWorld=String(selected);
        for(const [i,tab] of tabs.entries())tab.setAttribute("aria-pressed",String(i===selected));
        if(nativeRail)set(section,"--gallery-native-p",String(selected/Math.max(1,worlds.length-1)));
        for(const [i,{el,p:local,fraction}] of worldValues.entries()){
          const q=paused?1:pin?shot.worlds[i]:nativeRail?local*clamp((fraction-.2)/.8):local;
          set(el,"--world-p",q.toFixed(5));el.dataset.motionProgress=q.toFixed(4);
        }
      }
    }
    for(const {el,prop,p} of targetValues){
      set(el,prop,p.toFixed(5));el.dataset.motionProgress=p.toFixed(4);
    }
    for(const {el,p,art} of stepValues){
      set(el,"--step-entry",p.toFixed(5));set(el,"--art-p",art.toFixed(5));el.dataset.motionProgress=p.toFixed(4);
    }
    for(const {el,visible} of loopValues)el.dataset.inView=String(visible);
  }
  const rad=Math.PI/180;
  const set=(el,key,value)=>el.style.setProperty(key,value);
  function wake(){needsDraw=true;if(active&&!frame&&!document.hidden)frame=requestAnimationFrame(draw)}
  function resetPointer(){tx=ty=0;cursor.classList.remove("cursor-on","cursor-target")}
  function initialize(){
    try{renderer=createOrbit(canvas)}catch{renderer=null}
    visual.classList.toggle("ready",Boolean(renderer));
    visual.dataset.engine=renderer?"webgl":"css3d";
    mode.textContent=root.lang==="fa"?(renderer?"زنده / WebGL":"زنده / CSS سه‌بعدی"):(renderer?"LIVE / WEBGL":"LIVE / CSS 3D");
    wake();
  }
  function draw(now){
    frame=0;if(!active||document.hidden){last=0;return}
    const paused=isPaused(),dt=last?Math.min(.045,(now-last)/1000):0;last=now;
    const rect=hero.getBoundingClientRect(),distance=Math.max(1,hero.offsetHeight-hero.firstElementChild.offsetHeight);
    const heroPinned=getComputedStyle(hero.firstElementChild).position==="sticky";
    const p=heroPinned?clamp((nav.offsetHeight-rect.top)/distance):entranceProgress(layoutTop(visual),innerHeight,nav.offsetHeight,visual.offsetHeight);
    const full=clamp(scrollY/Math.max(1,root.scrollHeight-innerHeight));
    progressBar.style.transform="scaleX("+full+")";
    if(needsDraw||lastScroll!==scrollY||lastLang!==root.lang||lastPause!==paused){updateStory(paused);lastScroll=scrollY;lastLang=root.lang;lastPause=paused;mode.textContent=root.lang==="fa"?(renderer?"زنده / WebGL":"زنده / CSS سه‌بعدی"):(renderer?"LIVE / WEBGL":"LIVE / CSS 3D");}
    const onScreen=visible&&visibleFraction(visual.getBoundingClientRect(),innerHeight,nav.offsetHeight)>=.15;
    if(paused){elapsed=0;x=y=0}else if(onScreen){elapsed+=dt;x+=(tx-x)*.12;y+=(ty-y)*.12}
    if((onScreen||needsDraw||paused!==previousPaused)&&(needsDraw||!paused||paused!==previousPaused)){
      const pose=poseAt(paused?0:p,paused?0:elapsed,x,y);
      set(visual,"--rx",pose.tilt.toFixed(3)+"deg");set(visual,"--ry",pose.turn.toFixed(3)+"deg");
      set(visual,"--spread",pose.spread.toFixed(4));set(visual,"--scene-scale",pose.scale.toFixed(4));
      set(visual,"--chapter-progress",String(paused?0:p));set(hero,"--story-progress",String(paused?0:p));
      const code=pose.chapter.slice(0,2);chapter.textContent=root.lang==="fa"?chapterFa[Number(code)-1]:pose.chapter;hero.dataset.chapter=code;
      if(renderer)renderer.draw(pose.turn*rad,pose.tilt*rad,pose.spread,pose.scale);
    }
    needsDraw=false;previousPaused=paused;
    if(onScreen&&!paused)frame=requestAnimationFrame(draw);else last=0;
  }
  root.classList.add("motion-ready");initialize();
  const visibility=new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;last=0;wake()},{threshold:[0,.15,.25,.5]});visibility.observe(visual);
  const resize=new ResizeObserver(wake);resize.observe(hero);resize.observe(visual);for(const section of scenes)resize.observe(section);
  document.fonts?.ready.then(wake);
  visual.addEventListener("pointermove",e=>{if(isPaused()||!fine.matches)return;const r=visual.getBoundingClientRect();tx=clamp((e.clientX-r.left)/r.width*2-1,-1,1);ty=clamp((e.clientY-r.top)/r.height*2-1,-1,1);wake()});
  visual.addEventListener("pointerleave",()=>{tx=ty=0;wake()});
  document.addEventListener("pointermove",e=>{if(isPaused()||!fine.matches||reduced.matches){resetPointer();return}set(cursor,"--cx",e.clientX+"px");set(cursor,"--cy",e.clientY+"px");cursor.classList.add("cursor-on");cursor.classList.toggle("cursor-target",Boolean(e.target.closest?.("a,button")))},{passive:true});
  document.addEventListener("pointerout",e=>{if(!e.relatedTarget)resetPointer()});
  preview.addEventListener("pointermove",e=>{if(isPaused()||!fine.matches)return;const r=preview.getBoundingClientRect();set(preview,"--tilt-x",((.5-(e.clientY-r.top)/r.height)*9)+"deg");set(preview,"--tilt-y",(((e.clientX-r.left)/r.width-.5)*12)+"deg")});
  preview.addEventListener("pointerleave",()=>{set(preview,"--tilt-x","0deg");set(preview,"--tilt-y","0deg")});
  document.querySelectorAll("button[data-theme],button[data-color],button[data-device]").forEach(b=>b.addEventListener("click",()=>{if(!isPaused()&&!reduced.matches)$("#preview").animate([{opacity:.76,scale:".975"},{opacity:1,scale:"1"}],{duration:420,easing:"cubic-bezier(.16,1,.3,1)"})}));
  canvas.addEventListener("webglcontextlost",e=>{e.preventDefault();renderer?.dispose();renderer=null;visual.classList.remove("ready");visual.dataset.engine="css3d";mode.textContent=root.lang==="fa"?"زنده / CSS سه‌بعدی":"LIVE / CSS 3D";wake()});
  canvas.addEventListener("webglcontextrestored",initialize);
  window.addEventListener("scroll",wake,{passive:true});
  rail.addEventListener("scroll",wake,{passive:true});
  for(const [i,tab] of tabs.entries()){
    tab.addEventListener("click",()=>{
      const pin=getComputedStyle(sticky).position==="sticky";
      const behavior=isPaused()||reduced.matches?"instant":"smooth";
      if(pin){
        const top=gallery.getBoundingClientRect().top+scrollY-nav.offsetHeight;
        const travel=gallery.offsetHeight-sticky.offsetHeight;
        window.scrollTo({top:top+travel*[.12,.5,.88][i],behavior});
      }else if(!isPaused()&&rail.scrollWidth>rail.clientWidth+2){
        worlds[i].scrollIntoView({block:"nearest",inline:"center",behavior});
      }else{
        worlds[i].scrollIntoView({block:"start",behavior});
      }
      wake();
    });
  }
  document.addEventListener("visibilitychange",()=>{last=0;root.classList.toggle("lab-hidden",document.hidden);if(document.hidden){cancelAnimationFrame(frame);frame=0}else wake()});
  window.addEventListener("pagehide",e=>{if(!e.persisted){active=false;cancelAnimationFrame(frame);visibility.disconnect();resize.disconnect();renderer?.dispose();renderer=null}});
  window.addEventListener("pageshow",wake);
  return {wake(){if(isPaused()){resetPointer();set(preview,"--tilt-x","0deg");set(preview,"--tilt-y","0deg");for(const a of $("#preview").getAnimations())a.cancel()}wake()}};
}
