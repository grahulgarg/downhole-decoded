import film as f, cairocffi as cairo, numpy as np, cv2, math, sys, os, subprocess
from film import hx,ss,win,text,pill,rr,cl,INK,HOT,OK,CX,RI,RC,RO,YS,SD,LEN,FPS
W,H,VT,VH,DUR=1080,1350,130,800,70.0
PB=VT+VH
CUT=[0,4.4,11.4,22.0,31.4,41.6,52.4,62.6,DUR]
TIT=["Inside a perforating shot","Casing, cement, damage","Depth control","Jet penetration","Shot density and phasing","Underbalance and clean-up","Inflow and skin","Perforating design checks"]
G=[0.0]
for k in range(8): LEN[k]=min(LEN[k],518 if SD[k]<0 else 522); f.DEB[k]=[d for d in f.DEB[k] if d[0]<LEN[k]-25]
f.gun_off=lambda tau: G[0]
def tau(t):   # new clock -> clock of the drawing code
    return float(np.interp(t,[0,4.4,4.401,11.4,11.401,22,23.6,28.2,30.2,31.4,33.4,41.6,42.2,50.4,52.4,54.4,DUR],[25.85,29.4,12,12,22,24,25.4,29.3,30.0,31.0,33.0,34.0,34.4,40.9,41.3,42.9,42.9+DUR-54.4]))
def gun(t):
    if t<11.4: return 0
    if t<16.6: return -900+1070*(1-(1-cl((t-11.6)/4.6))**2)
    if t<22: return 170*(1-ss(t,16.6,20.4))
    if t<52.4: return 0
    x=cl((t-52.4)/2.6); return -980*x*x*(1.6-.6*x)
def cam(t):
    p=1 if t<4.4 else ss(t,22.0,23.3)-ss(t,30.0,31.2); z=1.75**p; q=(z-1)/.75
    return z,CX+255*q,445-21*q
B1=B2=RK=None
def init():
    global B1,B2,RK
    a=f.bg_close(1.75); sf=cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)),cairo.FORMAT_RGB24,a.shape[1],a.shape[0],a.shape[1]*4); c=cairo.Context(sf); c.scale(1.75,1.75)
    for s in(1,-1):
        g=cairo.LinearGradient(CX+s*(RO+3),0,CX+s*(RO+92),0); g.add_color_stop_rgba(0,*hx('#33474f',.72)); g.add_color_stop_rgba(.6,*hx('#33474f',.5)); g.add_color_stop_rgba(1,*hx('#33474f',0))
        c.rectangle(min(CX+s*(RO+3),CX+s*(RO+92)),0,89,1080); c.set_source(g); c.fill()
    sf.flush(); B2=a; B1=cv2.resize(a,(1920,1080),interpolation=cv2.INTER_AREA)
    RK,sf=f.new(W,VH); c=cairo.Context(sf); f.draw_rock(c,0,0,W,VH,24,12); sf.flush()
def warp(img,sc,z,cx,cy):
    k=z/sc; return cv2.warpAffine(img,np.float32([[k,0,540-cx*z],[0,k,400-cy*z]]),(W,VH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def ctx(a): 
    sf=cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)),cairo.FORMAT_RGB24,a.shape[1],a.shape[0],a.shape[1]*4); return sf,cairo.Context(sf)
def rp(c,s,y,a,to,col=INK): pill(c,s,1062,y,a,None,'r',col,34); lead(c,s,y,a,to)
def lead(c,s,y,a,to):
    if a<=0: return
    c.select_font_face(f.F,0,1); c.set_font_size(34); x0=1062-c.text_extents(s)[4]-44
    for w,col in((7,INK),(3,(1,1,1,1))): c.set_line_width(w); c.set_source_rgba(*col[:3],a); c.move_to(x0,y); c.line_to(*to); c.stroke()
    for r,col in((9,INK),(6,(1,1,1,1))): c.arc(*to,r,0,7); c.set_source_rgba(*col[:3],a); c.fill()
