from art import *
import json, cv2, sys, os, subprocess, soundfile as sf
cv2.setNumThreads(1); FPS=30
J=json.load(open('voice.json')); LN={l['id']:l for l in J['lines']}; DUR=round(J['dur']*FPS)/FPS
A=lambda i:LN[i]['t0']; Z=lambda i:LN[i]['t1']
def wt(i,w,n=0): return [q for q in LN[i]['words'] if w.lower() in q[0].lower()][n][1]
_v,_sr=sf.read('voice.wav'); _n=_sr//FPS; ENV=np.array([np.sqrt((_v[i*_n:(i+1)*_n]**2).mean()) if i*_n<len(_v) else 0 for i in range(int(DUR*FPS)+4)])
def mo(i,t):
    if not(A(i)-.03<t<Z(i)+.03): return 0
    k=t*FPS; j=int(k); v=ENV[min(j,len(ENV)-1)]*(1-k+j)+ENV[min(j+1,len(ENV)-1)]*(k-j); return cl(v*5.2)
def spk(t,*ids): return max(mo(i,t) for i in ids)
BOOM=A('e0')+.95
def push(c,z,x=540,y=760): c.translate(x,y); c.scale(z,z); c.translate(-x,-y)
# --------------------------------------------------------------- scenes
def stage(c,t,L=0):
    bg(c,'#1b0f4a','#4a1d8c','#b0307f','#ff7a59'); rays(c,540,300,t,'#ff9ad0',.10); 
    lin(c,0,100,0,1200,['#fff3c0','#fff3c0'],.0); g=cairo.LinearGradient(0,0,0,1250); g.add_color_stop_rgba(0,1,.95,.75,.42); g.add_color_stop_rgba(1,1,.95,.75,.05); c.set_source(g); c.move_to(470,-20); c.line_to(610,-20); c.line_to(930,1240); c.line_to(150,1240); c.close_path(); c.fill()
    ell(c,540,1235,430,74); rgba(c,'#2a1060'); c.fill(); ell(c,540,1212,430,74); lin(c,110,0,970,0,['#7a3fd0','#c98bff','#7a3fd0']); c.fill(); ell(c,540,1212,330,50); rgba(c,'#ffffff',.18); c.fill()
def s_hook(c,t):
    stage(c,t); a2=A('a2'); a3=A('a3'); sh=wt('a2','shoot'); sq=.012*math.sin(t*5)
    # dramatic three-step punch in on "WHAT"
    w=wt('a3','what'); z=1+.10*(t>a3)+.28*(t>w)+.22*(t>w+.16)+.2*(t>w+.32); push(c,z+.02*cl(t/3.5),540,560)
    for i in range(16):                                     # money rain while "millions" is said
        p=((t+1.1)*.42+rnd(i,2))%1; x=80+920*rnd(i,1); y=-80+1500*p; f=math.cos(t*4+i)
        if t<a2+.6:
            c.save(); c.translate(x,y); c.rotate(.5*math.sin(t*2+i)); c.scale(max(abs(f),.15),1); rr(c,-52,-28,104,56,9); rgba(c,'#4fd08a' if f>0 else '#2fa56a'); c.fill(); ell(c,0,0,18,18); rgba(c,'#d8ffe6'); c.fill(); txt(c,'$',0,0,28,'#2fa56a'); c.restore()
    glow(c,540,700,560,'#7af0ff',.35); y0=430
    c.save(); c.translate(540,1210); c.scale(1-sq,1+sq); c.translate(-540,-1210)
    tube(c,540,y0,250,780); scared=t>sh-.05
    pface(c,540,y0+265,1.12,t,(0,0) if t<a2 else ((.9,.2) if t<a3 else (0,0)),spk(t,'a3'),.75 if t<sh else -1,1 if t<sh else 1.3,sweat=1 if scared else 0,tiara=True); c.restore()
    for i in range(7):
        p=(t*.7+rnd(i,9))%1; k=math.sin(p*math.pi); x=540+(rnd(i,5)-.5)*460; y=480+640*rnd(i,6)
        if t<sh: rgba(c,'#ffffff',k); c.move_to(x,y-26*k); c.curve_to(x+3,y-3,x+3,y-3,x+26*k,y); c.curve_to(x+3,y+3,x+3,y+3,x,y+26*k); c.curve_to(x-3,y+3,x-3,y+3,x-26*k,y); c.curve_to(x-3,y-3,x-3,y-3,x,y-26*k); c.fill()
    # target
    x,y=540+(1-ss(t,sh-.3,sh))*170*math.sin(t*2.3+.6),900+(1-ss(t,sh-.3,sh))*150*math.sin(t*3.1+1); k=1+.35*(1-ss(t,sh-.2,sh+.1)); 
    glow(c,x,y,90,'#ff2040',.7); rgba(c,'#ff2040'); c.set_line_width(9); c.arc(x,y,62*k,0,7); c.stroke()
    for th in range(4): q=th*math.pi/2; c.move_to(x+40*k*math.cos(q),y+40*k*math.sin(q)); c.line_to(x+96*k*math.cos(q),y+96*k*math.sin(q)); c.stroke()
    ell(c,x,y,10,10); c.fill()
    if sh-.25<t: gx=1180-330*back(t,sh-.25,sh+.15); c.save(); c.translate(gx,980); c.rotate(-1.35); gun(c,0,0,.62,t,wire=False,arms=False); c.restore()
def s_why(c,t):
    u=t-A('b0'); bg(c,'#ff9d2e','#ff5a4f','#b0267f'); rays(c,540,820,t*2,'#ffffff',.16)
    k=back(t,A('b0')-.05,A('b0')+.28); txt(c,'ON',540,360,170,'#ffffff',ol='#3a0f52',olw=40,sc=k,rot=-.07); txt(c,'PURPOSE.',540,530,158,'#ffe23d',ol='#3a0f52',olw=40,sc=k,rot=-.05)
    c.save(); c.translate(540,1960-1080*back(t,A('b0'),A('b0')+.4,1.2)); tube(c,0,-140,270,1400); pface(c,0,130,1.25,t,(0,-1) if u<.8 else (.7,.1),0,-1,1.0,lid=.42); c.restore()
