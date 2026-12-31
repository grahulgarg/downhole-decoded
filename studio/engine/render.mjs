// Draws scenes.js in headless Chrome, many frames at once, and pipes them to ffmpeg.
// node render.mjs <reel> video | stills 0 1.5 3 | strip   (strip = a contact sheet of the whole reel)
import {createServer} from 'node:http'; import {readFile,mkdir,writeFile,rm} from 'node:fs/promises'; import {spawn} from 'node:child_process'; import {once} from 'node:events'
import path from 'node:path'; import os from 'node:os'; import {fileURLToPath,pathToFileURL} from 'node:url'
const ENG=path.dirname(fileURLToPath(import.meta.url)), STUDIO=path.dirname(ENG), [,,reelArg,mode='video',...rest]=process.argv, REEL=path.resolve(reelArg), OUT=path.join(REEL,'build')
const {chromium}=await import(pathToFileURL(path.join(STUDIO,'tools/node_modules/playwright-core/index.mjs')).href)
const TY={'.js':'text/javascript','.mjs':'text/javascript','.html':'text/html','.json':'application/json','.ttf':'font/ttf','.png':'image/png','.jpg':'image/jpeg'}
const srv=createServer(async(q,r)=>{try{const p=path.normalize(path.join(STUDIO,decodeURIComponent(q.url.split('?')[0]))); if(!p.startsWith(STUDIO))throw 0; const b=await readFile(p); r.writeHead(200,{'content-type':TY[path.extname(p)]||'application/octet-stream'}); r.end(b)}catch{r.writeHead(404);r.end()}}); srv.listen(0,'127.0.0.1'); await once(srv,'listening')
const base=`http://127.0.0.1:${srv.address().port}`, rel=path.relative(STUDIO,REEL).split(path.sep).join('/'), J=JSON.parse(await readFile(path.join(OUT,'timing.json'),'utf8')), N=Math.round(J.dur*J.fps)
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--force-color-profile=srgb']})
const open=async()=>{const p=await browser.newPage({viewport:{width:1080,height:1920}}); p.on('pageerror',e=>{console.error('PAGE ERROR',e.message);process.exitCode=1}); p.on('console',m=>{if(m.type()==='error')console.error('console:',m.text())}); await p.goto(`${base}/engine/page.html?reel=${rel}`); await p.waitForFunction('window.READY===true',null,{timeout:30000}); return p}
const shot=(p,t,q=.95,s=1)=>p.evaluate(([t,q,s])=>window.shot(t,q,s),[t,q,s]).then(b=>Buffer.from(b,'base64'))
const run=(args)=>new Promise((ok,no)=>{const f=spawn('ffmpeg',['-y','-loglevel','error',...args],{stdio:['pipe','inherit','inherit']}); f.on('close',c=>c?no(new Error('ffmpeg '+c)):ok()); run.last=f})
try{
 if(mode==='video'){
  const K=Math.min(8,Math.max(2,Math.floor(os.cpus().length/3))), t0=Date.now(), segs=[]
  await Promise.all([...Array(K).keys()].map(async w=>{const a=Math.floor(N*w/K),b=Math.floor(N*(w+1)/K),f=path.join(OUT,`seg${w}.mp4`); segs[w]=f; const p=await open()
   const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate',String(J.fps),'-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-threads','3','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709',f],{stdio:['pipe','inherit','inherit']}); const done=once(ff,'close')
   for(let i=a;i<b;i++){if(!ff.stdin.write(await shot(p,i/J.fps)))await once(ff.stdin,'drain')} ff.stdin.end(); const[c]=await done; if(c)throw new Error('ffmpeg failed'); await p.close()}))
  await writeFile(path.join(OUT,'segs.txt'),segs.map(s=>`file '${s.replaceAll('\\','/')}'`).join('\n')); await run(['-f','concat','-safe','0','-i',path.join(OUT,'segs.txt'),'-c','copy',path.join(OUT,'silent.mp4')]); for(const s of segs)await rm(s)
  console.log(`${N} frames in ${((Date.now()-t0)/1000).toFixed(0)} s`)
 }else{
  if(mode==='cover'){const p=await open(); await writeFile(path.join(OUT,'cover.jpg'),await shot(p,-1,.93)); console.log('cover ok')} else {
  const strip=mode==='strip', T=strip?[...Array(Math.ceil(J.dur/(Number(rest[0])||2))).keys()].map(i=>i*(Number(rest[0])||2)+.5).filter(t=>t<J.dur):rest.map(Number), p=await open(), dir=path.join(OUT,'stills'); await rm(dir,{recursive:true,force:true}); await mkdir(dir,{recursive:true})
  for(let i=0;i<T.length;i++)await writeFile(path.join(dir,`${String(i).padStart(3,'0')}.jpg`),await shot(p,T[i],.9,strip?.25:(T.length>1?.5:1)))
  const cols=strip?9:Math.min(5,T.length); await run(['-framerate','1','-i',path.join(dir,'%03d.jpg'),'-vf',`tile=${cols}x${Math.ceil(T.length/cols)}:padding=6`,'-frames:v','1','-update','1',path.join(OUT,'sheet.png')]); console.log('sheet',T.map(x=>x.toFixed(1)).join(' '))}
 }
}finally{await Promise.race([browser.close(),new Promise(r=>setTimeout(r,4000))]);srv.close();srv.closeAllConnections()}
process.exit(process.exitCode||0)   // Chrome sometimes never says goodbye; the files are already written
