import test from "node:test";
import assert from "node:assert/strict";
import {stores,services,filterStores,recommend,createBrief} from "../lib/catalog.mjs";
test("catalog slugs are unique and links have service IDs",()=>{assert.equal(new Set(stores.map(s=>s.slug)).size,4);assert.equal(new Set(services.map(s=>s.id)).size,3);for(const s of stores)assert.match(s.slug,/^[a-z-]+$/)});
test("category and query work together",()=>{assert.equal(filterStores("fashion").length,1);assert.equal(filterStores("all","دیجیتال")[0].slug,"pulse");assert.equal(filterStores("fashion","دیجیتال").length,0)});
test("finder prioritizes bespoke scope over budget",()=>{assert.equal(recommend({customization:"high",budget:"low",assistance:"no"}),"custom");assert.equal(recommend({customization:"medium",budget:"low",assistance:"no"}),"studio");assert.equal(recommend({customization:"low",budget:"low",assistance:"no"}),"ready")});
test("brief rejects arbitrary inputs and never claims submission",()=>{const v={business:"fashion",customization:"low",budget:"low",assistance:"no"};assert.equal(createBrief(v).choice,"ready");assert.match(createBrief(v).text,/ارسال نشده/);assert.throws(()=>createBrief({...v,business:"bad"}))});
