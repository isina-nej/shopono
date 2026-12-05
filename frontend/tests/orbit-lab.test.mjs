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
