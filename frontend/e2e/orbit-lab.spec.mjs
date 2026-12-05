import {test,expect} from "@playwright/test";

test("Orbit Lab is separate, bilingual and interactive",async({page},testInfo)=>{
  const errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  await page.emulateMedia({reducedMotion:"reduce"});
  await page.goto("/landings/");
  await expect(page.locator('.lc-card[href="/lab/index.html"]')).toHaveAttribute("href","/lab/index.html");
  await page.locator('.lc-card[href="/lab/index.html"]').click();
  await expect(page.locator("html")).toHaveAttribute("lang","fa");
  await expect(page.locator("html")).toHaveAttribute("dir","rtl");
  await expect(page.locator("h1")).toHaveText(/فروشگاه تو،\s*جهان تو\./);
  await expect(page.locator("#preview")).toHaveAttribute("dir","rtl");
  expect(await page.evaluate(async()=>{const fonts=await document.fonts.load('700 28px "Vazirmatn Variable"',"فروشگاه");return fonts.length>0&&fonts.every(f=>f.status==="loaded")})).toBeTruthy();
  await expect(page.locator("#pause")).toHaveAttribute("aria-pressed","true");
  const webgl=await page.evaluate(()=>Boolean(document.createElement("canvas").getContext("webgl")));
  if(webgl)await expect(page.locator(".visual")).toHaveClass(/ready/);
  else await expect(page.locator(".orbit-fallback")).toBeVisible();
  if(await page.locator("#menu").isVisible()){
    await page.locator("#menu").click();
    await expect(page.locator("#menu")).toHaveAttribute("aria-expanded","true");
    await page.keyboard.press("Escape");
    await expect(page.locator("#menu")).toHaveAttribute("aria-expanded","false");
  }
  await page.locator('button[data-theme="noir"]').click();
  await expect(page.locator("#store-name")).toHaveText("NOIR.");
  await page.locator('button[data-device="mobile"]').click();
  await expect(page.locator("#preview")).toHaveAttribute("data-device","mobile");
  await page.locator('button[data-color="#ff8368"]').click();
  await expect(page.locator('button[data-color="#ff8368"]')).toHaveAttribute("aria-pressed","true");
  await page.locator("#language").click();
  await expect(page.locator("html")).toHaveAttribute("dir","ltr");
  await expect(page.locator("h1")).toHaveText(/Commerce,\s*unbound\./);
  await expect(page.locator("#preview")).toHaveAttribute("dir","ltr");
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
  await page.locator("#language").click();
  await expect(page.locator("html")).toHaveAttribute("dir","rtl");
  await expect(page.locator("h1")).toContainText("فروشگاه تو");
  await expect(page.locator("#preview")).toHaveAttribute("dir","rtl");
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
  await page.locator("#pause").click();
  await expect(page.locator("#pause")).toHaveAttribute("aria-pressed","false");
  await page.locator("#pause").click();
  await expect(page.locator("#pause")).toHaveAttribute("aria-pressed","true");
  await page.screenshot({path:testInfo.outputPath("orbit-lab.png"),fullPage:true,animations:"disabled"});
  expect(errors).toEqual([]);
  await page.locator(".return-main").click();
  await expect.poll(()=>new URL(page.url()).pathname).toBe("/");
  await expect(page.locator("html")).toHaveAttribute("lang","fa");
});

test("Orbit Lab directory route and forced no-WebGL fallback",async({page,request})=>{
  expect((await request.get("/lab/")).status()).toBe(200);
  expect((await request.get("/lab/index.html")).status()).toBe(200);
  await page.addInitScript(()=>{
    const getContext=HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext=function(type,...args){
      return type==="webgl"||type==="experimental-webgl"?null:getContext.call(this,type,...args);
    };
  });
  await page.goto("/lab/");
  await expect(page.locator("h1")).toBeVisible();
  await expect(page.locator(".orbit-fallback")).toBeVisible();
  await expect(page.locator(".visual")).not.toHaveClass(/ready/);
  await page.locator('button[data-theme="terra"]').click();
  await expect(page.locator("#store-name")).toHaveText("TERRA.");
});

