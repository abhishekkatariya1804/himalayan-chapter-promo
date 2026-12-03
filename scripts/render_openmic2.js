const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{const b=await chromium.launch();fs.mkdirSync('out/openmic_3dec_v2',{recursive:true});
for(const [n,w,h] of [['openmic_3dec_poster_1080x1620',1080,1620],['openmic_3dec_instagram_1080x1350',1080,1350],['openmic_3dec_story_1080x1920',1080,1920]]){
 const pg=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:2});
 const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto('file://'+path.resolve('templates/openmic2.html')+`?w=${w}&h=${h}`);await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(300);
 await pg.locator('#p').screenshot({path:`out/openmic_3dec_v2/${n}.png`});console.log(n,errs.join(';'));await pg.close();}
await b.close();})();