def s_lake(c,t):
    n=wt('b1','not'); x_=t>n+.0 and t>=wt('b1','lake')+.35; bg(c,'#1a0d45','#43207f','#7a2f8f'); motes(c,t,'#ffc9f0'); 
    for i in range(9): x=60+120*i; h=120+150*rnd(i,3); c.move_to(x-70,180); c.line_to(x,180+h); c.line_to(x+70,180); c.close_path(); rgba(c,'#120834'); c.fill()
    c.rectangle(0,0,W,184); c.fill(); glow(c,540,700,520,'#ffb84a',.4)
    for j,(yy,k) in enumerate(((900,'#ff9f2e'),(960,'#f27a1e'),(1050,'#c9521a'))):
        c.move_to(0,H)
        for x in range(0,W+41,40): c.line_to(x,yy+14*math.sin(x/110+t*(1.6+.4*j)+j*2))
        c.line_to(W,H); c.close_path(); rgba(c,k); c.fill()
        if j==0:
            bx,by=540+40*math.sin(t*.9),880+14*math.sin(t*1.9); r=.06*math.sin(t*1.9)
            c.save(); c.translate(bx,by); c.rotate(r); rgba(c,'#ff5f9e'); ell(c,0,70,260,70); c.fill(); rgba(c,'#ffffff')
            for q in range(-2,3): ell(c,q*100,72,24,64); c.fill()
            rgba(c,'#ff8fbe'); ell(c,0,48,190,40); c.fill(); drop(c,0,-20,120,t,0,smile=.9,shades=True,arms=((-1.35,-.35),(1.4,-.2)),rot=-.12)
            rgba(c,'#eafcff'); c.move_to(150,-90); c.line_to(214,-90); c.line_to(190,-8); c.line_to(172,-8); c.close_path(); c.fill(); rgba(c,'#ff4f6a'); c.rectangle(158,-66,48,40); c.fill(); rgba(c,'#ffd21f'); c.arc(200,-96,34,math.pi,0); c.fill(); c.restore()
    k=back(t,A('b1')-.05,A('b1')+.3); rr(c,150,250,780,104,30); rgba(c,'#ffffff'); c.fill(); txt(c,'WHAT PEOPLE IMAGINE',540,302,50,'#4a1d8c',sc=k)
    if x_:
        q=wt('b1','lake')+.35; k=1+1.6*(1-out(t,q,q+.14)); c.save(); c.translate(540,770); c.scale(k,k); c.rotate(-.06); c.set_line_width(80); c.set_line_cap(1)
        for lw,col in((104,'#3a0820'),(72,'#ff2f4f')):
            c.set_line_width(lw); rgba(c,col); c.move_to(-250,-250); c.line_to(250,250); c.move_to(250,-250); c.line_to(-250,250); c.stroke()
        c.restore()
STN=[(540,470,175,1),(545,1085,178,2),(190,640,165,3),(890,650,165,4),(215,985,160,5),(880,985,158,6),(210,330,140,7),(880,330,145,8),(20,820,100,9),(1065,820,100,10),(200,1310,165,11),(890,1310,165,12),(545,1430,165,13),(210,1640,165,14),(880,1640,165,15),(540,1780,170,16),(10,480,90,17),(1075,480,90,18),(10,1150,95,19),(1075,1150,95,20)]
SM=[(368,482,50,1,5),(712,480,50,2,6),(362,985,52,0,7),(722,988,52,1,8),(372,1210,50,2,9),(715,1205,50,0,10),(370,1530,55,1,11),(712,1530,55,2,12),(70,700,42,0,13),(1010,690,42,1,14),(372,305,44,0,16),(716,305,44,1,17)]
def s_rock(c,t):
    bg(c,'#7a3410','#c9641a','#7a3410'); k3=A('b3'); k4=A('b4'); sway=10*math.sin(t*2.4)
    z=1+.05*ss(t,A('b2'),k3)+.62*out(t,k3-.05,k3+.18); fx=470 if t<k4 else 600; push(c,z,540+(fx-540)*ss(t,k3,k3+.1) if t<k4 else 470+130*ss(t,k4,k4+.12),790)
    for x,y,r,s in STN: rock(c,x+sway*.4*math.sin(s),y,r,s)
    for x,y,r,w,s in SM: drop(c,x+sway,y,r,t,w,look=(math.sin(t*1.5+s),.2),smile=-.5,brow=-1,sx=.82+.05*math.sin(t*5+s),sy=1.12,seed=s,m=.25*(math.sin(t*3+s)>.8))
    # grab handles, as on a metro
    for x in(445,640):
        q=.12*math.sin(t*2.4+.4); c.save(); c.translate(x,610); c.rotate(q); rgba(c,'#ffe95c'); c.set_line_width(11); c.move_to(0,-10); c.line_to(0,44); c.stroke(); c.set_line_width(13); rr(c,-30,44,60,46,16); c.stroke(); c.restore()
    p=spk(t,'b3'); ow=ss(t,k3,k3+.1)*(1-ss(t,k4,k4+.3))
    drop(c,628+sway,800,100,t,'D',look=(-.7,.1),m=spk(t,'b4'),smile=-.15,lid=.42,sx=.86,sy=1.08,rot=.10,arms=((-1.35,.35),(.3,-1.15)),seed=3)
    drop(c,452+sway-8*ow*math.sin(t*50),806,100,t,'K',look=(.7,.1),m=p,smile=-.5,wide=1+.3*ow,brow=-1,sx=.86,sy=1.08,rot=-.12,arms=((-.35,-1.15),(1.0,.95)),seed=1)
    c.identity_matrix()
    a=ss(t,A('b2')-.05,A('b2')+.2)*(1-ss(t,k3-.1,k3+.05)); 
    if a>0: rr(c,120,232,840,112,18); rgba(c,'#160a2e',a); c.fill(); g9=t>wt('b2','metro')-.1; txt(c,'ROCK LINE   9:00 AM   FULL' if g9 else 'REALITY',540,288,50 if g9 else 70,'#ffb52e',a=a)
