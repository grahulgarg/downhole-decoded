// Style "toon": the bright cartoon world of reel 001, with Kevin and the flatmate. Glossy shapes, soft light, big reactions.
import {W,H,TAU,PI,cl,lerp,rnd,ell,rr,poly,line,fill,stroke,at,lin,rad,eye,mouth,blink,limb,text} from 'kit'
export const PAL={K:['#fff0a0','#ffc436','#ef7f1a'],D:['#ffc074','#dd7a34','#8a3a22']}
export const bg=(c,...cols)=>{c.fillStyle=lin(c,0,0,0,H,...cols);c.fillRect(-500,-500,W+1000,H+1000)}
export const glow=(c,x,y,r,col,a=.6)=>{const o=c.globalAlpha;c.globalAlpha=o*a;c.fillStyle=rad(c,x,y,r,[0,col],[.35,col+'73'],[1,col+'00']);c.fillRect(x-r,y-r,2*r,2*r);c.globalAlpha=o}
export const rays=(c,x,y,t,col,a=.12,n=14)=>{c.beginPath();for(let i=0;i<n;i++){const h=i/n*TAU+t*.12;c.moveTo(x,y);c.lineTo(x+2400*Math.cos(h),y+2400*Math.sin(h));c.lineTo(x+2400*Math.cos(h+PI/n),y+2400*Math.sin(h+PI/n));c.closePath()}fill(c,col,a)}
export const motes=(c,t,col='#ffffff',n=26,a=.35)=>{for(let i=0;i<n;i++){ell(c,(rnd(i)*W+30*Math.sin(t*.7+i))%W,((rnd(i,1)-t*.03*(1+rnd(i,2)))%1+1)%1*H,2+6*rnd(i,3));fill(c,col,a*(.4+.6*Math.sin(t*2+i)**2))}}
const body=(c,tip)=>{const k=tip*.4;c.beginPath();c.moveTo(tip,-1.5);c.bezierCurveTo(.22+k,-1,.98,-.6,.98,.1);c.bezierCurveTo(.98,.66,.55,1,0,1);c.bezierCurveTo(-.55,1,-.98,.66,-.98,.1);c.bezierCurveTo(-.98,-.6,-.22+k,-1,tip,-1.5);c.closePath()}
// who: 'K' Kevin (blue cap), 'D' the flatmate (glasses), or your own three colours. arms/legs in units of r
export function drop(c,x,y,r,t,{who='K',look=[0,0],open=0,smile=.6,sx=1,sy=1,rot=0,arms=[[-1.35,.55],[1.35,.55]],legs=0,brow=0,wide=1,seed=0,lid,shadow=true,shades=false,closed=false}={}){const P=PAL[who]||who;lid=lid??(who==='D'?.42:0);at(c,x,y,c=>{
  if(shadow){ell(c,0,1.32,.9,.12);fill(c,'#000',.25)}
  if(legs!==null)for(const s of[-1,1]){const a=legs*s;limb(c,.35*s,.85,.35*s+.45*Math.sin(a),1.32,.13,P[2],0)}
  if(arms)arms.forEach(([ax,ay],i)=>{const s=i?1:-1;limb(c,.86*s,.3,ax,ay,.13,P[2],.18*s)})
  const tip=.12*Math.sin(t*4+seed);body(c,tip);c.fillStyle=(()=>{const g=c.createRadialGradient(-.35,-.25,.05,0,.1,1.5);g.addColorStop(0,P[0]);g.addColorStop(.45,P[1]);g.addColorStop(1,P[2]);return g})();c.fill()
  ell(c,-.55,-.32,.13,.27,.5);fill(c,'#fff',.75);ell(c,-.68,.12,.06,.09,.2);fill(c,'#fff',.75);for(const s of[-1,1]){ell(c,s*.62,.36,.15,.09);fill(c,'#ff5a5a',.35)}
  const op=closed?0:blink(t,seed+1);for(const s of[-1,1])eye(c,s*.32,-.02,.25*Math.min(wide,1.25),.31*wide,{look,open:op,pup:wide<1.1?.5:.34,lid,lidc:P[1],iris:'#24123f'})
  if(who==='D'){for(const s of[-1,1]){ell(c,s*.33,-.02,.34);stroke(c,'#3a1a2a',.07)}line(c,-.03,-.02,.03,-.02);stroke(c,'#3a1a2a',.07)}
  if(who==='K'){c.beginPath();c.moveTo(-.62,-.62);c.bezierCurveTo(-.5,-1.12,.5,-1.12,.62,-.62);c.closePath();fill(c,'#2f8fff');rr(c,.1,-.7,.95,.13,.06);fill(c,'#1d63c9');ell(c,0,-1,.08,.07);fill(c,'#1d63c9')}
  if(shades){for(const s of[-1,1]){rr(c,s*.36-.3,-.2,.6,.36,.1);fill(c,'#1a1030')}c.beginPath();c.rect(-.2,-.17,.4,.09);fill(c,'#1a1030')}
  if(brow)for(const s of[-1,1]){line(c,s*.18,-.46+.12*brow,s*.56,-.46-.12*brow);stroke(c,who==='K'?'#8a4a10':P[2],.1)}
  mouth(c,0,.5,.46,open,smile,{lip:'#4a1c10'})},{sx:r*sx,sy:r*sy,r:rot})}
export const rock=(c,x,y,r,seed=0,cols=['#a77be8','#6d43b8','#3f2380'])=>{c.beginPath();for(let i=0;i<9;i++){const h=i/9*TAU,k=r*(.8+.3*rnd(i,seed));c.lineTo(x+Math.cos(h)*k,y+Math.sin(h)*k)}c.closePath();c.fillStyle=rad(c,x-r*.3,y-r*.4,r*1.6,...cols);c.fill();ell(c,x-r*.3,y-r*.4,r*.24,r*.12,-.5);fill(c,'#fff',.25)}
export const tube=(c,x,y,w,h,cols=['#1c6f90','#54cfe0','#c9fbf7','#4fc4d8','#175a7c'])=>{c.fillStyle=lin(c,x-w/2,0,x+w/2,0,...cols);c.fillRect(x-w/2,y,w,h)}
export const sticker=(c,s,x,y,size,{col='#fff',ol='#2a1650',sc=1,r=0,max=880}={})=>text(c,s,x,y,size,{col,ol,olw:size*.28,sc,r,max})
