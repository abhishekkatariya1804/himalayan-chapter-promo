const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{const b=await chromium.launch();fs.mkdirSync('out/openmic_3dec_v3',{recursive:true});
const only=process.argv[2];
for(const [n,h] of [['openmic_3dec_poster_1080x1440',1440],['openmic_3dec_instagram_1080x1350',1350],['openmic_3dec_story_1080x1920',1920]]){
 if(only&&!n.includes(only))continue;
 const pg=await b.newPage({viewport:{width:1080,height:h},deviceScaleFactor:2});
 const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto('file://'+path.resolve('templates/openmic3.html')+`?h=${h}`);await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(500);
 console.log(n,errs.join(';'),JSON.stringify(await pg.evaluate(()=>window.__layout)));
 await pg.locator('#p').screenshot({path:`out/openmic_3dec_v3/${n}.png`});await pg.close();}
await b.close();})();
