// Style "poster": 1920s-60s printed propaganda poster. Three inks on cream paper, hard diagonals, halftone dots, slightly misprinted.
import {W,H,TAU,PI,cl,lerp,rnd,ell,rr,poly,line,fill,stroke,text,at,lin,rad,eye,mouth,blink,limb,tw,back,kick} from 'kit'
export const P={cream:'#f3e4c3',red:'#d8281c',dark:'#15110f',gold:'#f5a81c',deep:'#8e1410',teal:'#1f6f6b',ash:'#cbb98f',ink:'#2a211c'}
let PAPER,DOTS
export function init(){PAPER=new OffscreenCanvas(W,H);let g=PAPER.getContext('2d');const d=g.createImageData(W,H);for(let i=0;i<d.data.length;i+=4){const v=Math.random();const k=v>.985?70:v<.012?0:128+(Math.random()-.5)*46;d.data[i]=d.data[i+1]=d.data[i+2]=k;d.data[i+3]=v>.985||v<.012?70:26}g.putImageData(d,0,0)
 DOTS=new OffscreenCanvas(18,18);g=DOTS.getContext('2d');g.fillStyle='#000';for(const[x,y]of[[4.5,4.5],[13.5,13.5]]){g.beginPath();g.arc(x,y,3.1,0,TAU);g.fill()}}
export const paper=(c,col=P.cream)=>{c.fillStyle=col;c.fillRect(-400,-400,W+800,H+800)}
export const rays=(c,x,y,t,col,{n=16,a=1,sp=.12}={})=>{c.beginPath();for(let i=0;i<n;i++){const h=i/n*TAU+t*sp;c.moveTo(x,y);c.lineTo(x+2600*Math.cos(h),y+2600*Math.sin(h));c.lineTo(x+2600*Math.cos(h+PI/n),y+2600*Math.sin(h+PI/n));c.closePath()}fill(c,col,a)}
export const tone=(c,a=.25)=>{const o=c.globalAlpha;c.globalAlpha=o*a;c.fillStyle=c.createPattern(DOTS,'repeat');c.fill();c.globalAlpha=o}   // halftone inside the current path
export const grain=(c,t)=>{c.save();c.setTransform(1,0,0,1,0,0);c.globalCompositeOperation='overlay';const k=Math.floor(t*12);c.drawImage(PAPER,-((k*37)%60),-((k*53)%60),W+60,H+60);c.globalCompositeOperation='multiply';c.fillStyle=rad(c,540,900,1500,[.55,'rgba(120,80,30,0)'],[1,'rgba(80,40,10,.38)']);c.fillRect(0,0,W,H);c.restore()}
// block title: printed twice, a little out of register
export const title=(c,s,x,y,size,{col=P.cream,bg=P.red,r=-.05,sc=1,pad=26,max=900,shadow=P.dark}={})=>{if(sc<=0)return;at(c,x,y,c=>{c.font=`${size}px Impact`;c.letterSpacing='2px';let w=c.measureText(s).width,k=Math.min(1,max/(w+pad*2));c.scale(k,k);const h=size*1.12;if(bg){c.beginPath();c.rect(-w/2-pad+12,-h/2+12,w+pad*2,h);fill(c,shadow);c.beginPath();c.rect(-w/2-pad,-h/2,w+pad*2,h);fill(c,bg)}text(c,s,5,size*.05+4,size,{font:'Impact',col:P.dark,a:bg?.35:.9,sp:2});text(c,s,0,size*.05,size,{font:'Impact',col,sp:2})},{r,s:sc})}
export const stampt=(c,s,x,y,size,k,{col=P.red,r=-.16}={})=>{if(k<=0)return;at(c,x,y,c=>{c.font=`${size}px Impact`;const w=c.measureText(s).width;rr(c,-w/2-30,-size*.68,w+60,size*1.36,12);stroke(c,col,12);text(c,s,0,size*.05,size,{font:'Impact',col})},{r,s:lerp(2.6,1,cl(k)),a:cl(k*2)})}
// ---- the cast for this style
export function flame(c,x,y,s,t,{look=[0,0],open=0,smile=.6,wide=1,lid=.3,arms=null,hat=0,crown=0,shades=false,cold=0,lean=0,seed=0,brow=0}={}){at(c,x,y,c=>{
  const tongues=(k,col,ph,tn)=>{c.beginPath();c.moveTo(-190*k,150);const T=[[-215,-60,-.5],[-120,-210,.2],[-10,-390,0],[110,-240,-.2],[205,-80,.5]];c.bezierCurveTo(-270*k,60,-250*k,-20,(-200+18*Math.sin(t*9+ph))*k,-150*k);T.forEach(([a,b],i)=>{const n=T[i+1],px=(a+lean*(-b)*.25+26*Math.sin(t*(7+i)+ph+i))*k,py=(b+30*Math.sin(t*(9+i*1.3)+ph+i*2))*k;if(i)c.quadraticCurveTo(px-46*k,py+150*k,px,py);if(n)c.quadraticCurveTo(px+16*k,py+120*k,(a+n[0])/2*k+lean*30,(Math.max(b,n[1])+95)*k)});c.bezierCurveTo(260*k,-20,260*k,80,190*k,150);c.quadraticCurveTo(0,235*k,-190*k,150);c.closePath();fill(c,col);if(tn)tone(c,tn)}
  const C=cold;tongues(1.13,P.dark,.3);tongues(1.04,C>.5?P.teal:P.red,0,.16);tongues(.72,C>.5?'#8fc7bd':P.gold,1.3);
  if(arms)arms.forEach(([ax,ay],i)=>{const q=i?1:-1;limb(c,q*165,60,ax,ay,34,P.dark,q*24);limb(c,q*165,60,ax,ay,18,P.red,q*24,true)})
  const op=blink(t,seed+.4);for(const q of[-1,1]){ell(c,q*66,10,50*Math.min(wide,1.2)+8,60*wide*op+8);fill(c,P.dark);eye(c,q*66,10,50*Math.min(wide,1.2),60*wide,{look,open:op,lid:wide>1.05?0:lid,lidc:P.red,pup:wide>1.05?.32:.5});for(let k=0;k<3;k++){const h=-.5+.42*k;line(c,q*(66+44*Math.cos(h)),-(48*wide)*op*Math.abs(Math.cos(h-.2))+8,q*(66+44*Math.cos(h)+20),-(48*wide)*op*Math.abs(Math.cos(h-.2))-12+k*3);stroke(c,P.dark,8)}
   line(c,q*28,-78*wide+brow*22,q*112,-86*wide-brow*16);stroke(c,P.dark,14)}
  if(shades){for(const q of[-1,1]){rr(c,q*66-60,-34,120,76,16);fill(c,P.dark)}c.beginPath();c.rect(-30,-26,60,14);fill(c,P.dark);line(c,-105,-14,-70,-24);stroke(c,'#fff',8,.6)}
  mouth(c,0,112,96,open,smile)
  if(hat)at(c,30,-250,c=>{poly(c,-80,90,80,90,0,-120);fill(c,P.teal);tone(c,.3);line(c,-52,30,40,60);stroke(c,P.gold,16);line(c,-25,-40,18,-10);stroke(c,P.gold,14);ell(c,0,-124,24);fill(c,P.cream)},{r:.14,s:hat})
  if(crown)at(c,0,-255,c=>{poly(c,-120,70,-140,-50,-70,10,0,-90,70,10,140,-50,120,70);fill(c,P.dark);poly(c,-104,58,-120,-24,-66,28,0,-62,66,28,120,-24,104,58);fill(c,P.gold)},{s:crown,r:-.05})
 },{s})}