test("CSS 3D fallback visibly animates, follows scroll and respects pause",async({page},testInfo)=>{
  await page.emulateMedia({reducedMotion:"no-preference"});
  await page.addInitScript(()=>{
    const getContext=HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext=function(type,...args){
      return type==="webgl"||type==="experimental-webgl"?null:getContext.call(this,type,...args);
    };
  });
  const errors=[];page.on("pageerror",e=>errors.push(e.message));
  await page.goto("/lab/index.html");
  await expect(page.locator(".visual")).toHaveAttribute("data-engine","css3d");
  await expect(page.locator(".lab-engine")).toBeVisible();
  await expect(page.locator(".lab-engine .lab-ring")).toHaveCount(5);
  await expect(page.locator(".lab-cube i")).toHaveCount(6);
  if(testInfo.project.name==="mobile")await page.locator(".visual").scrollIntoViewIfNeeded();
  const transform=()=>page.locator(".lab-engine").evaluate(el=>getComputedStyle(el).transform);
  const initial=await transform();
  await expect.poll(transform).not.toBe(initial);
  if(testInfo.project.name==="desktop"){
    await page.evaluate(()=>{
      const hero=document.querySelector(".hero");
      const y=hero.offsetTop+(hero.offsetHeight-hero.firstElementChild.offsetHeight)*.66;
      window.scrollTo({top:y,behavior:"instant"});
    });
    await expect(page.locator(".hero")).toHaveAttribute("data-chapter","03");
    await page.evaluate(()=>window.scrollTo({top:0,behavior:"instant"}));
    await expect(page.locator(".hero")).toHaveAttribute("data-chapter","01");
  }
  await page.locator("#pause").click();
  await expect(page.locator("#pause")).toHaveAttribute("aria-pressed","true");
  await expect.poll(()=>page.locator(".visual").evaluate(el=>el.style.getPropertyValue("--ry"))).toBe("25.000deg");
  const frozen=await transform();
  await page.waitForTimeout(240);
  expect(await transform()).toBe(frozen);
  await page.locator("#pause").click();
  await expect.poll(transform).not.toBe(frozen);
  await expect.poll(()=>page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(1);
  expect(errors).toEqual([]);
});

test("Persian document and local fonts work before JavaScript",async({browser,request})=>{
  const response=await request.get("/lab/fonts/index.css");
  expect(response.status()).toBe(200);
  expect(await response.text()).toContain("Vazirmatn Variable");
  const context=await browser.newContext({javaScriptEnabled:false,viewport:{width:393,height:852}});
  const page=await context.newPage();
  await page.goto("/lab/index.html");
  await expect(page.locator("html")).toHaveAttribute("lang","fa");
  await expect(page.locator("html")).toHaveAttribute("dir","rtl");
  await expect(page.locator("h1")).toContainText("فروشگاه تو");
  await expect(page.locator(".journey-card")).toHaveCount(3);
  await expect(page.locator(".world")).toHaveCount(3);
  await context.close();
});

test("distinct scroll chapters and RTL horizontal gallery follow scroll and pause",async({page},testInfo)=>{
  await page.emulateMedia({reducedMotion:"no-preference"});
  const errors=[];page.on("pageerror",e=>errors.push(e.message));
  await page.goto("/lab/index.html");
  await expect(page.locator("html")).toHaveClass(/motion-ready/);
  await expect(page.locator("[data-scroll-scene]")).toHaveCount(6);
  await expect(page.locator(".journey-card")).toHaveCount(3);
  const gallery=page.locator(".lab-gallery");
  const value=()=>gallery.evaluate(el=>Number(el.dataset.sceneProgress));
  const move=async p=>page.evaluate(p=>{
    const g=document.querySelector(".lab-gallery"),sticky=g.querySelector(".gallery-sticky");
    const start=g.getBoundingClientRect().top+scrollY-document.querySelector(".nav").offsetHeight;
    window.scrollTo({top:start+(g.offsetHeight-sticky.offsetHeight)*p,behavior:"instant"});
  },p);
  if(testInfo.project.name==="desktop"){
    await expect(page.locator(".gallery-sticky")).toHaveCSS("position","sticky");
    await move(.08);
    await expect.poll(value).toBeLessThan(.15);
    const first=await page.locator(".gallery-strip").evaluate(el=>getComputedStyle(el).transform);
    await move(.56);
    await expect.poll(value).toBeGreaterThan(.45);
    await expect(gallery).toHaveAttribute("data-active-world","1");
    await expect.poll(()=>page.locator(".gallery-strip").evaluate(el=>getComputedStyle(el).transform)).not.toBe(first);
    await move(.91);
    await expect(gallery).toHaveAttribute("data-active-world","2");
    await move(.08);
    await expect(gallery).toHaveAttribute("data-active-world","0");
  }else{
    await expect(page.locator(".gallery-sticky")).not.toHaveCSS("position","sticky");
    await page.locator(".world-terra").scrollIntoViewIfNeeded();
    await expect(page.locator(".world-terra")).toBeVisible();
  }
  await page.locator("#pause").click();
  await expect(page.locator("html")).toHaveClass(/paused/);
  await expect(page.locator(".gallery-strip")).toHaveCSS("transform","none");
  await expect(page.locator(".gallery-sticky")).not.toHaveCSS("position","sticky");
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
  expect(errors).toEqual([]);
});

test("offscreen content waits and visible transforms track slow scroll in both directions",async({page},testInfo)=>{
  await page.emulateMedia({reducedMotion:"no-preference"});
  await page.goto("/lab/index.html");
  await expect(page.locator("html")).toHaveClass(/motion-ready/);
  const target=page.locator(".architecture .core");
  const progress=()=>target.evaluate(el=>Number(el.dataset.motionProgress));
  const matrix=()=>target.evaluate(el=>getComputedStyle(el).transform);
  const signals=page.locator(".connectors i").first();
  const loopState=()=>signals.evaluate(el=>getComputedStyle(el,"::after").animationPlayState);
  const scrollTarget=async(selector,fraction)=>page.evaluate(({selector,fraction})=>{
    const el=document.querySelector(selector);let y=0;
    for(let n=el;n;n=n.offsetParent)y+=n.offsetTop;
    const nav=document.querySelector(".nav").offsetHeight;
    window.scrollTo({top:Math.max(0,y-nav-(innerHeight-nav)*fraction),behavior:"instant"});
  },{selector,fraction});
  await expect.poll(progress).toBe(0);
  await expect.poll(loopState).toBe("paused");
  // Wait longer than the old .9 second entrance. Nothing below the fold may advance.
  const before=await matrix();
  await page.waitForTimeout(1200);
  expect(await progress()).toBe(0);
  expect(await matrix()).toBe(before);
  await scrollTarget(".architecture .core",.83);
  await expect.poll(progress).toBe(0);
  await scrollTarget(".architecture .core",.55);
  await expect.poll(progress).toBeGreaterThan(.25);
  await expect.poll(progress).toBeLessThan(.65);
  const during=await matrix();
  expect(during).not.toBe(before);
  await page.waitForTimeout(1100);
  expect(await matrix()).toBe(during);
  await scrollTarget(".architecture .core",.18);
  await expect.poll(progress).toBe(1);
  expect(await matrix()).not.toBe(during);
  await scrollTarget(".architecture .core",.55);
  await expect.poll(progress).toBeGreaterThan(.25);
  await expect.poll(progress).toBeLessThan(.65);
  expect(await matrix()).toBe(during);
  await scrollTarget(".architecture .connectors",.5);
  await expect.poll(loopState).toBe("running");
  await page.evaluate(()=>window.scrollTo({top:0,behavior:"instant"}));
  await expect.poll(progress).toBe(0);
  await expect.poll(loopState).toBe("paused");
  await page.locator("#pause").click();
  await expect(page.locator("html")).toHaveClass(/paused/);
  await expect.poll(progress).toBe(1);
  await expect.poll(()=>page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(1);
});

test("gallery holds each world in frame while its own object animates",async({page},testInfo)=>{
  await page.emulateMedia({reducedMotion:"no-preference"});
  await page.goto("/lab/index.html");
  const gallery=page.locator(".lab-gallery");
  const world=page.locator(".world");
  const get=async i=>world.nth(i).evaluate(el=>Number(el.dataset.motionProgress));
  if(testInfo.project.name==="desktop"){
    const move=async p=>page.evaluate(p=>{
      const g=document.querySelector(".lab-gallery"),s=g.querySelector(".gallery-sticky");
      const start=g.getBoundingClientRect().top+scrollY-document.querySelector(".nav").offsetHeight;
      window.scrollTo({top:start+(g.offsetHeight-s.offsetHeight)*p,behavior:"instant"});
    },p);
    const strip=()=>page.locator(".gallery-strip").evaluate(el=>getComputedStyle(el).transform);
    const rotation=()=>world.nth(1).locator(".world-object").evaluate(el=>getComputedStyle(el).rotate);
    await move(.40);await expect(gallery).toHaveAttribute("data-active-world","1");
    await expect.poll(()=>get(1)).toBeGreaterThan(0);
    await expect.poll(()=>get(1)).toBeLessThan(.2);
    const fixed=await strip(),initial=await rotation();
    expect(await get(2)).toBe(0);
    await move(.55);await expect.poll(()=>get(1)).toBeGreaterThan(.6);
    expect(await strip()).toBe(fixed);
    expect(await rotation()).not.toBe(initial);
    expect(await get(2)).toBe(0);
    await move(.81);await expect(gallery).toHaveAttribute("data-active-world","2");
    await expect.poll(()=>get(2)).toBeGreaterThan(0);
    await expect.poll(()=>get(2)).toBeLessThan(.4);
    await move(.08);await expect(gallery).toHaveAttribute("data-active-world","0");
    await expect.poll(()=>get(2)).toBe(0);
  }else{
    await expect.poll(()=>get(2)).toBe(0);
    await world.nth(2).locator(".world-art").scrollIntoViewIfNeeded();
    await expect.poll(()=>get(2)).toBeGreaterThan(0);
  }
});

test("local photographs decode and gallery navigation centers each selected world",async({page,request},testInfo)=>{
  for(const name of ["form","noir","terra"]){
    const response=await request.get("/lab/assets/"+name+".webp");
    expect(response.status()).toBe(200);
    expect(response.headers()["content-type"]).toContain("image/webp");
    expect((await response.body()).subarray(8,12).toString()).toBe("WEBP");
  }
  for(const name of ["layout","palette","device","orbit","database","store","scroll"]){
    const response=await request.get("/lab/assets/icon-"+name+".svg");
    expect(response.status()).toBe(200);
    expect(response.headers()["content-type"]).toContain("image/svg+xml");
  }
  await page.emulateMedia({reducedMotion:"no-preference"});
  if(testInfo.project.name==="desktop")await page.setViewportSize({width:960,height:580});
  await page.goto("/lab/index.html#showcase");
  const gallery=page.locator(".lab-gallery");
  const tabs=page.locator(".gallery-tab");
  const worlds=page.locator(".world");
  const centered=async i=>worlds.nth(i).evaluate(el=>{
    const a=el.getBoundingClientRect(),b=document.querySelector(".gallery-window").getBoundingClientRect();
    return Math.abs(a.left+a.width/2-b.left-b.width/2);
  });
  const imageLoaded=async i=>worlds.nth(i).locator(".world-photo").evaluate(img=>img.complete&&img.naturalWidth===1440&&img.naturalHeight===810);
  if(testInfo.project.name==="desktop"){
    await expect(page.locator(".gallery-sticky")).toHaveCSS("position","sticky");
  }else{
    await expect(page.locator(".gallery-sticky")).not.toHaveCSS("position","sticky");
    expect(await page.locator(".gallery-window").evaluate(el=>el.scrollWidth>el.clientWidth*2)).toBeTruthy();
    await expect(page.locator(".gallery-window")).toHaveCSS("scroll-snap-type","x mandatory");
  }
  for(const i of [1,2,0]){
    await tabs.nth(i).click();
    await expect(gallery).toHaveAttribute("data-active-world",String(i));
    await expect(tabs.nth(i)).toHaveAttribute("aria-pressed","true");
    await expect.poll(()=>centered(i)).toBeLessThan(3);
    await expect.poll(()=>imageLoaded(i)).toBeTruthy();
  }
  await page.locator('button[data-theme="noir"]').click();
  await expect(page.locator("#store-photo")).toHaveAttribute("src","./assets/noir.webp");
  await page.locator("#store-photo").scrollIntoViewIfNeeded();
  await expect.poll(()=>page.locator("#store-photo").evaluate(img=>img.complete&&img.naturalWidth===1440)).toBeTruthy();
  await page.locator('button[data-theme="terra"]').click();
  await expect(page.locator("#store-photo")).toHaveAttribute("src","./assets/terra.webp");
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
  await page.locator("#pause").click();
  await expect(page.locator(".gallery-sticky")).not.toHaveCSS("position","sticky");
  await expect(page.locator(".gallery-strip")).toHaveCSS("transform","none");
  await expect(page.locator(".gallery-tabs")).toBeHidden();
});
