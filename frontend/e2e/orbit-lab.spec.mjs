import {test,expect} from "@playwright/test";

test("Orbit Lab is separate, bilingual and interactive",async({page},testInfo)=>{
  const errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  await page.emulateMedia({reducedMotion:"reduce"});
  await page.goto("/landings/");
  await expect(page.getByRole("link",{name:/مشاهده Orbit Lab/})).toHaveAttribute("href","/lab/index.html");
  await page.getByRole("link",{name:/مشاهده Orbit Lab/}).click();
  await expect(page.locator("h1")).toHaveText(/Commerce,\s*unbound\./);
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
  await expect(page.locator("html")).toHaveAttribute("dir","rtl");
  await expect(page.locator("h1")).toContainText("تجارت");
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
  await page.locator("#language").click();
  await expect(page.locator("html")).toHaveAttribute("dir","ltr");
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
