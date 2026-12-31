// Everything a scene needs: timing from the voice, easing, drawing, faces that lip-sync, captions, particles, camera.
export const W=1080,H=1920,PI=Math.PI,TAU=PI*2
let J,LN={}
export async function load(u){J=await(await fetch(u)).json(); for(const l of J.lines)LN[l.id]=l; return J}
export const dur=()=>J.dur
const L=id=>{if(!LN[id])throw new Error('no line '+id);return LN[id]}
export const A=(id,o=0)=>L(id).t0+o, Z=(id,o=0)=>L(id).t1+o                       // start / end of a line
export const wt=(id,w,n=0)=>{const m=L(id).words.filter(x=>x[0].toLowerCase().includes(w.toLowerCase()));if(!m[n])throw new Error(`no word ${w} in ${id}`);return m[n][1]} // when a word is said
export const mouthOf=(who,t)=>{for(const l of J.lines)if(l.who===who&&t>=l.t0-.03&&t<l.t1+.03){const k=(t-l.t0)*J.fps,i=Math.floor(k),e=l.env,a=e[Math.max(0,Math.min(i,e.length-1))]||0,b=e[Math.max(0,Math.min(i+1,e.length-1))]||0;return a+(b-a)*(k-i)}return 0}
// ---- maths
export const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), lerp=(a,b,m)=>a+(b-a)*m, u=(t,a,b)=>cl((t-a)/(b-a))
export const ss=(t,a,b)=>{const x=u(t,a,b);return x*x*(3-2*x)}, out=(t,a,b)=>1-(1-u(t,a,b))**3, inn=(t,a,b)=>u(t,a,b)**3
export const back=(t,a,b,k=1.9)=>{const x=u(t,a,b)-1;return 1+x*x*((k+1)*x+k)}
export const spring=(t,a,f=3.2,d=5)=>{const x=t-a;return x<=0?0:1-Math.exp(-d*x)*Math.cos(TAU*f*x)}
export const rnd=(i,s=0)=>{const v=Math.sin(i*127.1+s*311.7+.5)*43758.5453;return v-Math.floor(v)}
export const kick=(t,a,d=6)=>t<a?0:Math.exp(-(t-a)*d)                               // 1 at a, then dies away: hits and punches
export const wob=(t,s=0,f=1)=>Math.sin(t*f*TAU+s*2.1)
// ---- camera
export function cam(c,{x=540,y=860,z=1,r=0,shake=0,t=0}={}){c.translate(540,860);c.rotate(r+shake*.012*Math.sin(t*61));c.scale(z,z);c.translate(-x+shake*22*Math.sin(t*83),-y+shake*22*Math.cos(t*71))}
// ---- drawing
export const mixc=(a,b,m)=>{const h=s=>[1,3,5].map(i=>parseInt(s.slice(i,i+2),16)),p=h(a),q=h(b);return '#'+p.map((v,i)=>Math.round(lerp(v,q[i],m)).toString(16).padStart(2,'0')).join('')}
export const fill=(c,col,a=1)=>{const o=c.globalAlpha;c.globalAlpha=o*a;c.fillStyle=col;c.fill();c.globalAlpha=o}
export const stroke=(c,col,w,a=1)=>{const o=c.globalAlpha;c.globalAlpha=o*a;c.strokeStyle=col;c.lineWidth=w;c.lineCap='round';c.lineJoin='round';c.stroke();c.globalAlpha=o}
export const ell=(c,x,y,rx,ry=rx,r=0)=>{c.beginPath();c.ellipse(x,y,Math.max(rx,.01),Math.max(ry,.01),r,0,TAU)}
export const rr=(c,x,y,w,h,r)=>{c.beginPath();c.roundRect(x,y,Math.max(w,.01),Math.max(h,.01),r)}
export const poly=(c,...p)=>{c.beginPath();for(let i=0;i<p.length;i+=2)i?c.lineTo(p[i],p[i+1]):c.moveTo(p[i],p[i+1]);c.closePath()}
export const line=(c,...p)=>{c.beginPath();for(let i=0;i<p.length;i+=2)i?c.lineTo(p[i],p[i+1]):c.moveTo(p[i],p[i+1])}
export const lin=(c,x0,y0,x1,y1,...s)=>{const g=c.createLinearGradient(x0,y0,x1,y1);s.forEach((k,i)=>Array.isArray(k)?g.addColorStop(k[0],k[1]):g.addColorStop(i/(s.length-1),k));return g}
export const rad=(c,x,y,r,...s)=>{const g=c.createRadialGradient(x,y,0,x,y,r);s.forEach((k,i)=>Array.isArray(k)?g.addColorStop(k[0],k[1]):g.addColorStop(i/(s.length-1),k));return g}
export const at=(c,x,y,f,{s=1,sx=1,sy=1,r=0,a=1}={})=>{if(a<=0||s<=0)return;c.save();c.translate(x,y);c.rotate(r);c.scale(s*sx,s*sy);c.globalAlpha*=a;f(c);c.restore()}
export function text(c,s,x,y,size,{col='#fff',font='AB',al='center',ol=null,olw=0,r=0,sc=1,a=1,sp=0,max=0}={}){
  c.save();c.translate(x,y);c.rotate(r);c.font=`${size}px ${font}`;c.letterSpacing=sp+'px';const w=c.measureText(s).width;if(max&&w>max)sc*=max/w;c.scale(sc,sc);c.globalAlpha*=a;c.textAlign=al;c.textBaseline='middle';c.lineJoin='round';if(ol){c.strokeStyle=ol;c.lineWidth=olw;c.strokeText(s,0,0)}c.fillStyle=col;c.fillText(s,0,0);c.restore();return w*sc}