export function bomb(c,x,y,s,t,{r=0,face=false,shades=false,look=[0,0],bow=0,ice=0,open=0,lid=0}={}){at(c,x,y,c=>{
  for(const q of[-1,1]){poly(c,q*30,-210,q*120,-300,q*120,-180,q*50,-110);fill(c,P.dark)}c.beginPath();c.rect(-34,-300,68,110);fill(c,P.dark)
  c.beginPath();c.moveTo(-58,-200);c.bezierCurveTo(-150,-110,-140,120,0,230);c.bezierCurveTo(140,120,150,-110,58,-200);c.closePath();fill(c,P.dark);c.save();c.clip();ell(c,-60,0,46,190,.1);fill(c,'#5a4a3e');c.beginPath();c.rect(-170,96,340,34);fill(c,P.gold);c.restore()
  if(!face)at(c,0,-10,c=>{ell(c,0,0,64);fill(c,P.gold);for(let i=0;i<3;i++){c.beginPath();c.moveTo(0,0);c.arc(0,0,54,i*TAU/3-PI/2-.52,i*TAU/3-PI/2+.52);c.closePath();fill(c,P.dark)}ell(c,0,0,15);fill(c,P.gold);ell(c,0,0,10);fill(c,P.dark)})
  else{for(const q of[-1,1])eye(c,q*44,-20,32,38,{look,open:blink(t,2),lid,lidc:'#5a4a3e'});mouth(c,0,52,54,open,.8,{lip:P.cream});if(shades){for(const q of[-1,1]){rr(c,q*44-42,-46,84,52,12);fill(c,P.gold)}c.beginPath();c.rect(-14,-40,28,10);fill(c,P.gold)}}
  if(bow)at(c,0,-205,c=>{for(const q of[-1,1]){c.beginPath();c.moveTo(0,0);c.bezierCurveTo(q*50,-90,q*150,-60,q*120,10);c.bezierCurveTo(q*110,60,q*40,40,0,0);fill(c,P.red);tone(c,.25)}ell(c,0,0,24);fill(c,P.deep)},{s:bow})
 },{s,r})}
