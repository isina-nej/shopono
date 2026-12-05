import test from "node:test";
import assert from "node:assert/strict";
import {existsSync,readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {execFileSync} from "node:child_process";
import {landings,alternativeLandings} from "../lib/landings.mjs";
const expected={cinematic:"/",launch:"/landings/launch/",atelier:"/landings/atelier/",command:"/landings/command/",orbit:"/landings/orbit/",classic:"/landings/classic/",creative:"/landings/creative/",green:"/landing-green/index.html",resonance:"/landing/index.html","orbit-lab":"/lab/index.html","resonance-original":"/landing-resonance-original/index.html","resonance-sensory":"/landing-sensory/index.html"};
test("all twelve historical and current homepage concepts retain unique routes",()=>{
 assert.deepEqual(Object.fromEntries(landings.map(l=>[l.slug,l.href])),expected);
 assert.equal(landings.length,12);assert.equal(new Set(landings.map(l=>l.href)).size,12);
 assert.equal(landings.filter(l=>l.href==="/").length,1);assert.equal(alternativeLandings.length,6);
 for(const l of alternativeLandings)assert.equal(l.href,"/landings/"+l.slug+"/");
});
test("standalone archives remain distinct documents with local assets",()=>{
 for(const l of landings.filter(l=>l.kind==="static")){
  const url=new URL("../public"+l.href,import.meta.url);const html=readFileSync(url,"utf8");
  assert.match(html,/href="\/landings\//);
  for(const [,asset] of html.matchAll(/(?:src|href)="(\.\/[^"]+)"/g))assert.ok(existsSync(new URL(asset,url)),asset);
 }
 assert.notEqual(readFileSync(new URL("../public/landing-green/index.html",import.meta.url),"utf8"),readFileSync(new URL("../public/landing/index.html",import.meta.url),"utf8"));
});
test("restored Next designs preserve their historical hero identities",()=>{
 const classic=readFileSync(new URL("../components/classic-home.jsx",import.meta.url),"utf8");
 const creative=readFileSync(new URL("../components/creative-home.jsx",import.meta.url),"utf8");
 assert.match(classic,/className="shell hero"/);assert.match(creative,/className="v2-hero"/);
 assert.match(creative,/import\("\.\/v2-scene"\)/);assert.doesNotMatch(creative,/CinematicHero/);
});
test("historical V2 source and green CSS/JS are exact Git blobs",()=>{
 const files={"../components/creative-home.jsx":"28ad958345410eb6aae9af62d185d0c70eac679a","../public/landing-green/landing.css":"7ccd18a495debd8c21259ed142fc393e0db1b2d1","../public/landing-green/landing.js":"751d4fd85e29f7aa0e0bdd65dc70e292d545f842"};
 for(const [path,sha] of Object.entries(files)){const bytes=readFileSync(new URL(path,import.meta.url));assert.equal(createHash("sha1").update("blob "+bytes.length+"\0").update(bytes).digest("hex"),sha)}
 execFileSync(process.execPath,["--check",new URL("../public/landing-green/landing.js",import.meta.url).pathname]);
});