def s_drill(c,t):
    a,b=A('c1'),A('c2'); p=ss(t,a-.1,b-.05)**.9; D=4200*p; push(c,1)
    lay=[(-900,'#7fd4ff'),(0,'#6fae4a'),(70,'#9a5a3a'),(900,'#7a3f7a'),(1900,'#4d3a9a'),(2900,'#33307f'),(3900,'#23205f'),(6000,'#160f40')]
    oy=640-D
    for i in range(len(lay)-1):
        y0,y1=oy+lay[i][0],oy+lay[i+1][0]
        if y1<0 or y0>H: continue
        c.move_to(0,y1+80); 
        for x in range(0,W+61,60): c.line_to(x,y0+(16*math.sin(x/140+i*2) if i>1 else 0))
        c.line_to(W+60,y1+80); c.close_path(); rgba(c,lay[i][1]); c.fill()
        if i>1:
            for k in range(26): x,y=W*rnd(k,i),y0+40+(y1-y0-60)*rnd(k,i+20); ell(c,x,y,10+26*rnd(k,3),7+15*rnd(k,4),rnd(k,5)*3); rgba(c,'#ffffff' if k%2 else '#000000',.09); c.fill()
    by=640+60*math.sin(a) ; by=690
    rgba(c,'#120834',.75); c.rectangle(455,oy,170,max(0,by-oy)); c.fill()
    lin(c,505,0,575,0,['#5c5680','#e8e4ff','#5c5680']); c.rectangle(505,-10,70,by); c.fill()
    # things met on the way down
    def at(d): return oy+d
    y=700+(at(1500)-700)*.42      # a worm
    if -200<y<H+200:
        c.set_line_cap(1); rgba(c,'#ff8fa8'); c.set_line_width(58); c.move_to(60,y+80); c.curve_to(130,y-40,190,y+110,280,y); c.stroke(); eye(c,268,y-14,15,18,(1,0)); eye(c,300,y-14,15,18,(1,0)); mouth(c,286,y+14,20,.2)
        bubble(c,'Sir, this is my house.',330,y-130,42,tail=(-20,70))
    y=at(2550)      # fossil
    if -200<y<H+200:
        rgba(c,'#fff0d0'); ell(c,800,y,80,54); c.fill(); rr(c,840,y+4,120,50,20); c.fill(); rgba(c,'#33307f'); ell(c,800,y-8,17,19); c.fill()
        for q in range(4): c.move_to(866+q*22,y+54); c.line_to(876+q*22,y+30); c.line_to(886+q*22,y+54); c.close_path(); c.fill()
        rgba(c,'#fff0d0'); c.set_line_width(14)
        for q in range(4): c.new_sub_path(); c.arc(770-q*34,y+70,46,1.2+.1*q,2.9); c.stroke()
        pass
    s=t*16; glow(c,540,by+70,230,'#ffb52e',.7); lin(c,430,0,650,0,['#7a4a10','#ffd98a','#8a5414']); c.move_to(450,by-50); c.line_to(630,by-50); c.line_to(660,by+30); c.line_to(420,by+30); c.close_path(); c.fill()
    for q in range(3): x=540+72*math.sin(s*.5+q*2.09); ell(c,x,by+52,56,50); rad(c,x,by+52,58,[(0,'#fff0c0',1),(1,'#b06a18',1)],-15,-15); c.fill()
    for q in range(-2,3):
        for w in range(4): ang=s*.8+w*1.57; ell(c,540+q*36,by+52+36*math.sin(ang),7,7); rgba(c,'#6a3a0a'); c.fill()
    for i in range(18): u=(t*2.6+rnd(i))%1; q=-1 if i%2 else 1; ell(c,540+q*(80+190*u),by+80-150*u+260*u*u,13*(1-u)+3,11*(1-u)+3); rgba(c,'#d9a36a',1-u); c.fill()
    d=int(2000*cl(D/4200)); rr(c,300,1010,480,130,28); rgba(c,'#160a2e',.88); c.fill(); txt(c,f'{d:,} m',540,1075,88,'#7af0ff')
def wall(c,t,cem=1):
    for x,y,r,s in((95,360,150,31),(330,520,140,32),(80,700,150,33),(320,860,125,34),(90,1060,155,35),(330,1200,140,36),(90,1400,155,37),(330,1540,140,38),(90,1740,155,39),(330,230,110,40),(330,1840,130,41),(1060,400,120,42),(1070,700,130,43),(1060,1000,120,44),(1070,1300,130,45),(1060,1600,120,46),(1070,130,120,47),(110,80,130,48)): rock(c,x,y,r,s)
def s_seal(c,t):
    a=A('c2'); st=wt('c2','steel'); ce=wt('c2','cement'); no=A('c4'); hi=A('c3'); bg(c,'#7a3410','#c9641a','#7a3410')
    z=1+.0*t; push(c,1+.12*out(t,no,no+.12),760,650); wall(c,t)
    rgba(c,'#1a0d45'); c.rectangle(455,0,545,H); c.fill()
    lev=H*(1-ss(t,ce-.1,ce+.9))
    for x0,w in((455,125),(900,100)):
        c.save(); c.rectangle(x0,0,w,H); c.clip(); lin(c,x0,0,x0+w,0,['#c9c3dd','#a59dc0']); c.move_to(x0,H)
        c.line_to(x0,lev); c.curve_to(x0+w*.3,lev-26*math.sin(t*9),x0+w*.6,lev+26*math.sin(t*9),x0+w,lev); c.line_to(x0+w,H); c.close_path(); c.fill()
        for i in range(60): ell(c,x0+w*rnd(i,x0),H*rnd(i,3),4+5*rnd(i,4),4+4*rnd(i,4)); rgba(c,'#8078a0',.6 if H*rnd(i,3)>lev+20 else 0); c.fill()
        if ce-.1<t<ce+.85: rgba(c,'#b8b0d0'); c.rectangle(x0+w*.3,0,w*.4,lev+10); c.fill()
        c.restore()
    y=-1900*(1-back(t,st-.25,st+.12,1.1)); c.save(); c.translate(0,y); tube(c,740,-60,320,2200); c.restore()
    look=(0,.1) if t<hi else (-1,.1); m=spk(t,'c4'); pface(c,740,y+560,1.35,t,look,m,.7 if t<hi else -1,1,lid=.0 if t<hi else .4)
    if t>no: k=back(t,no,no+.22); c.save(); c.translate(740,960); c.scale(k,k); c.rotate(.05*math.sin(t*8)*math.exp(-(t-no)*3)); rr(c,-140,-62,280,124,20); rgba(c,'#ff2f4f'); c.fill(); rr(c,-128,-50,256,100,14); rgba(c,'#ffffff'); c.set_line_width(6); c.stroke(); txt(c,'NOPE',0,0,72); c.restore()
    k=back(t,hi-.5,hi-.1,1.4); kn=12*max(0,math.sin((t-hi)*26))*(hi<t<hi+.5)
    drop(c,-140+450*k,800,95,t,'K',look=(.9,-.3),m=spk(t,'c3'),smile=.9 if t<no+.25 else -.8,brow=0 if t<no+.25 else -1,arms=((-1.1,.7),(1.15+kn/60,-.25)),seed=1)
    drop(c,-210+350*k,1010,88,t,'D',look=(.8,-.4),smile=-.1,lid=.42,seed=3)