// people: 'boss' has a big flat cap and heavy brows, 'worker' a helmet
export function person(c,x,y,s,t,{kind='worker',open=0,look=[0,0],smile=.2,wide=1,arms=[[-190,170],[190,170]],lean=0,skin='#e9b98c',brow=0,seed=0,sweat=0}={}){at(c,x,y,c=>{const boss=kind==='boss',coat=boss?P.dark:P.teal
  c.beginPath();c.moveTo(-170,420);c.lineTo(-150,170);c.quadraticCurveTo(-130,95,0,95);c.quadraticCurveTo(130,95,150,170);c.lineTo(170,420);c.closePath();fill(c,coat);tone(c,.2)
  if(boss){poly(c,-46,95,0,190,46,95);fill(c,P.cream);poly(c,-12,130,12,130,18,240,0,265,-18,240);fill(c,P.red);for(let i=0;i<6;i++){c.beginPath();c.rect(-130+i%3*32,190+(i/3|0)*26,26,18);fill(c,[P.red,P.gold,P.cream][i%3])}}else{for(const q of[-1,1]){c.beginPath();c.rect(q*80-16,100,32,320);fill(c,P.gold)}}
  arms.forEach(([ax,ay],i)=>{const q=i?1:-1;limb(c,q*140,190,ax,ay,52,coat,q*20,false);ell(c,ax,ay,34);fill(c,skin)})
  c.save();c.translate(lean*20,0);c.rotate(lean*.12);rr(c,-105,-115,210,235,boss?70:95);fill(c,skin);ell(c,40,60,80,60);c.save();c.clip();tone(c,.16);c.restore()
  for(const q of[-1,1]){eye(c,q*46,-6,30*Math.min(wide,1.25),34*wide,{look,open:blink(t,seed+1),pup:wide>1.1?.3:.5,lid:boss?.35:0,lidc:skin});line(c,q*16,-54-brow*14*(q>0?1:1)+(boss?12:0),q*80,-62+(boss?-4:0)-brow*22);stroke(c,P.dark,boss?22:12)}
  ell(c,0,24,20,16);fill(c,'#d9966b');if(boss){c.beginPath();c.moveTo(-60,52);c.quadraticCurveTo(0,30,60,52);c.quadraticCurveTo(0,66,-60,52);fill(c,P.dark)}mouth(c,0,78,64,open,smile)
  if(boss){ell(c,0,-128,150,44);fill(c,P.dark);c.beginPath();c.moveTo(-160,-140);c.quadraticCurveTo(0,-270,160,-140);c.quadraticCurveTo(0,-110,-160,-140);fill(c,P.deep);tone(c,.25);ell(c,0,-158,22);fill(c,P.gold);c.beginPath();c.moveTo(-96,-112);c.quadraticCurveTo(0,-72,96,-112);c.quadraticCurveTo(0,-100,-96,-112);fill(c,P.dark)}
  else{c.beginPath();c.moveTo(-122,-84);c.bezierCurveTo(-120,-230,120,-230,122,-84);c.closePath();fill(c,P.gold);tone(c,.18);rr(c,-146,-98,292,26,12);fill(c,P.gold);c.beginPath();c.rect(-14,-190,28,96);fill(c,P.dark,.25)}
  if(sweat)for(let i=0;i<3;i++){const p=(t*1.3+i/3)%1;ell(c,128+i*14,-40+130*p,8,13);fill(c,'#8fd0e6',1-p)}
  c.restore()},{s})}
export const derrick=(c,x,y,s,col=P.dark)=>at(c,x,y,c=>{poly(c,-90,0,-26,-420,26,-420,90,0,66,0,14,-396,-14,-396,-66,0);fill(c,col);for(let i=0;i<5;i++){const a=i/5,b=(i+1)/5,wa=78-58*a,wb=78-58*b;line(c,-wa,-410*a,wb,-410*b);stroke(c,col,9);line(c,wa,-410*a,-wb,-410*b);stroke(c,col,9)}c.beginPath();c.rect(-40,-446,80,26);fill(c,col)},{s})