def panel(c,t):
    a=win(t,11.7,22.1,.4)
    if a<=0: return
    c.push_group(); x,y,w,h=14,24,322,752
    rr(c,x,y,w,h,12); c.set_source_rgba(*INK); c.fill()
    text(c,'GR',x+28,y+52,34,HOT); text(c,'CCL',x+w-28,y+52,34,hx('#6fc3e6'),'r')
    y0,y1=y+78,y+h-150; Y=lambda p:y0+(y1-y0)*p
    c.set_source_rgba(1,1,1,.14)
    for i in range(9): c.rectangle(x+16,Y(i/8),w-32,2); c.fill()
    g=lambda p:x+20+205*f.gr(p); col=lambda p:x+258+sum(34*math.exp(-((p-q)/.008)**2)-22*math.exp(-((p-q-.019)/.008)**2) for q in(.16,.44,.70,.93))
    def cur(fn,a0,a1,cl_,lw):
        c.new_path()
        for p in np.linspace(a0,a1,max(2,int(300*(a1-a0)))): c.line_to(fn(p),Y(p))
        c.set_line_width(lw); c.set_source_rgba(*cl_); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    dn=1-(1-cl((t-11.6)/4.6))**2; up=ss(t,16.6,20.4); p=.97*dn-.19*up*1.0
    for fn in(g,col): cur(fn,0,1,(1,1,1,.4),4)
    if t>16.6 and up>0.01: cur(g,p,.97,HOT,6); cur(col,p,.97,hx('#6fc3e6'),6)
    c.set_source_rgba(1,1,1,1); c.rectangle(x+10,Y(p)-2,w-20,4); c.fill()
    text(c,f"{2100+int(round(320*p)):,} m",x+28,y+h-84,46,(1,1,1,1))
    s,cc=('Running in',hx('#55656f')) if t<16.6 else (('Logging up',hx('#b5520f')) if t<20.5 else ('On depth',hx('#24866a')))
    pill(c,s,x+24,y+h-38,1,col=cc,size=32); c.pop_group_to_source(); c.paint_with_alpha(a)
