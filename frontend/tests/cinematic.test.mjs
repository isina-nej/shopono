import {test} from "node:test";
import assert from "node:assert/strict";
import {channels,marks,chapterIndex,sample,clamp} from "../lib/cinematic.mjs";
test("scroll pose is deterministic, bounded and reversible",()=>{
  for(const name of Object.keys(channels)){
    for(let i=0;i<marks.length;i++)assert.equal(sample(name,marks[i]),channels[name][i]);
    const forward=Array.from({length:101},(_,i)=>sample(name,i/100));
    const backward=Array.from({length:101},(_,i)=>sample(name,(100-i)/100)).reverse();
    assert.deepEqual(forward,backward);
    assert.ok(forward.every(Number.isFinite));
    assert.equal(sample(name,-1),sample(name,0));
    assert.equal(sample(name,2),sample(name,1));
  }
});
test("four story chapters and final color transition",()=>{
  assert.deepEqual([0,.30,.60,.90,1].map(chapterIndex),[0,1,2,3,3]);
  assert.ok(sample("left",.5)<sample("left",0));
  assert.ok(sample("right",.5)>sample("right",0));
  assert.ok(sample("scale",.92)>3);
  assert.equal(sample("wash",1),1);
  assert.equal(clamp(NaN),0);
  assert.throws(()=>sample("unknown",.5));
});
