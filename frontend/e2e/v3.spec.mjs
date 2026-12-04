import {test,expect} from "@playwright/test";
test("V3 cinematic hero follows scroll in both directions",async({page},info)=>{
  test.skip(info.project.name!=="desktop","Desktop scroll scene; mobile uses static composition");
  await page.setViewportSize({width:1440,height:900});
  await page.goto("/");
  const hero=page.locator(".v3-hero");
  await expect(hero).toHaveAttribute("data-cinematic","active");
  const point=async p=>{await hero.evaluate((el,p)=>window.scrollTo(0,el.getBoundingClientRect().top+window.scrollY+(el.offsetHeight-window.innerHeight)*p),p)};
  await point(.53);
  await expect(hero).toHaveAttribute("data-chapter","inside");
  await point(.93);
  await expect(hero).toHaveAttribute("data-chapter","launch");
  await point(.05);
  await expect(hero).toHaveAttribute("data-chapter","assemble");
  await page.getByRole("button",{name:"توقف حرکت"}).click();
  await expect(hero).toHaveAttribute("data-cinematic","static");
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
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
