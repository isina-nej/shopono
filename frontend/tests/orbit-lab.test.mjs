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
  for(const path of ["src/main.js","src/orbit.js"])
    execFileSync(process.execPath,["--check",fileURLToPath(new URL(path,root))],{stdio:"pipe"});
});
