import {mountExperience} from "./cinematic.js";
import {copy,labels,themeCopy} from "./language.js";
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const root=document.documentElement, motion=matchMedia("(prefers-reduced-motion: reduce)");
let lang="fa",paused=motion.matches,theme="form",device="desktop",color="#d9ff43";
const pause=$("#pause"),menu=$("#menu"),nav=$("#navigation"),preview=$("#preview");
const setText=(el,text)=>el.replaceChildren(...text.split("\n").flatMap((t,i)=>i?[document.createElement("br"),document.createTextNode(t)]:[document.createTextNode(t)]));
function syncPause(){root.classList.toggle("paused",paused);pause.setAttribute("aria-pressed",String(paused));pause.textContent=paused?"▶":"Ⅱ";pause.setAttribute("aria-label",lang==="fa"?(paused?"ادامه حرکت":"توقف حرکت"):(paused?"Resume motion":"Pause motion"));experience.wake()}
function setMenu(open){nav.classList.toggle("open",open);menu.setAttribute("aria-expanded",String(open));menu.setAttribute("aria-label",lang==="fa"?(open?"بستن منو":"باز کردن منو"):(open?"Close menu":"Open menu"))}
function select(group,value){for(const b of $$("button[data-"+group+"]")){const active=b.dataset[group]===value;b.setAttribute("aria-pressed",String(active));if(group==="theme")b.classList.toggle("selected",active)}}
function refresh(){preview.dataset.theme=theme;preview.dataset.device=device;preview.dir=root.dir;preview.style.setProperty("--store-accent",color);const photo=$("#store-photo");const src="./assets/"+theme+".webp";if(photo.getAttribute("src")!==src)photo.setAttribute("src",src);const [name,title,tag,short]=themeCopy[lang][theme];$("#store-name").textContent=name;setText($("#store-title"),title);$("#store-tag").textContent=tag;$("#preview-status").textContent=short+" · "+copy[lang][device];select("theme",theme);select("device",device);select("color",color)}
function localize(){root.lang=lang;root.dir=lang==="fa"?"rtl":"ltr";$("#language").textContent=lang==="fa"?"EN":"FA";$("#language").setAttribute("aria-label",lang==="fa"?"Switch to English":"تغییر زبان به فارسی");document.title=lang==="fa"?"شاپونو — فروشگاه تو، جهان تو":"Shopono — Commerce, on your terms.";for(const el of $$("[data-i]"))setText(el,copy[lang][el.dataset.i]);for(const el of $$("[data-label]"))el.setAttribute("aria-label",labels[el.dataset.label][lang]);setMenu(false);refresh();syncPause()}
pause.addEventListener("click",()=>{paused=!paused;syncPause()});motion.addEventListener("change",e=>{paused=e.matches;syncPause()});
menu.addEventListener("click",()=>setMenu(!nav.classList.contains("open")));nav.addEventListener("click",e=>{if(e.target.closest("a"))setMenu(false)});document.addEventListener("keydown",e=>{if(e.key==="Escape"&&nav.classList.contains("open")){setMenu(false);menu.focus()}});
for(const b of $$("button[data-theme]"))b.addEventListener("click",()=>{theme=b.dataset.theme;refresh()});
for(const b of $$("button[data-device]"))b.addEventListener("click",()=>{device=b.dataset.device;refresh()});
for(const b of $$("button[data-color]"))b.addEventListener("click",()=>{color=b.dataset.color;refresh()});
$("#language").addEventListener("click",()=>{lang=lang==="fa"?"en":"fa";localize()});
const experience=mountExperience({isPaused:()=>paused});
localize();
