const root=document.documentElement,cursor=document.querySelector('#cursor'),progress=document.querySelector('.scroll-progress'),fine=matchMedia('(pointer:fine) and (hover:hover)'),reduce=matchMedia('(prefers-reduced-motion:reduce)');
let card=null,button=null,frame=0,lastX=0,lastY=0;
const enabled=()=>fine.matches&&!reduce.matches&&!root.classList.contains('still');
function clear(){cursor.dataset.visible='false';cursor.dataset.down='false';if(card){card.style.removeProperty('--rx');card.style.removeProperty('--ry');card=null;}if(button){button.style.removeProperty('--mx');button.style.removeProperty('--my');button=null;}}
function reset(){root.classList.toggle('has-cursor',enabled());if(!enabled())clear();}
function draw(){frame=0;cursor.style.transform='translate3d('+lastX+'px,'+lastY+'px,0)';}
document.addEventListener('pointermove',e=>{
 if(!enabled()||e.pointerType!=='mouse')return;
 lastX=e.clientX;lastY=e.clientY;cursor.dataset.visible='true';if(!frame)frame=requestAnimationFrame(draw);
 const next=e.target.closest('.project'),link=e.target.closest('a,button,summary'),mag=e.target.closest('.pill');
 cursor.dataset.kind=next?'card':link?'link':'default';
 if(card&&card!==next){card.style.removeProperty('--rx');card.style.removeProperty('--ry');}
 card=next;if(card){const r=card.getBoundingClientRect();card.style.setProperty('--rx',((e.clientY-r.top)/r.height-.5)*-5+'deg');card.style.setProperty('--ry',((e.clientX-r.left)/r.width-.5)*7+'deg');}
 if(button&&button!==mag){button.style.removeProperty('--mx');button.style.removeProperty('--my');}
 button=mag;if(button){const r=button.getBoundingClientRect();button.style.setProperty('--mx',((e.clientX-r.left)/r.width-.5)*8+'px');button.style.setProperty('--my',((e.clientY-r.top)/r.height-.5)*5+'px');}
},{passive:true});
document.addEventListener('pointerout',e=>{if(!e.relatedTarget)clear();});
document.addEventListener('pointerdown',()=>cursor.dataset.down='true');addEventListener('pointerup',()=>cursor.dataset.down='false');addEventListener('blur',clear);
fine.addEventListener('change',reset);reduce.addEventListener('change',reset);document.querySelector('#motion').addEventListener('click',()=>{reset();scroll();});reset();
let scrollFrame=0;
function scroll(){scrollFrame=0;const y=scrollY,p=Math.min(1,Math.max(0,y/Math.max(1,document.documentElement.scrollHeight-innerHeight)));progress.style.transform='scaleX('+p+')';const hero=document.querySelector('.hero-core');if(hero)hero.style.setProperty('--drift',enabled()?Math.min(50,y*.075)+'px':'0px');}
addEventListener('scroll',()=>{if(!scrollFrame)scrollFrame=requestAnimationFrame(scroll);},{passive:true});scroll();