def s_straw(c,t):
    a=A('c5'); no=wt('c5','no'); q=Z('c5'); z=1+.06*ss(t,a,q)+.10*ss(t,q+.1,q+1.4); 
    lin(c,0,0,0,720,['#ff8f6b','#ffc27a','#ffe6a8']); c.paint(); glow(c,820,420,300,'#fff6d0',.9); ell(c,820,420,80,80); rgba(c,'#fff6d0'); c.fill(); push(c,z,540,700)
    rgba(c,'#d97a7a',.6); c.move_to(-60,700); c.curve_to(200,520,420,640,600,600); c.curve_to(800,560,960,620,1140,700); c.fill()
    lin(c,0,690,0,H,['#8a4a8a','#4d2f8f','#231a5c']); c.rectangle(-100,690,W+200,H); c.fill(); rgba(c,'#6fbf5a'); c.rectangle(-100,680,W+200,26); c.fill()
    for i in range(26): ell(c,W*rnd(i,3),760+300*rnd(i,4),10+20*rnd(i,5),7+12*rnd(i,6)); rgba(c,'#000000',.12); c.fill()
    # reservoir
    lin(c,0,1010,0,1330,['#e8832a','#a84414']); c.move_to(-100,1330); 
    for x in range(-100,W+141,40): c.line_to(x,1000+10*math.sin(x/90))
    c.line_to(W+100,1330); c.close_path(); c.fill()
    for i in range(16): rock(c,40+i*70,1022+ (i%2)*270,46,50+i)
    pf=.6+.4*math.sin(t*9) if t<q+.3 else .25; person(c,352,452,.74,t,puff=pf,look=(1,.2) if t<q+.35 else (0,0),arms=((-120,150),(140,70)),wide=1 if t<q+.35 else 1.15)
    # the well as a striped straw, closed at the bottom
    def st(w,cols):
        c.set_line_width(w); c.set_line_join(1); c.set_line_cap(0); c.move_to(640,1240); c.line_to(640,480); c.curve_to(640,390,596,384,548,416); c.line_to(436,480)
    st(86,0); rgba(c,'#1c5f80'); c.stroke(); st(72,0); rgba(c,'#dffcff'); c.stroke(); c.set_dash([34,34],0); st(72,0); rgba(c,'#ff5f7a'); c.stroke(); c.set_dash([])
    rr(c,586,1214,108,44,12); rgba(c,'#1c5f80'); c.fill()
    for i,(x,y,w) in enumerate(((200,1165,'K'),(380,1180,0),(860,1170,'D'),(1000,1180,1),(505,1175,2),(765,1185,0))): drop(c,x,y,56,t,w,look=((640-x)/400,-.4),smile=-.7 if w!='D' else -.1,brow=-1 if w!='D' else 0,lid=.4 if w=='D' else 0,seed=i)
    k=back(t,no,no+.25); 
    if t>no: bubble(c,'0 drops',820,560,58,tail=(-90,70),sc=k)
    if t>q+.1:                                         # tumbleweed in the silence
        u=(t-q-.1)/1.5; x=1200-1400*u; y=640-60*abs(math.sin(u*9)); c.save(); c.translate(x,y); c.rotate(-u*14); rgba(c,'#8a5a2a'); c.set_line_width(6)
        for i in range(9): ell(c,8*math.cos(i),8*math.sin(i),46-3*i,30+2*i,i*.7); c.stroke()
        c.restore()
def s_gun(c,t):
    a=A('d1'); g=wt('d1','gun'); d2=A('d2'); bg(c,'#14062e','#5a0f6a','#e0246a','#ff8a3c'); rays(c,540,760,t*2.2,'#ffe27a',.16); 
    for q in(-1,1): ang=q*.35+.25*math.sin(t*2+q); c.save(); c.translate(540+q*420,0); c.rotate(ang*-q*1.0); lin(c,0,0,0,1400,['#fff6c0','#fff6c0'],.14); c.move_to(-20,0); c.line_to(20,0); c.line_to(190,1500); c.line_to(-190,1500); c.close_path(); c.fill(); c.restore()
    z=1+.14*out(t,g,g+.12)+.1*out(t,d2,d2+.12); push(c,z,540,640); glow(c,540,700,620,'#ffb52e',.45)
    y=-560+1220*back(t,a+.1,a+1.1,1.0); sh=1 if t>g+.12 else ss(t,g-.18,g+.12)
    gun(c,540+8*math.sin(t*3),y,1.05,t,shades=sh,m=spk(t,'d2'),smile=.9,flex=back(t,g,g+.3) if t>g else 0,hot=.5+.5*math.sin(t*8))
    for i in range(14): u=(t*.5+rnd(i,7))%1; x=60+960*rnd(i,8); ell(c,x,1330-90*u,90+80*u,46+40*u); rgba(c,'#ffd9f0',.16*(1-u)); c.fill()
    if t>g+.05: 
        k=back(t,g+.05,g+.35); c.save(); c.translate(540,1105); c.scale(k,k); c.rotate(-.03); rr(c,-390,-66,780,132,22); rgba(c,'#160a2e'); c.fill(); txt(c,'JOB: holes.  HOBBIES: holes.',0,0,44,'#ffe23d'); c.restore()
