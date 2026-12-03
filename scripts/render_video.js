const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{
 const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
 await pg.goto('file://'+path.resolve('templates/video.html'));await pg.evaluate(()=>document.fonts.ready);
 const dur=await pg.evaluate(()=>DURATION);const fps=30;
 const preview=process.argv[2]; const dir=preview?'/tmp/claude-0/-home-user/6e009013-0555-5e10-a1fb-baa854cd7f04/scratchpad/prev':'/tmp/claude-0/-home-user/6e009013-0555-5e10-a1fb-baa854cd7f04/scratchpad/frames';
 fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});
 const times=preview?preview.split(',').map(Number):Array.from({length:Math.round(dur*fps)},(_,i)=>i/fps);
 let i=0;for(const t of times){await pg.evaluate(t=>render(t),t);
  await pg.screenshot({path:`${dir}/${String(i++).padStart(5,'0')}.${preview?'png':'jpg'}`,...(preview?{}:{type:'jpeg',quality:95})});}
 console.log('dur',dur,'frames',i);await b.close();
})();
