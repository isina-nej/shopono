import {test,expect} from "@playwright/test";
test("V3 cinematic hero follows scroll in both directions",async({page},info)=>{
  test.skip(info.project.name!=="desktop","Desktop scroll scene; mobile uses static composition");
  await page.setViewportSize({width:1440,height:900});
  await page.goto("/");
  const hero=page.locator(".v3-hero");
  await expect(hero).toHaveAttribute("data-cinematic","active");
  const point=async p=>{await hero.evaluate((el,p)=>window.scrollTo(0,el.getBoundingClientRect().top+window.scrollY+(el.offsetHeight-window.innerHeight)*p),p)};
  await point(.05);
  const initial=await page.locator(".v3-rig").evaluate(el=>getComputedStyle(el).transform);
  await point(.53);
  await expect(hero).toHaveAttribute("data-chapter","inside");
  await expect.poll(()=>page.locator(".v3-rig").evaluate(el=>getComputedStyle(el).transform)).not.toBe(initial);
  await expect.poll(()=>page.locator(".v3-sticky").evaluate(el=>Math.abs(el.getBoundingClientRect().top))).toBeLessThan(3);
  await point(.93);
  await expect(hero).toHaveAttribute("data-chapter","launch");
  await expect.poll(()=>page.locator(".v3-wash").evaluate(el=>Number(getComputedStyle(el).opacity))).toBeGreaterThan(.35);
  await point(.05);
  await expect(hero).toHaveAttribute("data-chapter","assemble");
  await page.getByRole("button",{name:"توقف حرکت"}).click();
  await expect(hero).toHaveAttribute("data-cinematic","static");
  try {
    await expect.poll(()=>page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(1);
  } catch(error) {
    const overflow=await page.evaluate(()=>({viewport:innerWidth,documentWidth:document.documentElement.scrollWidth,scrollX,scrollY,offenders:[...document.querySelectorAll("body *")].map(el=>{const r=el.getBoundingClientRect();return {tag:el.tagName,cls:el.getAttribute("class"),left:Math.round(r.left),right:Math.round(r.right),width:Math.round(r.width),position:getComputedStyle(el).position}}).filter(r=>r.left< -1||r.right>innerWidth+1).slice(0,40)}));
    console.log("V3 paused overflow diagnostics",JSON.stringify(overflow));
    throw error;
  }
  await expect(page.locator(".v2-story-preview").first()).toHaveCSS("transform","none");
});
test("V3 static hero preserves content and controls",async({page})=>{
  await page.emulateMedia({reducedMotion:"reduce"});
  await page.goto("/");
  await expect(page.locator(".v3-hero")).toHaveAttribute("data-cinematic","static");
  await expect(page.getByRole("link",{name:"انتخاب فروشگاه",exact:true})).toBeVisible();
  await page.getByRole("group",{name:"انتخاب طرح هرو"}).getByRole("button",{name:"بلوم",exact:true}).click();
  await expect(page.locator(".v3-screen .store-preview")).toHaveClass(/tone-rose/);
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
});
test("V3 mobile never pins the viewport",async({page},info)=>{
  test.skip(info.project.name!=="mobile","Mobile fallback");
  await page.goto("/");
  await expect(page.locator(".v3-hero")).toHaveAttribute("data-cinematic","static");
  await expect(page.getByRole("heading",{level:1})).toBeVisible();
});
