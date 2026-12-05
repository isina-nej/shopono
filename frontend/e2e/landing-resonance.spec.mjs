import {test,expect} from '@playwright/test';test('Shopono landing gallery, reel, motion, and FAQ',async({page})=>{await page.emulateMedia({reducedMotion:'reduce'});await page.goto('/landing/index.html');await expect(page.locator('#loader')).toHaveClass(/done/);await expect(page.locator('h1')).toBeVisible();await expect(page.locator('.project')).toHaveCount(6);await page.locator('.project').first().click();await expect(page.locator('#detail')).toBeVisible();await expect(page.locator('#dialog-title')).toContainText('فورما');await page.locator('#close').click();await page.locator('#reel').click();await expect(page.locator('#reel-controls')).toBeVisible();await page.locator('#pause').click();await page.locator('#close').click();await page.locator('.services summary').first().click();await expect(page.locator('.services details').first()).toHaveAttribute('open','');await expect(page.locator('#motion')).toHaveAttribute('aria-pressed','true');expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();});
test('audio default intent and explicit mute',async({page})=>{await page.goto('/landing/index.html');await expect(page.locator('#loader')).toHaveClass(/done/);await expect(page.locator('#sound')).toHaveAttribute('aria-label','غیرفعال‌سازی صدا');await page.locator('#sound').click();await expect(page.locator('#sound-label')).toHaveText('صدا خاموش');await page.locator('h1').click();await expect(page.locator('#sound-label')).toHaveText('صدا خاموش');});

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
