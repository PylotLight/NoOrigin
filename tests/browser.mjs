import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
const require=createRequire(import.meta.url);
const { chromium }=require('playwright');
const browser=await chromium.launch({
 executablePath:process.env.CHROME_BINARY||undefined,
 headless:true,
 args:['--no-sandbox','--enable-unsafe-webgpu','--use-angle=swiftshader','--enable-unsafe-swiftshader','--enable-features=Vulkan','--use-vulkan=swiftshader']
});
const page=await browser.newPage({viewport:{width:1440,height:950}});
const errors=[];page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>console.log('browser',m.type(),m.text().slice(0,250)));
const replay=JSON.parse(readFileSync(new URL('replays.json',import.meta.url),'utf8'));
const entry=new URL('../web/index.html',import.meta.url).href;
const controls=['r','a','d','w','s','e','Space'];
try{
 await page.goto(entry);await page.waitForFunction(()=>window.__emberTest&&window.__emberRenderer);
 await page.waitForTimeout(3000);
 console.log('renderer',await page.evaluate(()=>window.__emberRenderer));
 console.log('browser GPU',await page.evaluate(async()=>({secure:isSecureContext,api:!!navigator.gpu,adapter:!!(navigator.gpu&&await navigator.gpu.requestAdapter())})));
 await page.screenshot({path:'village.png'});
 for(let index=0;index<replay.paths.length;index++){
  const r=replay.paths[index];
  if(index)await page.getByRole('button',{name:'New seed'}).click();
  assert.equal(await page.evaluate(()=>window.__emberTest.getSeed()),r.seed);
  for(let i=0;i<r.path.length;i++){
   await page.keyboard.press(controls[r.path[i]]);
   if(index===0&&await page.evaluate(()=>window.__emberTest.exports.field(window.__emberTest.getState(),10))===5){await page.waitForTimeout(200);await page.screenshot({path:'dungeon.png'});}
  }
  assert.equal(await page.locator('#finish-title').textContent(),'The debt is paid.');assert.equal(await page.locator('#overlay').evaluate(x=>x.classList.contains('show')),true);
  await page.screenshot({path:'victory-'+index+'.png'});
  console.log('browser victory seed',r.seed,'actions',r.path.length);
  await page.getByRole('button',{name:'New expedition'}).click();
 }
 assert.equal(await page.locator('#root').textContent(),'0 / 1');
 await page.keyboard.press('s');
 assert.equal(await page.locator('#toast').textContent(),'The way is blocked.');
 await page.keyboard.press('r');assert.equal(await page.locator('#toast').textContent(),'Find the marked gate.');
 const fallback=await browser.newPage();await fallback.goto(entry+'?renderer=canvas');await fallback.waitForFunction(()=>window.__emberTest&&window.__emberRenderer);
 assert.equal(await fallback.evaluate(()=>window.__emberRenderer),'Canvas2D · forced');
 assert.deepEqual(errors,[]);
 console.log('PASS two real keyboard playthroughs, restart, collision, and forced fallback');
}finally{await browser.close()}