def s_race(c,t):
    a=A('d3'); w=wt('d3','twenty') if any('twenty' in x[0] for x in LN['d3']['words']) else wt('d3','20'); bg(c,'#0f1f5c','#2f3fb0','#7a4fe0'); 
    for i in range(26): y=240+1000*rnd(i,1); L=200+400*rnd(i,2); x=W+400-((t*2600*(.6+rnd(i,3))+rnd(i,4)*2000)%2400); rgba(c,'#ffffff',.10); rr(c,x,y,L,8,4); c.fill()
    for j,(y,k) in enumerate(((560,'#3a49c4'),(920,'#3a49c4'))): rgba(c,k); c.rectangle(0,y-150,W,300); c.fill(); rgba(c,'#ffffff',.5); [ (c.rectangle(((i*180-t*900)%1260)-120,y+138,100,10),c.fill()) for i in range(7)]
    # sound jogs along, the jet does not
    x=250+20*math.sin(t*3); hop=abs(math.sin(t*9))*26
    for r in range(3): c.set_line_width(12); rgba(c,'#7af0ff',.8-.22*r); c.new_sub_path(); c.arc(x+70,560-hop,80+44*r,-.6,.6); c.stroke()
    ell(c,x,560-hop,80,80); rad(c,x,560-hop,90,[(0,'#dffcff',1),(1,'#38b6e0',1)],-25,-25); c.fill(); late=t>w
    for q in(-1,1): eye(c,x+14+q*28,540-hop,21,26*(1.3 if late else 1),(1,.8) if late else (1,0),1,.5)
    mouth(c,x+16,592-hop,36,.7 if late else .1,.6); 
    for q in(-1,1): limb(c,x+q*26,632-hop,x+q*26+40*math.sin(t*9+q*1.6),690,16,'#1c7fa8')
    txt(c,'SOUND',150,440,44,'#bfefff',al='l'); txt(c,'THE JET',150,800,44,'#ffd98a',al='l')
    u=(t-w+.02)/.32
    if u>0:
        hx_=-200+1700*min(u,1); tail=max(-200,hx_-1500); f=1 if u<1 else .45+.55*math.exp(-(u-1)*.9)
        for lw,k,al in((120,'#ff5a1f',.35),(74,'#ff9a2e',.7),(34,'#fff3b0',1)): c.set_line_width(lw*(.75+.25*math.sin(t*60))*f); c.set_line_cap(1); rgba(c,k,al*f); c.move_to(tail if u<1 else -200,930); c.line_to(hx_,930); c.stroke()
    if t>w: k=1+1.4*(1-out(t,w,w+.16)); txt(c,'×20',760,560,230,'#ffe23d',ol='#1a0b38',olw=46,sc=k,rot=-.08)
    if t>wt('d3','speed'): bubble(c,'bro...',440,372,52,tail=(-90,64),sc=back(t,wt('d3','speed'),wt('d3','speed')+.2))
def s_beg(c,t):
    a=A('d4'); u=t-a; push(c,1+.14*cl(u/2.2),540,700); bg(c,'#7a0f3a','#d92a4a','#ff7a3c')
    c.save(); c.move_to(-200,-200); c.line_to(1300,-200); c.line_to(1300,560); c.line_to(-200,860); c.close_path(); c.clip(); lin(c,0,0,0,800,['#1c5f80','#6adbe0']); c.paint(); rays(c,540,420,t,'#ffffff',.10)
    j=5*math.sin(t*60); lin(c,250,0,830,0,STEEL); c.rectangle(250+j,-200,580,1300); c.fill(); pface(c,540+j,440,1.95,t,(0,.9),spk(t,'d4'),-1,1.3,sweat=1,tiara=True,pearls=False); c.restore()
    c.set_line_width(16); rgba(c,'#ffffff'); c.move_to(-200,860); c.line_to(1300,560); c.stroke()
    c.save(); c.move_to(-200,868); c.line_to(1300,568); c.line_to(1300,2200); c.line_to(-200,2200); c.close_path(); c.clip(); bg(c,'#3a0620','#a0123c','#ff5a3c'); rays(c,540,1500,-t,'#ffb52e',.15); gun(c,540,1330,1.75,t,shades=1,smile=1,wire=False,hot=.5+.5*math.sin(t*14),arms=False); c.restore()
