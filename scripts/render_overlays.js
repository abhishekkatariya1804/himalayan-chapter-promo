// Renders transparent overlay PNGs for reels.
//   node scripts/render_overlays.js          -> templates/reel_overlay.html  scenes s1..s7 -> reel/s1.png ...
//   node scripts/render_overlays.js recap    -> templates/recap_overlay.html scenes r1..r7 -> reel/r1.png ...
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
const recap=process.argv[2]==='recap';
const tpl=recap?'templates/recap_overlay.html':'templates/reel_overlay.html';
const scenes=[1,2,3,4,5,6,7].map(i=>(recap?'r':'s')+i);
fs.mkdirSync('reel',{recursive:true});
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
for(const s of scenes){await pg.goto('file://'+path.resolve(tpl)+'?s='+s);await pg.evaluate(()=>document.fonts.ready);
 await pg.evaluate(()=>Promise.all([...document.images].map(i=>i.decode().catch(()=>{}))));await pg.waitForTimeout(150);
 await pg.screenshot({path:`reel/${s}.png`,omitBackground:true});}
await b.close();})();
