import {test,expect} from '@playwright/test';test('Shopono landing gallery, reel, motion, and FAQ',async({page})=>{await page.emulateMedia({reducedMotion:'reduce'});await page.goto('/landing/index.html');await expect(page.locator('#loader')).toHaveClass(/done/);await expect(page.locator('h1')).toBeVisible();await expect(page.locator('.project')).toHaveCount(6);await page.locator('.project').first().click();await expect(page.locator('#detail')).toBeVisible();await expect(page.locator('#dialog-title')).toContainText('فورما');await page.locator('#close').click();await page.locator('#reel').click();await expect(page.locator('#reel-controls')).toBeVisible();await page.locator('#pause').click();await page.locator('#close').click();await page.locator('.services summary').first().click();await expect(page.locator('.services details').first()).toHaveAttribute('open','');await expect(page.locator('#motion')).toHaveAttribute('aria-pressed','true');expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();});
test('audio default intent and explicit mute',async({page})=>{
 await page.goto('/landing/index.html');
 await expect(page.locator('#loader')).toHaveClass(/done/);
 const button=page.locator('#sound'), label=page.locator('#sound-label');
 // Browser autoplay policies can suspend AudioContext before a trusted gesture.
 // Both initial states must still express enabled intent, not explicit mute.
 await expect(label).toHaveText(/^(صدا روشن|برای صدا کلیک کن)$/);
 const initial=await button.getAttribute('aria-pressed');
 expect(['true','false']).toContain(initial);
 if(initial==='false'){
   await expect(button).toHaveAttribute('aria-label','فعال‌سازی صدا');
   await page.locator('h1').click();
 }
 await expect(button).toHaveAttribute('aria-pressed','true');
 await expect(button).toHaveAttribute('aria-label','غیرفعال‌سازی صدا');
 await expect(label).toHaveText('صدا روشن');
 await button.click();
 await expect(button).toHaveAttribute('aria-pressed','false');
 await expect(label).toHaveText('صدا خاموش');
 await page.locator('h1').click();
 await expect(button).toHaveAttribute('aria-pressed','false');
 await expect(label).toHaveText('صدا خاموش');
 await button.click();
 await expect(button).toHaveAttribute('aria-pressed','true');
 await expect(label).toHaveText('صدا روشن');
});

test('scroll choreography responds to scroll and resets on pause',async({page})=>{
 await page.emulateMedia({reducedMotion:'no-preference'});
 await page.setViewportSize({width:1440,height:900});
 await page.goto('/landing/index.html');
 await expect(page.locator('#loader')).toHaveClass(/done/);
 await expect(page.locator('html')).toHaveClass(/scroll-motion/);
 await page.evaluate(()=>window.scrollTo({top:300,behavior:'instant'}));
 await expect.poll(()=>page.locator('.hero').evaluate(el=>Number(el.style.getPropertyValue('--hero-scroll')))).toBeGreaterThan(0);
 await page.locator('#work').scrollIntoViewIfNeeded();
 await expect.poll(()=>page.locator('.project .art').first().evaluate(el=>el.style.getPropertyValue('--enter'))).not.toBe('');
 await page.locator('#motion').click();
 await expect(page.locator('html')).not.toHaveClass(/scroll-motion/);
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
});