def xsec(c,t,r,light=0):
    """gun in the pipe, cement, rock; r = how far the jets have gone, 0..1"""
    bg(c,'#7a3410','#c9641a','#7a3410')
    for i in range(26):
        q=-1 if i%2 else 1; y=60+(i//4)*300+150*((i//2)%2); x=540+q*(430 if (i//2)%2 else 300+30); rock(c,540+q*(505 if (i//2)%2 else 385),y,118,60+i)
    for q in(-1,1):
        lin(c,540+q*170,0,540+q*285,0,['#a59dc0','#cfc9e2']); c.rectangle(min(540+q*170,540+q*285),0,115,H); c.fill()
        for i in range(70): ell(c,540+q*(180+95*rnd(i,2)),H*rnd(i,3),4+5*rnd(i,4),4+4*rnd(i,4)); rgba(c,'#8078a0',.6); c.fill()
    for q in(-1,1): lin(c,540+q*132,0,540+q*176,0,['#175a7c','#a8f4f2','#2b8fa8']); c.rectangle(min(540+q*132,540+q*176),0,44,H); c.fill()
    rgba(c,'#150b3a'); c.rectangle(408,0,264,H); c.fill()
HY=[500,700,900,1100]
def s_boom(c,t):
    u=t-BOOM; e1=A('e1')
    if u<0:
        c.set_source_rgb(.03,.01,.08); c.paint(); v=t-A('e0'); glow(c,540,760,700,'#ff2f4f',.10+.14*cl(v/.9)); push(c,1+.10*cl(v),540,760); gun(c,540,800,1.15,t,smile=1,hot=1,wire=True,arms=False); return
    sh=34*math.exp(-u*2.2); c.translate(sh*math.sin(t*91),sh*math.cos(t*77)); z=1.35-.35*ss(u,.2,2.0); push(c,z,540,800); xsec(c,t,1)
    r=out(u,0,.35) if u<.35 else 1; hot=1-ss(u,.9,2.1)
    for i,y in enumerate(HY):
        for q in(-1,1):
            x1=540+q*(130+560*r); c.move_to(540+q*110,y-24); c.line_to(540+q*290,y-26); c.curve_to(540+q*430,y-46,x1,y-22,x1,y); c.curve_to(x1,y+22,540+q*430,y+46,540+q*290,y+26); c.line_to(540+q*110,y+24); c.close_path(); rgba(c,'#1c0a24'); c.fill()
            if hot>0:
                for lw,k,al in((86,'#ff5a1f',.35),(50,'#ff9a2e',.75),(22,'#fff6c8',1)): c.set_line_width(lw*(.8+.2*math.sin(t*50+i+q))*hot); c.set_line_cap(1); rgba(c,k,al*hot); c.move_to(540+q*70,y); c.line_to(x1,y); c.stroke()
    gun(c,540,800,1.0,t,smile=1,fired=True,arms=False)
    for i in range(46):
        q=-1 if i%2 else 1; sp=.5+rnd(i,2); x=540+q*(170+620*sp*(1-math.exp(-u*1.5))); y=HY[i%4]+(rnd(i,3)-.5)*420*(1-math.exp(-u*2))+90*u*u; ell(c,x,y,8+12*rnd(i,4),7+9*rnd(i,5),i+u*4); rgba(c,('#c9c3dd','#a77be8','#8ff0ee')[i%3],1-ss(u,1.6,2.6)); c.fill()
    c.identity_matrix()
    if u<1.5: k=back(u,0,.22,2.6); txt(c,'BOOM',540,330,250,'#ffe23d',ol='#d9203a',olw=70,sc=k*(1+.03*math.sin(t*40)),rot=-.07,a=1-ss(u,1.25,1.5))
    f=math.exp(-u*5)*.85
    if f>.01: c.set_source_rgba(1,.9,.7,f); c.paint()
    if t>e1-.1:
        for s,x,y,w in(('STEEL',540,1220,'steel'),('CEMENT',540,1220,'cement'),('ROCK',540,1220,'rock')):
            i=('steel','cement','rock').index(w); tw_=wt('e1',w)
            if t>tw_-.05: k=back(t,tw_-.05,tw_+.18); X=(200,540,880)[i]; c.save(); c.translate(X,310); c.scale(k,k); rr(c,-155,-54,310,108,24); rgba(c,('#1c8fae','#8078a0','#6d43b8')[i]); c.fill(); txt(c,s,-22,0,46); c.set_line_width(11); rgba(c,'#8dff9e'); c.move_to(100,2); c.line_to(114,18); c.line_to(138,-18); c.stroke(); c.restore()
def s_door(c,t):
    a=A('e2'); d=wt('e2','door'); rn=A('e3'); bg(c,'#1c0a30','#3a1550','#1c0a30'); 
    for i in range(8): rock(c,70+i*140,200+40*(i%2),130,80+i,('#5a3a98','#3a2070','#22104a')); rock(c,70+i*140,1290+40*(i%2),140,90+i,('#5a3a98','#3a2070','#22104a'))
    for i in range(8): rock(c,70+i*140,1560+40*(i%2),160,100+i,('#5a3a98','#3a2070','#22104a')); rock(c,70+i*140,1810,160,110+i,('#5a3a98','#3a2070','#22104a'))
    L=ss(t,a-.1,a+.5); glow(c,930,760,900,'#fff0b0',.75*L); 
    g=cairo.LinearGradient(930,0,100,0); g.add_color_stop_rgba(0,1,.95,.7,.75*L); g.add_color_stop_rgba(1,1,.95,.7,0); c.set_source(g); c.move_to(900,560); c.line_to(100,380); c.line_to(100,1180); c.line_to(900,990); c.close_path(); c.fill()
    ell(c,945,775,110,230); rgba(c,'#fffbe0',L); c.fill(); rr(c,770,420,260,88,16); rgba(c,'#1fbf6a',L); c.fill(); txt(c,'EXIT',900,464,60,a=L)
    if t<rn:
        push(c,1+.10*out(t,d,d+.1),500,780); r=ss(t,a-.2,a+.1)
        drop(c,250,800,120,t,'K',look=(1,-.1),m=spk(t,'e2'),wide=1.2 if t>d else 1,smile=.5,arms=((-1.0,.9),(1.5,-.15)),legs=0,seed=1); drop(c,520,850,105,t,'D',look=(1,-.1),smile=-.1,lid=.42 if t<d else .1,legs=0,seed=3)
        for i in range(5): drop(c,80+110*i,1060+20*(i%2),62,t,i%3,look=(1,-.4),wide=1.15,smile=.3,seed=i,legs=0)
    else:
        u=t-rn
        for i in range(33):
            x=-260-150*(i%11)-70*(i//22)+(1250+120*rnd(i,4))*max(0,u-.02*i)*1.25+(400 if i<6 else 0); y=700+440*rnd(i,6)+(i//11)*20; k=math.sin(t*26+i)
            if x<1000: drop(c,x,y-36*abs(k),82,t,('K','D',0,1,2)[i%5] if i<2 else i%3,look=(1,0),m=.9,wide=1.25,smile=.9,rot=.2,arms=((-1.3,-.7+.4*k),(1.3,-.9-.4*k)),legs=1.1*k,seed=i)
def s_ride(c,t):
    a=A('f1'); u=t-a; up=wt('f1','up'); bg(c,'#3a1f8f','#6a35c0','#c9641a'); sp=1500*u+500*u*u
    for i in range(22): q=-1 if i%2 else 1; y=((i*230+sp*.5)%2600)-300; rock(c,540+q*(430+60*rnd(i,3)),y,110+40*rnd(i,4),130+i)
    for i in range(12): y=((i*220+sp*.9)%2400)-250; rgba(c,'#ffffff',.18); rr(c,(130 if i%2 else 930)+20*rnd(i,2),y,10,150,5); c.fill()
    lin(c,250,0,830,0,STEEL); c.rectangle(250,0,580,H); c.fill(); lin(c,310,0,770,0,['#c9641a','#ffb52e','#ffcf6a','#ffa92e','#c9641a']); c.rectangle(310,0,460,H); c.fill()
    for i in range(26): y=((i*110+sp)%2300)-200; y=H-y; ell(c,330+420*rnd(i,8),y,8+18*rnd(i,9),8+18*rnd(i,9)); rgba(c,'#fff3c0',.5); c.fill()
    for i in range(11):
        w=('K','D')[i] if i<2 else i%3; en=back(u,.1+.12*i,.8+.12*i,1.0); x=(450,640,400,560,690,430,620,500,700,390,600)[i]+18*math.sin(t*3+i*2); y=(640,800,980,1130,1060,430,420,1290,1330,1500,1540)[i]+1500*(1-en)+22*math.sin(t*4+i)
        drop(c,x,y,(108,102)[i] if i<2 else 74,t,w,look=(.2*math.sin(t+i),-.8),m=.75+.2*math.sin(t*12+i) if w!='D' else 0,smile=.9 if w!='D' else .15,wide=1.15 if w!='D' else 1,lid=.4 if w=='D' else 0,arms=((-.95,-1.15+.15*math.sin(t*9+i)),(.95,-1.15+.15*math.sin(t*9+i+1))) ,sy=1.1,sx=.93,seed=i)
    for q in range(3): y=(sp*1.0+q*900)%2700-300; c.save(); c.translate(790,H-y); c.rotate(.5); rr(c,-62,-22,124,44,20); rgba(c,'#ffd9b0'); c.fill(); rgba(c,'#f0a878'); c.rectangle(-22,-22,44,44); c.fill(); c.restore()
def item(c,kind,x,y,s,t):
    c.save(); c.translate(x,y); c.scale(s,s)
    if kind=='petrol':
        rr(c,-90,-90,180,200,24); lin(c,-90,0,90,0,['#c01f3a','#ff5a5f','#c01f3a']); c.fill(); rr(c,-50,-128,80,30,12); rgba(c,'#c01f3a'); c.set_line_width(18); c.stroke(); rr(c,52,-128,34,46,8); rgba(c,'#ffd21f'); c.fill(); txt(c,'PETROL',0,66,34)
    elif kind=='plastic':
        rr(c,-58,-70,116,200,34); lin(c,-58,0,58,0,['#5fc8f0','#d6f6ff','#5fc8f0']); c.fill(); rr(c,-26,-122,52,60,10); c.fill(); rr(c,-32,-140,64,36,8); rgba(c,'#ff5f9e'); c.fill(); rgba(c,'#ff5f9e'); c.rectangle(-58,60,116,34); c.fill()
    elif kind=='case':
        rr(c,-125,-215,250,430,44); lin(c,-125,-215,125,215,['#ffd21f','#ff8f3c']); c.fill(); rr(c,-100,-192,92,104,26); rgba(c,'#3a1550'); c.fill()
        for q,w in((-74,-165),(-36,-165),(-74,-120)): ell(c,q,w,15,15); rgba(c,'#9fd9ff'); c.fill(); ell(c,q,w,7,7); rgba(c,'#150a24'); c.fill()
    if kind!='case':
        for q in(-1,1): eye(c,q*26,-10,17,21,(0,0),blinkf(t,s),.5)
        mouth(c,0,24,30,0,.9)
    c.restore()
def s_ref(c,t):
    a=A('f2'); P=[wt('f2','petrol'),wt('f2','plastic'),wt('f2','phone')]; f3=A('f3'); bg(c,'#2a1668','#7a3fc0','#ff9a8a','#ffd98a')
    if t<P[2]-.12 or t<P[2]:
        push(c,1.02,540,700); glow(c,540,500,600,'#ffd9a0',.5); sq=.03*math.sin(t*14)
        for i,(x,h) in enumerate(((250,420),(360,560),(790,500))):
            lin(c,x-42,0,x+42,0,['#8f7fc0','#efe6ff','#7a6ab0']); c.rectangle(x-42,820-h,84,h); c.fill(); rgba(c,'#ff5f7a'); c.rectangle(x-42,850-h,84,30); c.fill()
            for k in range(4): u=(t*.6+k/4+i*.13)%1; ell(c,x+40*u+20*math.sin(t+k),800-h-190*u,28+46*u,24+38*u); rgba(c,'#ffffff',.55*(1-u)); c.fill()
        c.save(); c.translate(540,960); c.scale(1+sq,1-sq); c.translate(-540,-960); rr(c,180,560,720,400,40); lin(c,0,560,0,960,['#5f6be0','#3a3fa8']); c.fill(); rgba(c,'#ffe27a'); 
        for i in range(6): rr(c,222+i*110,596,78,54,12); c.fill()
        for q in(-1,1): eye(c,540+q*80,740,44,52,(.8 if t>P[0] else -.8,.3),blinkf(t,2),.5)
        mouth(c,540,850,120,.35+.3*math.sin(t*12),.7); c.restore()
        rgba(c,'#231a5c'); c.rectangle(-100,1060,W+200,70); c.fill()
        for i in range(12): ell(c,((i*110+t*220)%1300)-100,1095,24,24); rgba(c,'#7f86e8'); c.fill()
        for i in range(5):
            x=-120+((t-a)*420-i*150)
            if -100<x<250: drop(c,x,980-16*abs(math.sin(t*9+i)),62,t,('K','D',0,1,2)[i],look=(1,0),smile=.8 if i!=1 else -.1,lid=.4 if i==1 else 0,seed=i)
        for k,kind in enumerate(('petrol','plastic')):
            if t>P[k]-.05: q=back(t,P[k]-.05,P[k]+.25); item(c,kind,(690,880)[k]+(60 if k else 0)-(0 if k else 40),960-40*math.sin(cl((t-P[k])/.35)*math.pi),.95*q,t)
    else:
        rays(c,540,720,t*1.5,'#ffffff',.18); k=back(t,P[2],P[2]+.3); w=.06*math.sin(t*3); c.save(); c.translate(540,740); c.rotate(w); c.scale(1.75*k,1.75*k); item(c,'case',0,0,1,t); drop(c,12,62,78,t,'K',m=spk(t,'f3'),smile=1,wide=1+.15*(t>f3),arms=((-1.05,-.8),(1.05,-.8)),seed=1); c.restore()
        for i in range(12):
            p=(t*1.1+rnd(i,4))%1; x,y=90+900*rnd(i,5),300+850*rnd(i,6); s=30*math.sin(p*math.pi); rgba(c,'#fff6c0'); c.move_to(x,y-s); c.curve_to(x,y,x,y,x+s,y); c.curve_to(x,y,x,y,x,y+s); c.curve_to(x,y,x,y,x-s,y); c.curve_to(x,y,x,y,x,y-s); c.fill()
def s_end(c,t):
    g1,g2=A('g1'),A('g2'); stage(c,t); n1=wt('g1','no'); n2=wt('g1','no',1); push(c,1+.18*out(t,g2,g2+.12),540,640)
    tube(c,540,430,250,780)
    for i,(q,y) in enumerate(((-1,880),(1,960),(-1,1040),(1,1110))):
        x=540+q*70; ell(c,x,y,21,25); rgba(c,'#0f2f48'); c.fill()
        for k in range(3): p=(t*.75+k/3+i*.2)%1; X=x+q*p*300; Y=y-120*p+260*p*p; ell(c,X,Y,15,19,q*.6); rgba(c,'#ffb52e',1-ss(p,.7,1)); c.fill(); ell(c,X-4,Y-6,4,5); rgba(c,'#fff6d0',1-p); c.fill()
    c.save(); c.translate(560,800); c.rotate(-.35); rr(c,-62,-20,124,40,18); rgba(c,'#ffd9b0'); c.fill(); rgba(c,'#f0a878'); c.rectangle(-20,-20,40,40); c.fill(); c.restore()
    pface(c,540,650 if t<g2 else 650,1.12,t,(0,.1) if t<g2 else (-.7,.2),spk(t,'g2'),-1,1,lid=.36,pearls=False)
    if t>g2-.05:                                       # calling HR
        k=back(t,g2-.05,g2+.2); limb(c,425,820,408-10,690,30,'#2b8fa8',30*k); c.save(); c.translate(392,662); c.scale(k,k); c.rotate(.2); rr(c,-32,-66,64,132,14); rgba(c,'#1a0b38'); c.fill(); rr(c,-25,-54,50,96,6); rgba(c,'#8dff9e'); c.fill(); txt(c,'HR',0,-6,30,'#1a0b38'); c.restore()
    else:
        for s,x,tt,col in(('NO HOLES',540,wt('g1','holes')-.25,'#ffffff'),('NO OIL',540,wt('g1','oil')-.25,'#ffe23d')):
            if t>tt: txt(c,s,540,270 if s=='NO HOLES' else 385,122,col,ol='#3a0f52',olw=32,sc=back(t,tt,tt+.22),rot=-.03)
SC=[(0,s_hook),(A('b0')-.08,s_why),(A('b1')-.08,s_lake),(A('b2')-.08,s_rock),(A('c1')-.1,s_drill),(A('c2')-.08,s_seal),(A('c5')-.12,s_straw),(A('d1')-.1,s_gun),(A('d3')-.1,s_race),(A('d4')-.08,s_beg),(A('e0'),s_boom),(A('e2')-.12,s_door),(A('f1')-.08,s_ride),(A('f2')-.12,s_ref),(A('g1')-.1,s_end),(A('g3')-.02,None)]
# captions
CC={'N':'#ffe23d','P':'#7af0ff','K':'#ffd21f','D':'#ff9a4a','G':'#ff6a6a','X':'#ffffff'}
CH=[]
for l in J['lines']:
    g=[]
    for i,(w,s) in enumerate(l['words']):
        g.append((w,s)); n=sum(len(x[0])+1 for x in g); end=i==len(l['words'])-1
        nx=len(l['words'][i+1][0]) if not end else 0
        if end or (w[-1] in '.,?!' and n>5) or (len(g)>=4) or n+nx>21: CH.append([l['who'],g,g[0][1],None]); g=[]
    if l['words']: CH[-1][3]=l['t1']+.14
for i in range(len(CH)-1): CH[i][3]=min(CH[i][3] or CH[i+1][2],CH[i+1][2])
CH=[x for x in CH if x[1]]
def caps(c,t):
    for who,g,a,b in CH:
        if not(a-.02<=t<b-.02) or ' '.join(x[0] for x in g)=='On purpose.': continue
        ws=[x[0].upper() for x in g]; rows=[]; r=[]; 
        for i,w in enumerate(ws):
            if r and tw(c,' '.join([ws[j] for j in r]+[w]),76)>850: rows.append(r); r=[]
            r.append(i)
        rows.append(r); k=.86+.14*back(t,a-.02,a+.14,2.4); y0=1385-(len(rows)-1)*50
        for ri,r in enumerate(rows):
            full=' '.join(ws[j] for j in r); W_=tw(c,full,76); sc=min(1,860/W_)*k; x=520-W_*sc/2
            for j in r:
                cur=t>=g[j][1]-.03 and (j==len(g)-1 or t<g[j+1][1]-.03); col=CC[who] if cur else '#ffffff'; 
                txt(c,ws[j],x,y0+ri*92,76,col,al='l',ol='#1a0b38',olw=24,sc=sc); x+=tw(c,ws[j]+' ',76)*sc if j!=r[-1] else 0
def frame(t):
    a=np.zeros((H,W,4),np.uint8); s=cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)),cairo.FORMAT_RGB24,W,H,W*4); c=Ctx(s)
    i=max(k for k in range(len(SC)) if t>=SC[k][0]-1e-6); t0,fn=SC[i]; c.save()
    if i and fn not in(s_boom,): z=1+.10*(1-out(t,t0,t0+.22)); push(c,z,540,800)
    if fn is None: s_loop(c,t)
    else: fn(c,t)
    c.restore(); c.identity_matrix(); 
    if t<Z('a2')+.05 or fn is None: hookcard(c,t if fn else 0)
    caps(c,t); s.flush(); return a
