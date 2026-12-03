const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{
 const b=await chromium.launch();fs.mkdirSync('out/posters',{recursive:true});
 const only=process.argv[2];
 const jobs=[
  ['lineup_instagram_1080x1350','lineup',0,1080,1350,2],
  ['lineup_story_1080x1920','lineup',0,1080,1920,1],
  ['lineup_A4_print','lineup',0,1240,1754,3], // 3720x5262 ≈ A4 @ 450dpi
  ...[0,1,2,3].map(i=>[`event${i+1}_instagram_1080x1350`,'single',i,1080,1350,2]),
  ...[0,1,2,3].map(i=>[`event${i+1}_story_1080x1920`,'single',i,1080,1920,1]),
 ];
 for(const [n,m,i,w,h,s] of jobs){ if(only&&!n.includes(only))continue;
  const pg=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:s});
  await pg.goto('file://'+path.resolve('templates/poster.html')+`?mode=${m}&i=${i}&w=${w}&h=${h}`);
  await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(150);
  await pg.locator('#p').screenshot({path:`out/posters/${n}.png`});
  if(n.includes('A4')) await pg.pdf({path:`out/posters/${n}.pdf`,width:'210mm',height:'297mm',printBackground:true,pageRanges:'1'}).catch(e=>console.log(e.message));
  await pg.close(); console.log(n);
 }
 await b.close();
})();