def side(t):
    G[0]=gun(t); T=tau(t); z,cx,cy=cam(t)
    sh=sum(math.exp(-(T-f.fire_t(k))*7)*5 for k in range(8) if T>=f.fire_t(k)) if T>25 else 0
    if sh>.05: cx+=sh/z*math.sin(t*83); cy+=sh/z*math.cos(t*71)
    if z<=1.0001: a=warp(B1,1,1,cx,cy)
    elif z>=1.749: a=warp(B2,1.75,z,cx,cy)
    else: m=math.log(z)/math.log(1.75); a=cv2.addWeighted(warp(B1,1,z,cx,cy),1-m,warp(B2,1.75,z,cx,cy),m,0)
    a=np.ascontiguousarray(a); sf,c=ctx(a)
    c.save(); c.translate(540,400); c.scale(z,z); c.translate(-cx,-cy)
    f.draw_tunnels(c,T); f.draw_flow(c,T)
    if t<4.4 or 11.4<t<55.1: f.draw_gun(c,min(T,43.8) if t>50 else T)
    if T<43.9: f.draw_debris(c,T)
    f.draw_jets(c,T); c.restore()
    X=lambda wx:(wx-cx)*z+540; Yw=lambda wy:(wy-cy)*z+400
    for i,(s,yy,wx) in enumerate((('Steel casing',170,1092),('Cement sheath',245,1134),('Damaged zone',320,1200),('Virgin rock',395,1285))): rp(c,s,yy,win(t,4.9+i*.8,11.4,.35),(X(wx),yy+(62 if i==3 else 0)))
    pill(c,'Wellbore',24,170,win(t,8.3,11.4,.35),None,size=34)
    if t<11.4 and win(t,8.3,11.4,.35)>0:
        al=win(t,8.3,11.4,.35)
        for w,col in((7,INK),(3,(1,1,1,1))): c.set_line_width(w); c.set_source_rgba(*col[:3],al); c.move_to(208,170); c.line_to(480,170); c.stroke()
        c.arc(480,170,8,0,7); c.fill()
    panel(c,t); rp(c,'GR-CCL tool',90,win(t,19.4,22.1),(X(985),90)); rp(c,'Perforating gun',470,win(t,19.9,22.1),(X(1008),470))
    for s,yy,wx,t1 in(('Steel casing',44,1092,25.9),('Cement sheath',110,1134,26.6),('Damaged zone',176,1200,27.45),('Virgin rock',242,1330,27.95)):
        h=ss(T,t1,t1+.15); col=tuple(INK[i]+(hx('#c8480f')[i]-INK[i])*h for i in range(3)); al=win(t,23.0,30.2,.35)+(1-ss(t,4.05,4.4) if t<4.4 else 0); rp(c,s,yy,al,(X(wx),yy),col)
    pill(c,'Slow motion',20,44,win(t,23,30.2,.35)+(1 if t<4.4 else 0),size=34)
    # one foot of gun, six shots
    e=win(t,33.0,36.6,.35)
    if e>0:
        x=36; ya,yb=Yw(YS[0]-31),Yw(YS[0]+341)
        for w,col in((10,INK),(5,(1,1,1,1))): c.set_line_width(w); c.set_source_rgba(*col[:3],e); c.move_to(x+22,ya); c.line_to(x,ya); c.line_to(x,yb); c.line_to(x+22,yb); c.stroke()
        pill(c,'1 ft, 6 shots',20,ya-44,e,size=34); pill(c,'All shots drawn in one plane',20,756,e,size=32)
    e=win(t,42.4,52.2,.4); pill(c,'Lower pressure',20,60,e,size=34)
    rp(c,'Higher pressure',60,e,(X(1185),60))
    if e>0:
        for w,col in((7,INK),(3,(1,1,1,1))): c.set_line_width(w); c.set_source_rgba(*col[:3],e); c.move_to(306,60); c.line_to(446,60); c.stroke()
        c.arc(446,60,8,0,7); c.fill()
    e=win(t,44.6,52.2,.4); rp(c,'Crushed zone',175,e,(X(1262),Yw(YS[0]-19)))
    fl=sum(.22*math.exp(-(T-f.fire_t(k))*6) for k in(2,0) if T>=f.fire_t(k)) if t>22 else 0
    if fl>.01: c.set_source_rgba(1,.93,.8,fl); c.paint()
    if t>62.4:                                     # closing checklist
        e=ss(t,62.6,63.2); c.set_source_rgba(*INK[:3],.80*e); c.paint()
        for i,(s1,s2) in enumerate((("Penetration","Do tunnels reach past the damage?"),("Shot density and phasing","Enough shots, spread the right way?"),("Underbalance","Will the surge clean the tunnels?"),("Depth control","Does GR-CCL match the reference log?"))):
            e=ss(t,63.0+i*.7,63.4+i*.7); y=110+i*180; rr(c,60,y-42,84,84,12); c.set_source_rgba(*HOT[:3],e); c.fill(); text(c,str(i+1),102,y+19,54,INK,'c',a=e)
            text(c,s1,180,y-2,54,(1,1,1,1),a=e); text(c,s2,180,y+52,40,hx('#c9d6de'),bold=False,a=e)
    sf.flush(); return a