def hookcard(c,t):
    k=1-ss(t,Z('a2')-.1,Z('a2')+.05); 
    for i,(s,col) in enumerate((('WHY DO THEY SHOOT','#2a1060'),('THEIR OWN PIPE?!','#d9203a'))): 
        w=tw(c,s,62)+52; rr(c,540-w/2,232+i*92,w,96,18); rgba(c,'#ffffff',k); c.fill()
    for i,(s,col) in enumerate((('WHY DO THEY SHOOT','#2a1060'),('THEIR OWN PIPE?!','#d9203a'))): txt(c,s,540,280+i*92,62,col,a=k)
def s_loop(c,t):       # lands on the first frame's pose so the reel loops
    e=J['dur']; s_hook(c,t-e)
def seg(i,f0,f1):
    out_=f"r{i:02d}.mp4"; tmp=f"rt{i:02d}.mp4"
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-threads','1',tmp],stdin=subprocess.PIPE)
    for f in range(f0,f1): p.stdin.write(cv2.cvtColor(frame(f/FPS),cv2.COLOR_BGRA2RGB).tobytes())
    p.stdin.close(); assert p.wait()==0; os.replace(tmp,out_)
def safe(*a):
    try: seg(*a)
    except BaseException as e:
        import traceback; raise RuntimeError(traceback.format_exc())
NS=16
if __name__=='__main__':
    if sys.argv[1]=='still':
        import time; q=time.time(); I=[cv2.resize(frame(float(s))[:,:,:3],(480,853),interpolation=3) for s in sys.argv[3:]]; print('s/frame',(time.time()-q)/len(I))
        for j in range(0,len(I),8): 
            B=I[j:j+8]+[I[0]*0]*(8-len(I[j:j+8])); cv2.imwrite(f'{sys.argv[2]}{j//8}.jpg',np.vstack([np.hstack(B[:4]),np.hstack(B[4:])]))
    elif sys.argv[1]=='seg':
        N=int(round(DUR*FPS)); b=[int(x) for x in np.linspace(0,N,NS+1)]
        from multiprocessing import get_context
        with get_context('fork').Pool(2) as p: p.starmap(safe,[(int(i),b[int(i)],b[int(i)+1]) for i in (sys.argv[2:] or range(NS))],chunksize=1)
        open('l.txt','w').write(''.join(f"file r{i:02d}.mp4\n" for i in range(NS))); subprocess.check_call('ffmpeg -y -loglevel error -f concat -i l.txt -c copy silent.mp4',shell=True); print('frames',N)
