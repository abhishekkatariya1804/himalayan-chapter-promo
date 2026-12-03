const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
for(const s of ['s1','s2','s3','s4','s5','s6','s7']){await pg.goto('file://'+path.resolve('templates/reel_overlay.html')+'?s='+s);await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(150);
 await pg.screenshot({path:`reel/${s}.png`,omitBackground:true});}
await b.close();})();
