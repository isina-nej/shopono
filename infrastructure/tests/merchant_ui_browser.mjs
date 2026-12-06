// Browser acceptance of the actual rendered template, with synthetic records only.
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { createRequire } from "node:module";
import { resolve } from "node:path";
const require = createRequire(resolve("frontend/package.json"));
const { chromium } = require("@playwright/test");
const fixtures = process.argv[2];
assert.ok(fixtures);
const browser = await chromium.launch({headless:true});
const load = name => readFile(resolve(fixtures, name + ".html"), "utf8");
try {
  for (const width of [1440, 1024, 768, 390, 320]) {
    const page = await browser.newPage({viewport:{width,height:900}});
    const errors = [];
    page.on("pageerror", e => errors.push(e.message));
    await page.setContent(await load("full"));
    assert.equal(await page.locator("[data-merchant-console]").getAttribute("dir"),"rtl");
    assert.equal(await page.locator(".sm-metric").count(),4);
    assert.deepEqual(await page.locator(".sm-metric-number").allTextContents(),["3","1","1","0"]);
    assert.equal(await page.locator(".sm-card-foot a").count(),4);
    assert.deepEqual(await page.locator(".sm-card-foot a").evaluateAll(els=>els.map(e=>e.getAttribute("href"))),["/app/item","/app/sales-order","/app/customer","/app/warehouse"]);
    assert.equal(await page.locator("[data-sm-record] img").count(),0);
    assert.ok((await page.locator("[data-sm-name]").allTextContents()).includes("<img src=x onerror=alert(1)>"));
    assert.equal(await page.getByText("هنوز رکوردی برای نمایش نیست").count(),1);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),"overflow at "+width);
    await page.locator("#sm-search").fill("SKU-1");
    assert.equal(await page.locator("[data-sm-record]:visible").count(),1);
    assert.equal(await page.locator("[data-sm-no-match]:visible").count(),2);
    await page.locator("#sm-search").fill("كالا");
    assert.equal(await page.locator("[data-sm-record]:visible").count(),0);
    await page.locator("#sm-search").fill("");
    assert.equal(await page.locator("[data-sm-record]:visible").count(),5);
    assert.deepEqual(errors,[]);
    await page.close();
    console.log("PASS merchant RTL dashboard, search, escaping and overflow:",width);
  }
  const page = await browser.newPage();
  await page.setContent(await load("restricted"));
  assert.equal(await page.locator(".sm-card-foot a").count(),1);
  assert.equal(await page.locator('a[href="/app/sales-order"]').count(),0);
  assert.equal(await page.locator('a[href="/app/customer"]').count(),0);
  assert.equal(await page.locator('a[href="/app/warehouse"]').count(),0);
  await page.setContent(await load("empty"));
  assert.equal(await page.locator(".sm-no-access").count(),1);
  assert.equal(await page.locator(".sm-metric").count(),0);
  assert.equal(await page.locator("[data-sm-search-box]").isVisible(),false);
  assert.ok(await page.locator('a[href="/app"]').count()>0);
  console.log("PASS restricted and empty merchant views");
  await page.close();
  const nojs = await browser.newPage({javaScriptEnabled:false,viewport:{width:390,height:844}});
  await nojs.setContent(await load("full"));
  assert.equal(await nojs.locator(".sm-card-foot a").count(),4);
  assert.equal(await nojs.locator("[data-sm-record]:visible").count(),5);
  assert.equal(await nojs.locator("[data-sm-search-box]").isVisible(),false);
  await nojs.close();
  console.log("PASS no-JS native navigation");
} finally {
  await browser.close();
}
