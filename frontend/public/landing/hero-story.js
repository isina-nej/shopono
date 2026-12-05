// Original 2D cinematic illustration with layered depth. No assets, audio or scroll hijacking.
export const clampStory=(n)=>Math.max(0,Math.min(1,n));
export function storyProgress(top,stageHeight,pinHeight){return clampStory(-top/Math.max(1,stageHeight-pinHeight));}
export function walkerPosition(p,w){return w*(-.09+1.18*clampStory(p));}
function random(seed){let s=seed>>>0;return ()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296;};}
const rnd=random(713),buildings=Array.from({length:44},()=>({h:.08+rnd()*.24,w:.028+rnd()*.052,light:rnd()})),drops=Array.from({length:170},()=>({x:rnd(),y:rnd(),length:9+rnd()*23,depth:rnd(),speed:.7+rnd()*1.8})),puddles=Array.from({length:24},()=>({x:rnd(),y:rnd(),w:.025+rnd()*.1}));
const wrap=(n,m)=>((n%m)+m)%m;
function line(c,a,b,width,color){c.beginPath();c.moveTo(...a);c.lineTo(...b);c.strokeStyle=color;c.lineWidth=width;c.lineCap='round';c.stroke();}
function ellipse(c,x,y,rx,ry,color){c.beginPath();c.ellipse(x,y,rx,ry,0,0,Math.PI*2);c.fillStyle=color;c.fill();}
function poly(c,points,color){c.beginPath();c.moveTo(...points[0]);points.slice(1).forEach(p=>c.lineTo(...p));c.closePath();c.fillStyle=color;c.fill();}
function glow(c,x,y,r,color){const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,color);g.addColorStop(1,'transparent');c.fillStyle=g;c.fillRect(x-r,y-r,r*2,r*2);}
function skyline(c,w,h,p){
 for(let layer=0;layer<2;layer++){let x=-w*.15-p*w*(layer?.12:.045),base=h*(layer?.77:.66);for(let i=0;i<buildings.length&&x<w+100;i++){const b=buildings[i],bw=Math.max(22,b.w*w*(layer?1.3:1)),bh=h*b.h*(layer?1.15:1);c.fillStyle=layer?'#101b25':'#1b2b38';c.fillRect(x,base-bh,bw-3,bh);if(layer&&b.light>.34){for(let yy=base-bh+12;yy<base-9;yy+=19)for(let xx=x+8;xx<x+bw-8;xx+=13){if(Math.sin(xx*.17+yy*.31+i)>-.15){c.fillStyle=(i%3===0)?'#9a774341':'#7998a939';c.fillRect(xx,yy,3,7);}}}x+=bw;}}
}
function lamp(c,x,y,h,p){
 const top=y-h;glow(c,x+18,top+9,h*.75,'#dfad6748');line(c,[x,y],[x,top],4,'#17202a');line(c,[x,top],[x+23,top],4,'#17202a');ellipse(c,x+23,top+3,7,3,'#f1c88a');
 const beam=c.createLinearGradient(0,top,0,y);beam.addColorStop(0,'#e4b66a24');beam.addColorStop(1,'#e4b66a03');poly(c,[[x+19,top+4],[x-h*.38,y],[x+h*.56,y]],beam);
 const reflection=c.createLinearGradient(0,y,0,y+h*.38);reflection.addColorStop(0,'#dca95e40');reflection.addColorStop(1,'#dca95e00');poly(c,[[x-9,y],[x+26,y],[x+56,y+h*.38],[x-30,y+h*.38]],reflection);
}
function walker(c,x,y,scale,p){
 const phase=p*38*Math.PI,step=Math.sin(phase),other=-step,bob=Math.abs(step)*2.1,tilt=9;
 c.save();c.translate(x,y);c.scale(scale,scale);
 ellipse(c,0,2,35,7,'#020407a0');c.translate(0,-bob);
 // Bent knees and short, heavy steps; back leg first.
 function leg(s,back){const hip=[-3,-54],knee=[-2+s*13,-29],foot=[s*23,-2-Math.max(0,s)*9];const color=back?'#0c1219':'#19232c';line(c,hip,knee,12,color);line(c,knee,foot,9,color);line(c,foot,[foot[0]+10,foot[1]+1],8,'#080e15');}
 leg(other,true);
 // Far arm, backpack and a hunched raincoat.
 line(c,[7,-91],[-3-step*9,-71],9,'#0b1118');line(c,[-3-step*9,-71],[4-step*15,-53],7,'#0b1118');
 poly(c,[[-16,-93],[-24,-82],[-24,-62],[-9,-57],[-3,-82]],'#101923');
 poly(c,[[-13,-88],[7,-103],[20,-85],[13,-60],[4,-50],[-17,-54],[-17,-76]],'#202b35');
 poly(c,[[-12,-87],[6,-100],[12,-83],[2,-56],[-17,-54]],'#141e27');
 line(c,[-11,-88],[7,-99],1.7,'#7c8b925c');
 // Hood lowered, face in profile, rainlit edge.
 ellipse(c,12+tilt*.3,-107,13,16,'#19242e');poly(c,[[17,-115],[27,-105],[23,-99],[16,-98],[11,-108]],'#647077');ellipse(c,8,-112,11,11,'#17212b');line(c,[3,-123],[16,-121],1.7,'#a0b4bf68');
 leg(step,false);
 const elbow=[6+other*9,-71],hand=[13+other*15,-55];line(c,[10,-89],elbow,11,'#27353e');line(c,elbow,hand,8,'#202b34');ellipse(c,hand[0],hand[1],3.7,4.2,'#777c7d');
 // Small wet footprints/splashes, tied to the gait.
 if(Math.abs(step)<.28){for(let i=0;i<5;i++){const dx=(i-2)*5;line(c,[dx,0],[dx*1.6,-4-Math.abs(dx)*.24],1,'#9cc0d754');}}
 c.restore();
}
export function drawNight(c,w,h,p){
 const sky=c.createLinearGradient(0,0,0,h);sky.addColorStop(0,'#070d17');sky.addColorStop(.6,'#21313e');sky.addColorStop(1,'#0b1118');c.fillStyle=sky;c.fillRect(0,0,w,h);
 glow(c,w*(.77-p*.055),h*.2,h*.45,'#a2b8d022');ellipse(c,w*(.77-p*.055),h*.19,h*.035,h*.035,'#b3c4d029');skyline(c,w,h,p);
 const road=h*.81;const asphalt=c.createLinearGradient(0,road,0,h);asphalt.addColorStop(0,'#17212a');asphalt.addColorStop(1,'#080e15');c.fillStyle=asphalt;c.fillRect(0,road,w,h-road);line(c,[0,road],[w,road],1.5,'#64798570');
 for(const puddle of puddles){const yy=road+12+puddle.y*(h-road)*.85;ellipse(c,wrap(puddle.x*w-p*w*.25,w),yy,puddle.w*w,1.5+puddle.y*3,'#70889718');}
 for(let i=0;i<4;i++){const x=wrap(w*(i*.38+.15)-p*w*.22,w*1.52)-w*.10;lamp(c,x,road,h*.34,p);}
 // Distant rain behind character, near rain in front.
 function rain(near){c.beginPath();for(const d of drops){if((d.depth>.55)!==near)continue;const x=wrap(d.x*w-p*w*d.speed*.35,w+32),y=wrap(d.y*h+p*h*d.speed*12,h+32)-16;c.moveTo(x,y);c.lineTo(x-3-d.depth*5,y+d.length*(near?1.25:.65));}c.strokeStyle=near?'#c5dfef38':'#a9c5df24';c.lineWidth=near?1.15:.65;c.stroke();}
 rain(false);walker(c,walkerPosition(p,w),road+Math.max(8,h*.045),Math.max(.7,Math.min(1.7,h/570)),p);rain(true);
 const vignette=c.createRadialGradient(w*.5,h*.5,h*.19,w*.5,h*.5,Math.max(w,h)*.69);vignette.addColorStop(0,'transparent');vignette.addColorStop(1,'#020509b3');c.fillStyle=vignette;c.fillRect(0,0,w,h);
}
if(typeof window!=='undefined'){
 const canvas=document.querySelector('#hero-story'),stage=document.querySelector('#hero-stage'),pin=stage?.querySelector('.hero-pin'),meter=document.querySelector('#story-percent'),root=document.documentElement;
 const c=canvas?.getContext('2d',{alpha:false});
 if(c&&stage&&pin){
  const reduced=matchMedia('(prefers-reduced-motion: reduce)'),short=matchMedia('(max-height:500px)');let frame=0,w=0,h=0;
  function schedule(){if(!frame)frame=requestAnimationFrame(render);}
  function render(){frame=0;const still=reduced.matches||short.matches||root.classList.contains('still');const r=pin.getBoundingClientRect();const nw=Math.max(1,Math.round(r.width)),nh=Math.max(1,Math.round(r.height)),dpr=Math.min(devicePixelRatio||1,1.5);
   if(w!==nw||h!==nh||canvas.width!==Math.round(nw*dpr)){w=nw;h=nh;canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);c.setTransform(dpr,0,0,dpr,0,0);}
   const bounds=stage.getBoundingClientRect(),p=still ? .62 : storyProgress(bounds.top,bounds.height,r.height);
   stage.style.setProperty('--story-progress',p.toFixed(4));stage.dataset.storyProgress=p.toFixed(4);meter.textContent=String(Math.round(p*100)).padStart(2,'0')+'%';
   if(bounds.bottom>0&&bounds.top<innerHeight&&!document.hidden)drawNight(c,w,h,p);
  }
  root.classList.add('story-ready');addEventListener('scroll',schedule,{passive:true});addEventListener('resize',schedule,{passive:true});document.addEventListener('visibilitychange',schedule);document.querySelector('#motion')?.addEventListener('click',schedule);reduced.addEventListener('change',schedule);short.addEventListener('change',schedule);if('ResizeObserver' in window)new ResizeObserver(schedule).observe(pin);schedule();
 }
}
