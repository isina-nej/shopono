export function nextNavState(y,current='wide'){return current==='compact'?(y<=24?'wide':'compact'):(y>=64?'compact':'wide');}
if(typeof window!=='undefined'){
 const header=document.querySelector('.resonance-nav'),toggle=header?.querySelector('.nav-toggle'),links=header?.querySelector('#resonance-links');
 if(header&&toggle&&links){header.classList.add('nav-enhanced');const narrow=matchMedia('(max-width:900px)');let frame=0;
 function refresh(){frame=0;header.dataset.navState=nextNavState(window.scrollY,header.dataset.navState);}
 function schedule(){if(!frame)frame=requestAnimationFrame(refresh);}
 function setOpen(open,focus=false){toggle.setAttribute('aria-expanded',String(open));toggle.textContent=open?'×':'☰';links.classList.toggle('is-open',open);if(focus)toggle.focus();}
 toggle.addEventListener('click',()=>setOpen(toggle.getAttribute('aria-expanded')!=='true'));
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&toggle.getAttribute('aria-expanded')==='true'){e.preventDefault();setOpen(false,true);}});
 document.addEventListener('pointerdown',e=>{if(!header.contains(e.target))setOpen(false);});links.addEventListener('click',e=>{if(e.target.closest('a'))setOpen(false);});
 narrow.addEventListener('change',()=>setOpen(false));addEventListener('scroll',schedule,{passive:true});addEventListener('pageshow',refresh);refresh();}
}