def plan(t):
    a=RK.copy(); sf,c=ctx(a); X0,Y0,k=540,400,.72
    g=cairo.RadialGradient(X0,Y0,RO*k,X0,Y0,(RO+92)*k); g.add_color_stop_rgba(0,*hx('#33474f',.72)); g.add_color_stop_rgba(.6,*hx('#33474f',.5)); g.add_color_stop_rgba(1,*hx('#33474f',0)); c.arc(X0,Y0,(RO+92)*k,0,7); c.set_source(g); c.fill()
    n=[ss(t,37.3+i*.28,37.5+i*.28) for i in range(6)]
    for r,col in((RO,'#b9bfc2'),): c.arc(X0,Y0,r*k,0,7); c.set_source_rgba(*hx(col)); c.fill()
    c.arc(X0,Y0,RC*k,0,7); c.set_source_rgba(*hx('#5d6b77')); c.fill(); c.arc(X0,Y0,(RC-7)*k,0,7); c.set_source_rgba(*hx('#8d9aa5')); c.set_line_width(4); c.stroke()
    c.arc(X0,Y0,RI*k,0,7); c.set_source_rgba(*hx('#25617b')); c.fill()
    for i in range(6):
        if n[i]<=0: continue
        th=-math.pi/2+i*math.pi/3; L=RI+(515-RI)*n[i]
        c.save(); c.translate(X0,Y0); c.rotate(th); c.scale(k,k)
        for gr_,col in((9,hx('#8a7350',.8)),(0,hx('#1a130c'))):
            c.new_path(); ds=np.linspace(RI if not gr_ else RO,max(L,RO+1) if gr_ else L,40)
            R=lambda d:(8 if d<RC else 9 if d<RO else 17*max(0,1-(d-RO)/(515-RO))**.55)+gr_
            for d in ds: c.line_to(d,-R(d))
            for d in ds[::-1]: c.line_to(d,R(d))
            c.close_path(); c.set_source_rgba(*col); c.fill()
        u=t-(37.3+i*.28)
        if u<.45:
            q=1-ss(u,.2,.45)
            for w,col in((22,hx('#ff7a2f',.4)),(7,hx('#ffd98a',1))): c.set_line_width(w); c.set_source_rgba(*col[:3],col[3]*q); c.move_to(20,0); c.line_to(L,0); c.stroke()
        c.restore()
    c.arc(X0,Y0,62*k,0,7); c.set_source_rgba(*hx('#4c5862')); c.fill(); c.arc(X0,Y0,46*k,0,7); c.set_source_rgba(*hx('#1a2127')); c.fill()
    e=ss(t,39.1,39.5)
    if e>0:
        for w,col in((11,INK),(6,HOT)): c.set_line_width(w); c.set_source_rgba(*col[:3],e); c.arc(X0,Y0,245,-math.pi/2+.10,-math.pi/2+math.pi/3-.10); c.stroke()
        pill(c,'60°',X0+124,Y0-300,e,size=44,col=hx('#b5520f'))
    pill(c,'View down the well',20,44,1,size=34); sf.flush(); return a
MET=[(0.0,4.4,[("6,000 to 7,000 m/s","Jet tip speed")]),
(4.7,11.4,[("S > 0","Positive skin from drilling damage")]),
(11.7,22,[("GR + CCL","Gamma ray and casing collar correlation")]),
(23.2,31.3,[("6,000–7,000 m/s","Jet tip speed"),("15 million psi","Peak jet tip pressure")]),
(31.7,41.5,[("6 SPF","Shot density (4–12 common)"),("60°","Phasing")]),
(42,52.3,[("500–2,000 psi","Common surge range"),("35–80%","Permeability kept in crushed zone")]),]
CAP=[(-1,4.4,["How a perforating gun connects","a cased well to the reservoir"]),
(4.6,11.4,["Mud filtrate and fines cut permeability","near the wellbore. Perforations need","to reach past this zone."]),
(11.6,16.5,["The gun is run below the target first."]),
(16.6,22,["Then log up, match the gamma ray and","collars to the reference log, and stop","on depth before firing."]),
(22.4,31.3,["The charge liner collapses into a metal","jet that cuts casing, cement, damaged","zone and virgin rock."]),
(31.6,36.7,["The full gun fires almost instantly.","Shot density sets how many tunnels","share the inflow."]),
(36.9,41.5,["Phasing spreads shots around the well.","60°, 90° or 120° also puts some shots","close to the fracture plane."]),
(41.9,52.3,["The jet compacts rock around each tunnel.","With underbalance, fluid surges in and","carries loose debris out."]),
(52.7,62.4,["Deep, clean tunnels lower the skin (S),","so the well makes more at the same drawdown."]),
(62.9,99,["Illustration only, not to scale.","Figures: SPE PetroWiki and SLB"])]
def eq(c,a):
    def run(x,y,parts,meas=False):
        for s,sub,hot in parts:
            sz=36 if sub else 58; w=text(c,s,x,y+(16 if sub else 0),sz,(1,1,1,1) if not hot else HOT,a=0 if meas else a); x+=w+(3 if not sub else 5)
        return x
    N=[("k h (p",0,0),("e",1,0),(" – p",0,0),("wf",1,0),(")",0,0)]; D=[("141.2 μ B [ ln(r",0,0),("e",1,0),(" / r",0,0),("w",1,0),(") + ",0,0),("S",0,1),(" ]",0,0)]
    wn=run(0,0,N,True); wd=run(0,0,D,True); wq=text(c,"q  = ",0,0,58,(1,1,1,1),a=0)+18; x=(W-wq-wd)/2
    text(c,"q  = ",x,1052,58,(1,1,1,1),a=a); x+=wq; run(x+(wd-wn)/2,1012,N); c.set_source_rgba(1,1,1,a); c.rectangle(x,1036,wd,4); c.fill(); run(x,1096,D)
    text(c,"Steady-state radial oil flow, field units",W/2,1160,34,hx('#9fb2be'),'c',bold=False,a=a)
