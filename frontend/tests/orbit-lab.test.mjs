import {test} from "node:test";
import assert from "node:assert/strict";
import {readFileSync,existsSync} from "node:fs";
import {fileURLToPath} from "node:url";
import {execFileSync} from "node:child_process";

const root=new URL("../public/lab/",import.meta.url);
const html=readFileSync(new URL("index.html",root),"utf8");

test("Orbit Lab has distinct local assets, unique anchor targets and noindex",()=>{
  assert.match(html,/<meta name="robots" content="noindex, nofollow">/);
  const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);
  assert.equal(new Set(ids).size,ids.length);
  for(const [,id] of html.matchAll(/href="#([^"]+)"/g))assert.ok(ids.includes(id),id);
  for(const [,path] of html.matchAll(/(?:href|src)="(\.\/[^"]+)"/g))assert.ok(existsSync(new URL(path,root)),path);
  assert.match(html,/class="quiet return-main" href="\/" target="_top"/);
  assert.doesNotMatch(html,/<script[^>]+src="https?:/);
});
test("Orbit Lab browser modules pass JavaScript syntax validation",()=>{
  for(const path of ["src/main.js","src/orbit.js","src/cinematic.js","src/language.js"])
    execFileSync(process.execPath,["--check",fileURLToPath(new URL(path,root))],{stdio:"pipe"});
});

test("cinematic storyboard reverses deterministically and has bounded transforms",async()=>{
  const {poseAt}=await import("../public/lab/src/cinematic.js");
  assert.deepEqual(poseAt(-1),poseAt(0));
  assert.deepEqual(poseAt(2),poseAt(1));
  assert.equal(poseAt(0).chapter,"01 / IGNITION");
  assert.equal(poseAt(.28).chapter,"02 / SEPARATE");
  assert.equal(poseAt(.58).chapter,"03 / ORCHESTRATE");
  assert.equal(poseAt(1).chapter,"04 / YOUR WORLD");
  assert.ok(poseAt(.58).spread>poseAt(0).spread);
  assert.ok(poseAt(1).spread<poseAt(.58).spread);
  const forward=Array.from({length:101},(_,i)=>poseAt(i/100));
  const reverse=Array.from({length:101},(_,i)=>poseAt((100-i)/100)).reverse();
  assert.deepEqual(forward,reverse);
  for(const p of forward){
    assert.ok(p.spread>=1&&p.spread<=1.91);
    assert.ok(p.scale>=1&&p.scale<=1.15);
  }
  assert.notEqual(poseAt(0,1).turn,poseAt(0,0).turn);
  assert.notEqual(poseAt(.5,0,1).turn,poseAt(.5,0,-1).turn);
});

