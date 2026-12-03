// Captures the website at phone size: full-page screenshots of each page + text.
// Usage: node scripts/capture_site.js  -> out/web/<page>.png, out/web/<page>.txt
const {chromium,devices}=require('playwright');const fs=require('fs');
const pages=['','menu','events','retreats','stay','volunteer','visit'];
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:3});
for(const pg of pages){const p=await ctx.newPage();await p.goto('https://nostalgiaco.in/'+pg,{waitUntil:'networkidle',timeout:60000});await p.waitForTimeout(1500);
 const H=await p.evaluate(()=>document.body.scrollHeight);for(let y=0;y<H;y+=500){await p.evaluate(y=>window.scrollTo(0,y),y);await p.waitForTimeout(250);}
 await p.evaluate(()=>window.scrollTo(0,0));await p.waitForTimeout(800);const n=pg||'home';
 await p.screenshot({path:`out/web/${n}.png`,fullPage:true});fs.writeFileSync(`out/web/${n}.txt`,await p.evaluate(()=>document.body.innerText));
 console.log(n,H);await p.close();}
await b.close();})();
