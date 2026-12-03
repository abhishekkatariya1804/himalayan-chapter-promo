// Website-launch reel. Usage:
//   node scripts/render_website_launch.js stills   -> out/launch/still_<t>.jpg (preview frames)
//   node scripts/render_website_launch.js video    -> out/launch/website_launch_silent.mp4 (1080x1920, 30fps)
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');const {spawn}=require('child_process');
const mode=process.argv[2]||'stills';fs.mkdirSync('out/launch',{recursive:true});
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+path.resolve('templates/website_launch.html'));await p.evaluate(()=>document.fonts.ready);
await p.evaluate(()=>Promise.all([...document.images].map(i=>i.decode().catch(()=>{}))));await p.waitForTimeout(500);
if(mode==='stills'){for(const t of (process.argv[3]||'1.8,3.0,5.8,8,11.5,14,16.5,19,21.5,23.4,26').split(',')){await p.evaluate(t=>render(t),+t);await p.waitForTimeout(60);await p.screenshot({path:`out/launch/still_${t}.jpg`,type:'jpeg',quality:80});}}
else{const D=await p.evaluate(()=>DURATION),N=Math.round(D*30);
 const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','out/launch/website_launch_silent.mp4'],{stdio:['pipe','inherit','inherit']});
 for(let i=0;i<N;i++){await p.evaluate(t=>render(t),i/30);const buf=await p.screenshot({type:'jpeg',quality:93});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(i%90===0)console.log('frame',i,'/',N);}
 ff.stdin.end();await new Promise(r=>ff.on('close',r));}
await b.close();})();