test("Persian-first source and complete local translation coverage",async()=>{
  const {copy,labels}=await import("../public/lab/src/language.js");
  assert.match(html,/<html lang="fa" dir="rtl">/);
  assert.match(html,/<title>شاپونو/);
  assert.match(html,/<h1[^>]*><span[^>]*>فروشگاه تو،/);
  for(const [,key] of html.matchAll(/data-i="([^"]+)"/g)){
    assert.equal(typeof copy.fa[key],"string",key);
    assert.equal(typeof copy.en[key],"string",key);
  }
  for(const [,key] of html.matchAll(/data-label="([^"]+)"/g)){
    assert.ok(labels[key].fa,key);assert.ok(labels[key].en,key);
  }
  assert.match(html,/id="preview"[^>]+dir="rtl"/);
  assert.match(html,/href="\.\/fonts\/index\.css"/);
  const css=readFileSync(new URL("fonts/index.css",root),"utf8");
  assert.match(css,/Vazirmatn Variable/);
  const refs=[...css.matchAll(/url\(\s*['"]?(\.\/files\/[^)'"]+\.woff2)/g)];
  assert.ok(refs.length>0);
  for(const [,file] of refs)assert.ok(existsSync(new URL("fonts/"+file.slice(2),root)),file);
  assert.ok(existsSync(new URL("fonts/LICENSE.txt",root)));
});

test("six scroll chapters are distinct and normalized progress is reversible",async()=>{
  const {sceneProgress,entranceProgress}=await import("../public/lab/src/cinematic.js");
  const kinds=[...html.matchAll(/data-scroll-scene="([^"]+)"/g)].map(m=>m[1]);
  assert.deepEqual(kinds,["manifesto","assembly","studio","gallery","network","closing"]);
  assert.equal(sceneProgress(74,1800,720,74,646),0);
  assert.equal(sceneProgress(74-1154,1800,720,74,646),1);
  assert.equal(sceneProgress(74-577,1800,720,74,646),.5);
  assert.equal(sceneProgress(5000,1800,720,74,646),0);
  assert.equal(sceneProgress(-5000,1800,720,74,646),1);
  assert.equal(entranceProgress(1000,720),0);
  assert.equal(entranceProgress(0,720),1);
  const samples=Array.from({length:101},(_,i)=>sceneProgress(74-1154*i/100,1800,720,74,646));
  assert.ok(samples.every((p,i)=>i===0||p>=samples[i-1]));
});

test("entry progress is zero before the actual target arrives, then reversible inside the usable viewport",async()=>{
  const {entranceProgress,staggerProgress}=await import("../public/lab/src/cinematic.js");
  const vh=800,nav=80,h=200;
  assert.equal(entranceProgress(1000,vh,nav,h),0);
  assert.equal(entranceProgress(790,vh,nav,h),0);
  assert.equal(entranceProgress(80+720*.76,vh,nav,h),0);
  const mid=entranceProgress(80+720*.505,vh,nav,h);
  assert.ok(Math.abs(mid-.5)<1e-8);
  assert.equal(entranceProgress(80+720*.25,vh,nav,h),1);
  assert.equal(entranceProgress(-220,vh,nav,h),1);
  // A deep child stays untouched even when its parent is already past its entrance.
  assert.equal(entranceProgress(130,vh,nav,h),1);
  assert.equal(entranceProgress(1150,vh,nav,h),0);
  const forward=Array.from({length:101},(_,i)=>entranceProgress(900-i*9,vh,nav,h));
  const reverse=Array.from({length:101},(_,i)=>entranceProgress(900-(100-i)*9,vh,nav,h)).reverse();
  assert.deepEqual(forward,reverse);
  assert.ok(staggerProgress(.4,0)>staggerProgress(.4,1));
  assert.ok(staggerProgress(.4,1)>staggerProgress(.4,2));
  assert.equal(staggerProgress(1,2),1);
  assert.equal(entranceProgress(400,vh,nav,h,0),1);
});

test("each centered gallery world gets its own visible animation window",async()=>{
  const {galleryPose}=await import("../public/lab/src/cinematic.js");
  for(const [a,b,index] of [[0,.24,0],[.38,.62,1],[.76,1,2]]){
    const first=galleryPose(a),mid=galleryPose((a+b)/2),last=galleryPose(b);
    assert.equal(first.slide,index);assert.equal(mid.slide,index);assert.equal(last.slide,index);
    assert.ok(Math.abs(first.worlds[index])<1e-8);
    assert.ok(Math.abs(mid.worlds[index]-.5)<1e-8);
    assert.ok(Math.abs(last.worlds[index]-1)<1e-8);
    for(let i=index+1;i<3;i++)assert.equal(mid.worlds[i],0);
  }
  assert.ok(galleryPose(.31).slide>0&&galleryPose(.31).slide<1);
  assert.ok(galleryPose(.69).slide>1&&galleryPose(.69).slide<2);
  assert.deepEqual(galleryPose(-1),galleryPose(0));
  assert.deepEqual(galleryPose(2),galleryPose(1));
});

test("gallery ships three original compressed images and seven local SVG icons",()=>{
  let total=0;
  for(const name of ["form","noir","terra"]){
    const data=readFileSync(new URL("assets/"+name+".webp",root));
    assert.equal(data.subarray(0,4).toString(),"RIFF");
    assert.equal(data.subarray(8,12).toString(),"WEBP");
    assert.ok(data.length>10000&&data.length<150000,name);
    total+=data.length;
    assert.ok(html.includes('src="./assets/'+name+'.webp"'),name);
  }
  assert.ok(total<300000);
  for(const name of ["layout","palette","device","orbit","database","store","scroll"]){
    const path="assets/icon-"+name+".svg";
    const source=readFileSync(new URL(path,root),"utf8");
    assert.match(source,/<svg[^>]*viewBox="0 0 64 64"/);
    assert.doesNotMatch(source,/<script|<foreignObject|\bhref=|\bonload=/i);
    assert.ok(html.includes('src="./'+path+'"'),name);
  }
  assert.equal((html.match(/data-gallery-world="/g)||[]).length,3);
  assert.match(html,/id="store-photo"/);
});
