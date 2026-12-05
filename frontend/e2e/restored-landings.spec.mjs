import {test,expect} from "@playwright/test";
const designs=[
 ["Cinematic","/",".v3-hero"],["Launch","/landings/launch/","[data-landing=launch]"],
 ["Atelier","/landings/atelier/","[data-landing=atelier]"],["Command","/landings/command/","[data-landing=command]"],
 ["Orbit","/landings/orbit/","h1"],["V1 Classic","/landings/classic/",".classic-archive .hero"],
 ["V2 Creative","/landings/creative/",".v2-hero"],["V4 Green","/landing-green/index.html","#preview-store"],
 ["V4 Resonance","/landing/index.html","#world"],["Orbit Lab","/lab/index.html","#orbit"],["Resonance Original","/landing-resonance-original/index.html","#world"],["Resonance Sensory","/landing-sensory/index.html","#volume"]
];
for(const [name,path,marker] of designs)test("gallery opens "+name+" without document overflow",async({page})=>{
 await page.emulateMedia({reducedMotion:"reduce"});
 await page.goto("/landings/");
 await expect(page.locator(".lc-card")).toHaveCount(12);
 const card=page.locator('.lc-card[href="'+path+'"]');
 await expect(card).toHaveCount(1);await expect(card).toHaveCSS("position","static");await card.click({timeout:10000});
 await expect(page).toHaveURL(new URL(path,"http://127.0.0.1:3004").href);
 await expect(page.locator("h1")).toBeVisible();
 await expect(page.locator(marker).first()).toBeAttached();
 await expect.poll(()=>page.evaluate(()=>document.documentElement.scrollWidth-innerWidth),{message:name+" document overflow"}).toBeLessThanOrEqual(1);
});
test("classic retains the original light palette and no motion shell",async({page})=>{
 await page.goto("/landings/classic/");await expect(page.locator(".classic-archive .hero")).toBeVisible();
 await expect(page.locator("body")).toHaveCSS("background-color","rgb(247, 246, 242)");
 await expect(page.locator(".v2-pause")).toHaveCount(0);
 await page.getByRole("navigation",{name:"انتخاب طراحی صفحه اصلی"}).getByRole("link",{name:/Cinematic/}).click();
 await expect(page.locator(".v3-hero")).toBeVisible();await expect(page.locator(".v2-pause")).toHaveCount(1);
});
test("creative restores original V2 controls independently of V3",async({page})=>{
 await page.goto("/landings/creative/");await expect(page.locator(".v2-hero")).toBeVisible();
 await expect(page.locator(".v3-hero")).toHaveCount(0);
 await page.getByRole("group",{name:"انتخاب طرح هرو"}).getByRole("button",{name:"بلوم",exact:true}).click();
 await expect(page.locator(".v2-float-main .store-preview")).toHaveClass(/tone-rose/);
 await page.getByRole("button",{name:"توقف حرکت"}).click();
 await expect(page.locator(".v2-canvas")).toHaveCount(0);
});
test("green archive retains theme, color, device and tour interactions",async({page})=>{
 await page.emulateMedia({reducedMotion:"reduce"});await page.goto("/landing-green/index.html");
 await page.locator("[data-choice=fashion]").click();await expect(page.locator("#preview-store")).toHaveAttribute("data-theme","fashion");
 await page.locator("[data-color]").nth(1).click();await expect(page.locator("[data-color]").nth(1)).toHaveAttribute("aria-pressed","true");
 await page.locator("[data-device=mobile]").click();await expect(page.locator("#preview-frame")).toHaveAttribute("data-device","mobile");
 await page.locator("#tour").click();await expect(page.locator("#tour-dialog")).toBeVisible();
 await page.locator("#next-tour").click();await expect(page.locator("#tour-count")).toHaveText("02 / 03");
 await page.locator("#close-tour").click();await expect(page.locator("#tour-dialog")).not.toBeVisible();
 await page.getByRole("link",{name:/بازگشت به گالری/}).click();await expect(page.locator(".lc-card")).toHaveCount(12);
});