def frame(t):
    if 36.6<=t<41.6: v=plan(t)
    elif 36.2<t<36.6: m=ss(t,36.2,36.6); v=cv2.addWeighted(side(t),1-m,plan(t),m,0)
    elif 41.6<=t<42.0: m=ss(t,41.6,42.0); v=cv2.addWeighted(plan(41.59),1-m,side(t),m,0)
    elif 4.4<=t<4.8: m=ss(t,4.4,4.8); v=cv2.addWeighted(side(4.399),1-m,side(t),m,0)
    else: v=side(t)
    a=np.empty((H,W,4),np.uint8); a[:]=(36,26,15,255); a[VT:PB]=v; sf,c=ctx(a)
    n=max(i for i in range(8) if t>=CUT[i]); k=1 if n==0 else ss(t,CUT[n],CUT[n]+.35)
    if n==0: text(c,TIT[0],40,92,68,(1,1,1,1))
    else:
        text(c,TIT[n],40,92,60,(1,1,1,1),a=k)
    for i in range(1,8):
        x=40+(i-1)*(1000/7); w=1000/7-8; c.set_source_rgba(1,1,1,.2); c.rectangle(x,14,w,7); c.fill()
        p=cl((t-CUT[i])/(CUT[i+1]-CUT[i])); c.set_source_rgba(*HOT); c.rectangle(x,14,w*p,7); c.fill()
    for t0,t1,ms in MET:
        k=win(t,t0,t1,.3) if t0>0 else 1-ss(t,t1-.3,t1)
        if k<=0: continue
        if len(ms)==1: text(c,ms[0][0],W/2,1040,96,HOT,'c',a=k); text(c,ms[0][1],W/2,1100,40,hx('#c9d6de'),'c',bold=False,a=k)
        else:
            for i,(b,l) in enumerate(ms): text(c,b,275+530*i,1035,60,HOT,'c',a=k); text(c,l,275+530*i,1092,33,hx('#c9d6de'),'c',bold=False,a=k)
    e=win(t,52.8,62.5,.4)
    if e>0: eq(c,e)
    for t0,t1,ls in CAP:
        k=win(t,t0,t1,.25)
        if k<=0: continue
        y=(1012 if t0>62 else 1225 if t0>52.5 and t0<53 else 1190 if len(ls)<3 else 1176)
        for i,l in enumerate(ls): text(c,l,W/2,y+i*56,45,(1,1,1,1),'c',a=k)
    if t>63: text(c,"How do you design your perforations?",W/2,1220,54,HOT,'c',a=ss(t,66,66.5))
    sf.flush(); return a
def seg(i,a,b):
    out=f"v{i:02d}.mp4"; tmp=f"vt{i:02d}.mp4"
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-threads','1',tmp],stdin=subprocess.PIPE)
    for n in range(a,b): p.stdin.write(cv2.cvtColor(frame(n/FPS),cv2.COLOR_BGRA2RGB).tobytes())
    p.stdin.close(); assert p.wait()==0; os.replace(tmp,out)
if __name__=='__main__':
    init()
    if sys.argv[1]=='still':
        I=[cv2.resize(frame(float(s))[:,:,:3],(640,800),interpolation=3) for s in sys.argv[3:]]
        for j in range(0,len(I),6): cv2.imwrite(f'{sys.argv[2]}{j//6}.jpg',np.vstack([np.hstack(I[j:j+3]),np.hstack(I[j+3:j+6])]))
    else:
        from multiprocessing import get_context
        N=int(DUR*FPS); b=[int(x) for x in np.linspace(0,N,11)]
        with get_context('fork').Pool(2) as p: p.starmap(seg,[(i,b[i],b[i+1]) for i in range(10)],chunksize=1)
        open('l2.txt','w').write(''.join(f"file v{i:02d}.mp4\n" for i in range(10)))
        subprocess.check_call('ffmpeg -y -loglevel error -f concat -i l2.txt -c copy silent2.mp4',shell=True)
