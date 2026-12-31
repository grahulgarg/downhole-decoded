// Style demo, also a test that both kits draw. node render.mjs demo stills 0.5 1.5
import * as K from 'kit'; import * as N from 'toon'; import * as D3 from 'diorama'
let D,fire,lake
export async function init(){D=D3.stage({sky:'#f4c79c'});D.add(D3.ground(6,3.4,[[.5,'#7fae57'],[1.2,'#c98d4f'],[1,'#9c5a34'],[.8,'#e9e2d2'],[1,'#6e3b2a'],[.9,'#3a2320']]));lake=D3.water(2.3,3.42,.42);lake.position.set(-1.6,-.05,.03);D.add(lake);const r=D3.rig();r.position.set(-1.6,.2,0);r.scale.setScalar(.75);D.add(r);const d=D3.derrick();d.position.set(1.5,0,.6);D.add(d)
 D.add(D3.pipe([[1.5,0,1.72],[1.5,-2,1.72],[1.2,-3.3,1.72],[-.6,-3.6,1.72]],.07,'#1b1b22'));fire=D3.puffs(14,D3.glowM('#ff7a1f',1.6),.28);fire.position.set(1.5,2.4,.6);D.add(fire)}
export const scenes=[{from:0,to:1,draw(c,t){D.frame(c,t,()=>{fire.userData.rise(t,1.6,.5,.9);D.look([6.5*Math.sin(.5+t*.3),3.2,13],[0,-1.4,0],34)});const[x,y]=D.to2d([-.6,-3.6,1.72]);K.at(c,x,y,c=>{K.ell(c,0,0,26);K.stroke(c,'#fff',8)})}},
 {from:1,to:3,draw(c,t){N.bg(c,'#5b2a9c','#ff6f91','#ffc75f');N.rays(c,540,900,t,'#fff');N.motes(c,t);N.rock(c,150,1250,150,3);N.tube(c,540,-100,120,700);N.drop(c,360,1000,190,t,{open:.8,look:[.8,0],arms:[[-1.4,-.4],[1.4,-.5]]});N.drop(c,770,1040,165,t,{who:'D',look:[-.8,0],smile:-.1});N.sticker(c,'KEVIN IS BACK',540,420,120)}}]
export const captions=false; export const cover=c=>scenes[1].draw(c,1.5)