test('night walk stays pinned, scrubs forward/backward and releases',async({page})=>{
 await page.emulateMedia({reducedMotion:'no-preference'});await page.setViewportSize({width:1440,height:900});await page.goto('/landing/index.html');
 await expect(page.locator('html')).toHaveClass(/story-ready/);
 const distance=await page.locator('#hero-stage').evaluate(el=>el.offsetHeight-el.querySelector('.hero-pin').offsetHeight);
 expect(distance).toBeGreaterThan(900);
 const seek=async(p)=>{await page.evaluate(y=>window.scrollTo({top:y,behavior:'instant'}),distance*p);await expect.poll(()=>page.locator('#hero-stage').evaluate(el=>Number(el.dataset.storyProgress))).toBeCloseTo(p,1);};
 await seek(.25);expect(Math.abs(await page.locator('.hero-pin').evaluate(el=>el.getBoundingClientRect().top))).toBeLessThan(2);
 await seek(.75);await seek(.35);await seek(1);
 await page.evaluate(y=>window.scrollTo({top:y+250,behavior:'instant'}),distance);await expect.poll(()=>page.locator('.hero-pin').evaluate(el=>el.getBoundingClientRect().top)).toBeLessThan(-200);
});
test('night walk reduced motion is not pinned',async({page})=>{await page.emulateMedia({reducedMotion:'reduce'});await page.goto('/landing/index.html');await expect(page.locator('#loader')).toHaveClass(/done/);expect(await page.locator('.hero-pin').evaluate(el=>getComputedStyle(el).position)).toBe('relative');});

test('portrait story is a dedicated composition and emits scroll foot contacts',async({page})=>{await page.emulateMedia({reducedMotion:'no-preference'});await page.setViewportSize({width:390,height:844});await page.goto('/landing/index.html');await expect(page.locator('#hero-stage')).toHaveAttribute('data-story-mode','portrait');await page.evaluate(()=>{window.stepEvents=[];document.addEventListener('shopono:footstep',e=>window.stepEvents.push(e.detail));});const distance=await page.locator('#hero-stage').evaluate(el=>el.offsetHeight-el.querySelector('.hero-pin').offsetHeight);await page.evaluate(y=>scrollTo({top:y,behavior:'instant'}),distance*.10);await expect.poll(()=>page.evaluate(()=>window.stepEvents.length)).toBe(1);await page.evaluate(y=>scrollTo({top:y,behavior:'instant'}),distance*.19);await expect.poll(()=>page.evaluate(()=>window.stepEvents.length)).toBe(2);expect(await page.evaluate(()=>window.stepEvents.map(x=>x.foot))).toEqual(['left','right']);await page.waitForTimeout(200);expect(await page.evaluate(()=>window.stepEvents.length)).toBe(2);});

test('Resonance header morphs and returns at scroll threshold',async({page})=>{await page.setViewportSize({width:1440,height:900});await page.goto('/landing/index.html');await expect(page.locator('.resonance-nav')).toHaveAttribute('data-nav-state','wide');await page.evaluate(()=>scrollTo({top:100,behavior:'instant'}));await expect(page.locator('.resonance-nav')).toHaveAttribute('data-nav-state','compact');await page.evaluate(()=>scrollTo({top:0,behavior:'instant'}));await expect(page.locator('.resonance-nav')).toHaveAttribute('data-nav-state','wide');});
for(const width of [1440,390])test('Resonance navigation opens all independent pages at '+width,async({page})=>{await page.setViewportSize({width,height:844});await page.emulateMedia({reducedMotion:'reduce'});await page.goto('/landing/index.html');await expect(page.locator('#loader')).toHaveClass(/done/);for(const [file,title] of [['templates','هر فروشگاه'],['features','از یک ایده'],['about','تجارت مستقل'],['start','وقت ساختن'],['index','فروشگاهت']]){if(width===390&&file!=='start'&&file!=='index')await page.locator('.nav-toggle').click();await page.locator('.resonance-nav a[href="./'+file+'.html"]').first().click();await expect(page).toHaveURL(new RegExp('/landing/'+file+'\\.html$'));await expect(page.locator('h1')).toContainText(title);expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();}});
test('Resonance filter and local brief work without a backend',async({page})=>{await page.goto('/landing/templates.html');await page.locator('[data-filter="tech"]').click();await expect(page.locator('.template-card:visible')).toHaveCount(1);await page.locator('.template-card:visible a').click();await expect(page.locator('select[name="theme"]')).toHaveValue('2');await page.locator('input[name="brand"]').fill('فروشگاه نمونه');await page.locator('#brief button[type="submit"]').click();await expect(page.locator('#brief-text')).toContainText('فروشگاه نمونه');await expect(page.locator('#brief-text')).toContainText('نوا');});