export const tw=(c,s,size,font='AB')=>{c.save();c.font=`${size}px ${font}`;const w=c.measureText(s).width;c.restore();return w}
export function bubble(c,s,x,y,{size=46,sc=1,fillc='#fff',col='#15110f',tail=[0,64],r=0}={}){if(sc<=0)return;const w=tw(c,s,size)+60,h=size+48;at(c,x,y,c=>{poly(c,-24,h/2-8,tail[0],h/2+tail[1],24,h/2-8);fill(c,fillc);rr(c,-w/2,-h/2,w,h,26);fill(c,fillc);text(c,s,0,2,size,{col})},{s:sc,r})}
export function limb(c,x0,y0,x1,y1,w,col,bend=0,hand=true){const mx=(x0+x1)/2,my=(y0+y1)/2,dx=x1-x0,dy=y1-y0,l=Math.hypot(dx,dy)||1;c.beginPath();c.moveTo(x0,y0);c.quadraticCurveTo(mx-dy/l*bend*2,my+dx/l*bend*2,x1,y1);stroke(c,col,w);if(hand){ell(c,x1,y1,w*.85);fill(c,col)}}
// ---- faces. look [-1..1,-1..1], open 0..1 mouth from mouthOf(), smile -1..1
export const blink=(t,s=0)=>{const p=(t+s*1.7+.9)%(2.6+s%1.3);return p<.16?cl(Math.abs(p-.08)/.08):1}
export function eye(c,x,y,rx,ry,{look=[0,0],open=1,pup=.5,lid=0,lidc='#000',iris='#15110f',white='#fff'}={}){if(open<.12){c.beginPath();c.moveTo(x-rx*.8,y);c.quadraticCurveTo(x,y+ry*.35,x+rx*.8,y);stroke(c,iris,rx*.28);return}
  c.save();ell(c,x,y,rx,ry*open);fill(c,white);c.clip();const px=x+look[0]*rx*.45,py=y+look[1]*ry*.4;ell(c,px,py,rx*pup*1.1,rx*pup*1.25);fill(c,iris);ell(c,px-rx*.16,py-rx*.22,rx*.17);fill(c,'#fff');if(lid>0){c.beginPath();c.rect(x-rx*1.3,y-ry*1.2,rx*2.6,ry*2.2*lid+ry*.1);fill(c,lidc)}c.restore()}
export function mouth(c,x,y,w,open,smile=.5,{lip='#15110f',ink='#3d0a12',tongue='#ff6f61'}={}){if(open<.07){c.beginPath();c.moveTo(x-w*.5,y-smile*w*.14);c.quadraticCurveTo(x,y+smile*w*.42,x+w*.5,y-smile*w*.14);stroke(c,lip,w*.16);return}
  const h=w*(.2+.75*open);c.save();ell(c,x,y+h*.1,w*(.52-.1*open),h*.62);fill(c,ink);c.clip();ell(c,x,y+h*.62,w*.36,h*.38);fill(c,tongue);c.beginPath();c.rect(x-w,y-h*.62,2*w,h*.24);fill(c,'#fff');c.restore()}
// ---- particles: n bits thrown out at time a. draw(c,i,life 0..1,size)
export function burst(c,t,a,x,y,{n=30,sp=900,g=900,life=1.2,size=16,ang=[0,TAU],seed=1},draw){const q=t-a;if(q<0||q>life)return;for(let i=0;i<n;i++){const th=lerp(ang[0],ang[1],rnd(i,seed)),v=sp*(.35+.65*rnd(i,seed+1)),k=(1-Math.exp(-2.2*q))/2.2;at(c,x+Math.cos(th)*v*k,y+Math.sin(th)*v*k+g*q*q/2,c=>draw(c,i,q/life,size*(.5+rnd(i,seed+2))),{r:rnd(i,seed+3)*TAU+q*8*(rnd(i,seed+4)-.5)})}}
// ---- captions: two or three words at a time, the spoken word in the speaker's colour
let GR=null
export function captions(c,t,{y=1390,size=80,ol='#15110f',hide=[]}={}){
  if(!GR){GR=[];for(const l of J.lines){if(!l.words.length)continue;let g=[],n=0;const flush=e=>{if(g.length)GR.push({id:l.id,who:l.who,w:g,a:g[0][1],b:e});g=[];n=0};l.words.forEach((w,i)=>{g.push(w);n+=w[0].length+1;const nx=l.words[i+1];if(nx&&(n>15||/[.,?!]$/.test(w[0])&&n>5||n+nx[0].length>20))flush(nx[1])});const nl=J.lines[J.lines.indexOf(l)+1];flush(Math.min(l.t1+.25,nl&&nl.who!=='X'?nl.t0:l.t1+.25))}}
  for(const g of GR){if(hide.includes(g.id)||t<g.a-.02||t>=g.b-.02)continue;const ws=g.w.map(w=>w[0].toUpperCase()),rows=[[]];ws.forEach((w,i)=>{const r=rows.at(-1);if(r.length&&tw(c,[...r.map(j=>ws[j]),w].join(' '),size)>830)rows.push([i]);else r.push(i)})
   const k=.84+.16*back(t,g.a-.02,g.a+.13,2.4);rows.forEach((r,ri)=>{const full=r.map(j=>ws[j]).join(' '),wd=tw(c,full,size),sc=Math.min(1,850/wd)*k;let x=525-wd*sc/2;const yy=y-(rows.length-1)*48+ri*96;for(const j of r){const cur=t>=g.w[j][1]-.03&&(j===g.w.length-1||t<g.w[j+1][1]-.03);text(c,ws[j],x,yy,size,{col:cur?J.cast[g.who].color:'#fff',al:'left',ol,olw:26,sc});x+=tw(c,ws[j]+' ',size)*sc}})}}
