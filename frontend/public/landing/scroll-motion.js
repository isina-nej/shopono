// Reversible, viewport-relative motion. Read geometry first, then write CSS variables.
export const clamp=(n,min=0,max=1)=>Math.max(min,Math.min(max,n));
export function entryProgress(top,height,viewport,delay=0){
  return clamp((viewport*.98-top-delay)/Math.max(1,Math.min(height,viewport*.65)+viewport*.20));
}
if(typeof window!=='undefined'){
 const root=document.documentElement;
 const media=matchMedia('(prefers-reduced-motion: reduce)');
 const sections=[...document.querySelectorAll('main>section')];
 const links=[...document.querySelectorAll('.chapter-rail a')];
 const hero=document.querySelector('.hero');
 const nodes=[...document.querySelectorAll('.section h2,.section p,.strip span,.project .art,.project-title,.project-type,.services details,.actions .pill')];
 let frame=0;
 function schedule(){if(!frame)frame=requestAnimationFrame(render);}
 function render(){
  frame=0;
  const reduced=media.matches||root.classList.contains('still');
  root.classList.toggle('scroll-motion',!reduced);
  const vh=Math.max(1,innerHeight);
  const rects=sections.map(el=>el.getBoundingClientRect());
  const samples=reduced?[]:nodes.map(el=>({el,rect:el.getBoundingClientRect()}));
  let active=0;
  rects.forEach((rect,i)=>{if(rect.top<=vh*.45)active=i;});
  links.forEach((link,i)=>{if(i===active)link.setAttribute('aria-current','location');else link.removeAttribute('aria-current');});
  if(reduced)return;
  hero.style.setProperty('--hero-scroll',clamp(-rects[0].top/Math.max(vh,rects[0].height-vh)).toFixed(4));
  sections.forEach((el,i)=>el.style.setProperty('--chapter-progress',clamp((vh-rects[i].top)/(vh+rects[i].height)).toFixed(4)));
  for(const {el,rect} of samples){
   const parent=el.closest('.project');
   const index=parent?Array.prototype.indexOf.call(parent.parentElement.children,parent):Array.prototype.indexOf.call(el.parentElement.children,el);
   const p=entryProgress(rect.top,rect.height,vh,Math.max(0,index%3)*12);
   el.style.setProperty('--enter',p.toFixed(4));
   el.style.setProperty('--offset',(1-p).toFixed(4));
   el.style.setProperty('--direction',index%2?'1':'-1');
   el.style.setProperty('--pass',clamp((vh-rect.top)/(vh+rect.height)).toFixed(4));
  }
 }
 addEventListener('scroll',schedule,{passive:true});
 addEventListener('resize',schedule,{passive:true});
 media.addEventListener('change',schedule);
 document.querySelector('#motion').addEventListener('click',schedule);
 document.addEventListener('visibilitychange',schedule);
 document.fonts?.ready.then(schedule);
 if('ResizeObserver' in window){const ro=new ResizeObserver(schedule);ro.observe(document.querySelector('main'));}
 schedule();
}
