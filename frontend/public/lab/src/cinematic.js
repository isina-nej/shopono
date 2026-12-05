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
export function mountExperience({isPaused}){
  const root=document.documentElement,$=s=>document.querySelector(s),hero=$(".hero"),visual=$(".visual"),canvas=$("#orbit"),engine=$(".lab-engine"),mode=$(".lab-mode"),chapter=$("#lab-chapter"),cursor=$(".lab-cursor"),preview=$(".preview-stage"),progressBar=$(".lab-progress");
  const fine=matchMedia("(pointer:fine) and (hover:hover)"), reduced=matchMedia("(prefers-reduced-motion: reduce)");
  let renderer=null,frame=0,visible=true,active=true,last=0,elapsed=0,x=0,y=0,tx=0,ty=0;
  let previousPaused=true,needsDraw=true;
  const rad=Math.PI/180;
  const set=(el,key,value)=>el.style.setProperty(key,value);
  function wake(){needsDraw=true;if(active&&!frame&&!document.hidden)frame=requestAnimationFrame(draw)}
  function resetPointer(){tx=ty=0;cursor.classList.remove("cursor-on","cursor-target")}
  function initialize(){
    try{renderer=createOrbit(canvas)}catch{renderer=null}
    visual.classList.toggle("ready",Boolean(renderer));
    visual.dataset.engine=renderer?"webgl":"css3d";
    mode.textContent=renderer?"LIVE / WEBGL":"LIVE / CSS 3D";
    wake();
  }
  function draw(now){
    frame=0;if(!active||document.hidden){last=0;return}
    const paused=isPaused(),dt=last?Math.min(.045,(now-last)/1000):0;last=now;
    const rect=hero.getBoundingClientRect(),distance=Math.max(1,hero.offsetHeight-hero.firstElementChild.offsetHeight);
    const p=clamp(-rect.top/(distance>1?distance:Math.max(1,rect.height*.75)));
    const full=clamp(scrollY/Math.max(1,root.scrollHeight-innerHeight));
    progressBar.style.transform="scaleX("+full+")";
    if(paused){elapsed=0;x=y=0}else if(visible){elapsed+=dt;x+=(tx-x)*.12;y+=(ty-y)*.12}
    if(visible&&(needsDraw||!paused||paused!==previousPaused)){
      const pose=poseAt(paused?0:p,paused?0:elapsed,x,y);
      set(visual,"--rx",pose.tilt.toFixed(3)+"deg");set(visual,"--ry",pose.turn.toFixed(3)+"deg");
      set(visual,"--spread",pose.spread.toFixed(4));set(visual,"--scene-scale",pose.scale.toFixed(4));
      set(visual,"--chapter-progress",String(paused?0:p));set(hero,"--story-progress",String(paused?0:p));
      chapter.textContent=pose.chapter;hero.dataset.chapter=pose.chapter.slice(0,2);
      if(renderer)renderer.draw(pose.turn*rad,pose.tilt*rad,pose.spread,pose.scale);
    }
    needsDraw=false;previousPaused=paused;
    if(visible&&!paused)frame=requestAnimationFrame(draw);else last=0;
  }
  root.classList.add("motion-ready");initialize();
  const visibility=new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;last=0;wake()},{rootMargin:"90px"});visibility.observe(hero);
  const resize=new ResizeObserver(wake);resize.observe(hero);resize.observe(visual);
  const reveals=new IntersectionObserver(entries=>{for(const entry of entries){if(entry.isIntersecting){entry.target.classList.add("revealed");reveals.unobserve(entry.target)}}},{threshold:.12});
  for(const el of document.querySelectorAll(".manifesto-grid,.studio-head,.studio-work,.arch-intro,.diagram,.closing-inner")){
    el.classList.add("lab-reveal");reveals.observe(el);
  }
  visual.addEventListener("pointermove",e=>{if(isPaused()||!fine.matches)return;const r=visual.getBoundingClientRect();tx=clamp((e.clientX-r.left)/r.width*2-1,-1,1);ty=clamp((e.clientY-r.top)/r.height*2-1,-1,1);wake()});
  visual.addEventListener("pointerleave",()=>{tx=ty=0;wake()});
  document.addEventListener("pointermove",e=>{if(isPaused()||!fine.matches||reduced.matches){resetPointer();return}set(cursor,"--cx",e.clientX+"px");set(cursor,"--cy",e.clientY+"px");cursor.classList.add("cursor-on");cursor.classList.toggle("cursor-target",Boolean(e.target.closest?.("a,button")))},{passive:true});
  document.addEventListener("pointerout",e=>{if(!e.relatedTarget)resetPointer()});
  preview.addEventListener("pointermove",e=>{if(isPaused()||!fine.matches)return;const r=preview.getBoundingClientRect();set(preview,"--tilt-x",((.5-(e.clientY-r.top)/r.height)*9)+"deg");set(preview,"--tilt-y",(((e.clientX-r.left)/r.width-.5)*12)+"deg")});
  preview.addEventListener("pointerleave",()=>{set(preview,"--tilt-x","0deg");set(preview,"--tilt-y","0deg")});
  document.querySelectorAll("button[data-theme],button[data-color],button[data-device]").forEach(b=>b.addEventListener("click",()=>{if(!isPaused()&&!reduced.matches)$("#preview").animate([{opacity:.76,scale:".975"},{opacity:1,scale:"1"}],{duration:420,easing:"cubic-bezier(.16,1,.3,1)"})}));
  canvas.addEventListener("webglcontextlost",e=>{e.preventDefault();renderer?.dispose();renderer=null;visual.classList.remove("ready");visual.dataset.engine="css3d";mode.textContent="LIVE / CSS 3D";wake()});
  canvas.addEventListener("webglcontextrestored",initialize);
  window.addEventListener("scroll",wake,{passive:true});
  document.addEventListener("visibilitychange",()=>{last=0;if(document.hidden){cancelAnimationFrame(frame);frame=0}else wake()});
  window.addEventListener("pagehide",e=>{if(!e.persisted){active=false;cancelAnimationFrame(frame);visibility.disconnect();resize.disconnect();reveals.disconnect();renderer?.dispose();renderer=null}});
  window.addEventListener("pageshow",wake);
  return {wake(){if(isPaused()){resetPointer();set(preview,"--tilt-x","0deg");set(preview,"--tilt-y","0deg");for(const a of $("#preview").getAnimations())a.cancel()}wake()}};
}
