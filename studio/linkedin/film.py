import cairocffi as cairo, numpy as np, cv2, math, sys, os, subprocess
W,H,FPS=1920,1080,30
VIEW=930; DUR=56.0
cv2.setNumThreads(1)
F="Inter Display"
def hx(s,a=1): s=s.lstrip('#'); return tuple(int(s[i:i+2],16)/255 for i in(0,2,4))+(a,)
INK=hx('#0f1a24'); OIL=hx('#e39a26'); HOT=hx('#ff7a2f'); OK=hx('#3fb488')
def new(w,h):
    a=np.zeros((h,w,4),np.uint8); return a,cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)),cairo.FORMAT_RGB24,w,h,w*4)
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def ss(t,a,b): x=cl((t-a)/(b-a)); return x*x*(3-2*x)
def win(t,a,b,f=.4): return min(ss(t,a,a+f),1-ss(t,b-f,b))
def text(c,s,x,y,size,col,al='l',bold=True,a=1):
    c.select_font_face(F,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); e=c.text_extents(s)
    if al=='c': x-=e[4]/2
    if al=='r': x-=e[4]
    c.set_source_rgba(*col[:3],col[3]*a); c.move_to(x,y); c.show_text(s); return e[4]
def rr(c,x,y,w,h,r):
    c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2)
    c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def pill(c,s,x,y,a,to=None,side='l',col=INK,size=38):
    """label whose left (side l) or right (side r) edge is x, centred on y; leader to point"""
    if a<=0: return
    c.select_font_face(F,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    w=c.text_extents(s)[4]+44; h=size+28; x0=x if side=='l' else x-w
    if to:
        c.set_line_width(7); c.set_source_rgba(*INK[:3],a*.9); sx=x0 if side=='l' else x0+w
        c.move_to(sx,y); c.line_to(*to); c.stroke()
        c.set_line_width(3); c.set_source_rgba(1,1,1,a); c.move_to(sx,y); c.line_to(*to); c.stroke()
        c.arc(*to,9,0,7); c.set_source_rgba(*INK[:3],a); c.fill(); c.arc(*to,6,0,7); c.set_source_rgba(1,1,1,a); c.fill()
    rr(c,x0,y-h/2,w,h,10); c.set_source_rgba(*col[:3],a); c.fill()
    text(c,s,x0+22,y+size*.35,size,(1,1,1,1),a=a)

# ---------------- close-up geometry (world = screen at zoom 1)
CX,RI,RC,RO=960,120,144,200
YS=[300+62*k for k in range(8)]; SD=[1 if k%2==0 else -1 for k in range(8)]
rng=np.random.default_rng(4)
LEN=[530+int(rng.integers(-35,25)) for _ in range(8)]; LEN[2]=530
def draw_rock(c,x0,y0,x1,y1,sp,seed,base='#5b360f'):
    r=np.random.default_rng(seed)
    c.set_source_rgba(*hx(base)); c.rectangle(x0,y0,x1-x0,y1-y0); c.fill()
    pal=['#d9b783','#cfa970','#e2c596','#c69c62','#d3b07a','#dcbf93']
    row=0; y=y0-sp
    while y<y1+sp:
        x=x0-sp+(sp/2 if row%2 else 0)
        while x<x1+sp:
            gx,gy=x+r.normal(0,sp*.09),y+r.normal(0,sp*.09); R=sp*r.uniform(.42,.52); ph=r.uniform(0,6.28); q=r.uniform(.04,.13)
            n=9; pts=[]
            for i in range(n):
                th=i/n*2*math.pi; k=R*(1+q*math.sin(2*th+ph)+q*.6*math.sin(3*th+ph*2)); pts.append((gx+k*math.cos(th),gy+k*math.sin(th)))
            m=[((pts[i][0]+pts[(i+1)%n][0])/2,(pts[i][1]+pts[(i+1)%n][1])/2) for i in range(n)]
            c.move_to(*m[-1])
            for i in range(n):
                p=c.get_current_point(); a,b=pts[i],m[i]
                c.curve_to(p[0]+(a[0]-p[0])*.67,p[1]+(a[1]-p[1])*.67,b[0]+(a[0]-b[0])*.67,b[1]+(a[1]-b[1])*.67,*b)
            c.set_source_rgba(*hx(pal[r.integers(6)])); c.fill()
            x+=sp
        y+=sp*.87; row+=1
def bg_close(s):
    a,sf=new(int(W*s),int(H*s)); c=cairo.Context(sf); c.scale(s,s)
    draw_rock(c,0,0,W,H,27,7)
    for sd in(1,-1):
        r=np.random.default_rng(20+sd)   # cement, with a rough borehole wall
        c.move_to(CX+sd*RC,0)
        for i in range(0,46): c.line_to(CX+sd*(RO+r.uniform(-6,6)),i*24)
        c.line_to(CX+sd*RC,H); c.close_path(); c.set_source_rgba(*hx('#b9bfc2')); c.fill()
        for _ in range(420):
            c.arc(CX+sd*r.uniform(RC+4,RO-9),r.uniform(0,H),r.uniform(1,3.4),0,7); c.set_source_rgba(*hx(['#9aa2a6','#d3d8da','#8b9498'][r.integers(3)])); c.fill()
        def steel(x0,x1,y0,y1):
            g=cairo.LinearGradient(CX+sd*x0,0,CX+sd*x1,0)
            for o,k in((0,'#46525c'),(.25,'#8d9aa5'),(.5,'#6b7985'),(1,'#3b4650')): g.add_color_stop_rgba(o,*hx(k))
            c.rectangle(min(CX+sd*x0,CX+sd*x1),y0,abs(x1-x0),y1-y0); c.set_source(g); c.fill()
        steel(RI,RC,0,H); steel(RC-2,RC+16,90,170)    # wall and collar
        c.set_source_rgba(*hx('#26303a')); c.rectangle(min(CX+sd*RI,CX+sd*RC),129,RC-RI,3); c.fill()
    g=cairo.LinearGradient(CX-RI,0,CX+RI,0)
    for o,k in((0,'#153f54'),(.5,'#2b6d88'),(1,'#153f54')): g.add_color_stop_rgba(o,*hx(k))
    c.rectangle(CX-RI,0,2*RI,H); c.set_source(g); c.fill(); sf.flush(); return a
# ---------------- surface-to-reservoir world
SX,GY,PM,TALL=1300,760,1.08,3950
ym=lambda m:GY+m*PM
def wavy(c,y,amp,seed):
    for x in range(0,W+41,40): c.line_to(x,y+amp*math.sin(x/310+seed)+amp*.5*math.sin(x/130+seed*2))
def bg_tall():
    a,sf=new(W,TALL); c=cairo.Context(sf)
    g=cairo.LinearGradient(0,0,0,GY); g.add_color_stop_rgba(0,*hx('#8fc1dc')); g.add_color_stop_rgba(1,*hx('#e4eff2'))
    c.set_source(g); c.paint()
    for y,am,k,sd in((640,34,'#b3cdd2',1.),(700,22,'#93b4b1',2.6)):
        c.move_to(0,GY+20); wavy(c,y,am,sd); c.line_to(W+40,GY+20); c.close_path(); c.set_source_rgba(*hx(k)); c.fill()
    L=[(0,'#6d7a45'),(14,'#7d5f43'),(180,'#8b7a6b'),(700,'#5f6670'),(1250,'#a7a08d'),(1650,'#6a6470'),(2030,'#474d59'),(2250,None),(2460,'#5a5660')]
    r=np.random.default_rng(2)
    for i,(m,k) in enumerate(L):
        c.move_to(0,TALL); c.line_to(0,ym(m)); wavy(c,ym(m),0 if m<20 else 12,i*1.7); c.line_to(W+40,TALL); c.close_path()
        if k is None: c.save(); c.clip(); draw_rock(c,0,ym(m)-30,W,ym(2520),15,3); c.restore(); continue
        c.save(); c.clip(); c.set_source_rgba(*hx(k)); c.paint()
        y0=ym(m); y1=ym(L[i+1][0]) if i+1<len(L) else TALL
        if m in(700,1650,2030,2460):          # shale: thin laminations
            for y in np.arange(y0+14,y1+20,17): c.new_path(); wavy(c,y,9,i*1.7); c.set_line_width(2.5); c.set_source_rgba(0,0,0,r.uniform(.08,.24)); c.stroke()
        elif m==1250:                         # limestone: block pattern
            c.set_source_rgba(0,0,0,.2); c.set_line_width(3)
            for j,y in enumerate(np.arange(y0+20,y1+30,54)):
                c.new_path(); wavy(c,y,9,i*1.7); c.stroke()
                for x in range(-40+(j%2)*65,W,130): c.move_to(x,y); c.line_to(x,y+54); c.stroke()
        elif m in(14,180):
            for _ in range(700): c.arc(r.uniform(0,W),r.uniform(y0,y1+20),r.uniform(2,6),0,7); c.set_source_rgba(*((1,1,1,.13) if r.random()<.5 else (0,0,0,.15))); c.fill()
        c.restore()
    # well: nested casing strings
    for hw,d in((50,110),(36,900),(20,2500)):
        c.set_source_rgba(*hx('#b9bfc2')); c.rectangle(SX-hw-10,GY,2*hw+20,d*PM); c.fill()
        c.set_source_rgba(*hx('#4d5964')); c.rectangle(SX-hw-4,GY,2*hw+8,d*PM); c.fill()
        c.set_source_rgba(*hx('#b9bfc2')); c.rectangle(SX-hw,GY,2*hw,d*PM); c.fill()
    c.set_source_rgba(*hx('#4d5964')); c.rectangle(SX-24,GY,48,2500*PM); c.fill()
    c.set_source_rgba(*hx('#25617b')); c.rectangle(SX-20,GY-10,40,2500*PM); c.fill()
    # rig
    st=hx('#2c3e4c'); c.set_source_rgba(*st); c.set_line_cap(cairo.LINE_CAP_ROUND)
    top,flr=170,664
    X=lambda y,s:SX+s*(26+(y-top)/(flr-top)*74)
    c.set_line_width(9)
    for s in(1,-1): c.move_to(X(top,s),top); c.line_to(X(flr,s),flr); c.stroke()
    ys=np.linspace(top,flr,9); c.set_line_width(4.5)
    for i in range(8):
        c.move_to(X(ys[i],-1),ys[i]); c.line_to(X(ys[i+1],1),ys[i+1]); c.stroke(); c.move_to(X(ys[i],1),ys[i]); c.line_to(X(ys[i+1],-1),ys[i+1]); c.stroke()
        c.move_to(X(ys[i],-1),ys[i]); c.line_to(X(ys[i],1),ys[i]); c.stroke()
    c.rectangle(SX-42,top-18,84,20); c.fill(); c.set_source_rgba(*hx('#d9622b')); c.rectangle(SX-150,flr,300,20); c.fill()
    c.set_source_rgba(*st); c.set_line_width(9)
    for x in(-135,-60,60,135): c.move_to(SX+x,flr+20); c.line_to(SX+x,GY); c.stroke()
    c.set_line_width(5); c.move_to(SX-135,GY); c.line_to(SX-60,flr+20); c.move_to(SX+135,GY); c.line_to(SX+60,flr+20); c.stroke()
    c.set_source_rgba(*hx('#c23b30')); rr(c,SX-26,GY-64,52,64,6); c.fill(); c.rectangle(SX-38,GY-46,76,12); c.fill()
    # tanks
    for x in(1020,1086): c.set_source_rgba(*hx('#e7ecee')); rr(c,x,GY-86,56,86,7); c.fill(); c.set_source_rgba(*hx('#a9b6bd')); c.rectangle(x,GY-60,56,6); c.fill()
    # wireline truck
    tx=1600; c.set_source_rgba(*hx('#f3f5f5')); rr(c,tx,GY-112,170,84,8); c.fill(); c.set_source_rgba(*hx('#1f6f8b')); rr(c,tx+176,GY-92,74,66,10); c.fill()
    c.set_source_rgba(*hx('#cfe3ea')); rr(c,tx+206,GY-82,34,26,4); c.fill(); c.set_source_rgba(*hx('#26313b')); c.rectangle(tx-6,GY-34,262,12); c.fill()
    for x in(36,86,218): c.arc(tx+x,GY-17,18,0,7); c.set_source_rgba(*hx('#1b232a')); c.fill(); c.arc(tx+x,GY-17,8,0,7); c.set_source_rgba(*hx('#9aa7af')); c.fill()
    c.arc(tx+34,GY-70,26,0,7); c.set_source_rgba(*hx('#3a4752')); c.fill(); c.arc(tx+34,GY-70,11,0,7); c.set_source_rgba(*hx('#d9622b')); c.fill()
    c.set_source_rgba(*INK); c.set_line_width(3); c.move_to(tx+34,GY-96); c.line_to(SX+44,flr-12); c.line_to(SX+12,top+22); c.stroke(); c.move_to(SX,top+22); c.line_to(SX,GY-60); c.stroke()
    for p in((SX+40,flr-12),(SX+6,top+20)): c.arc(*p,11,0,7); c.fill()
    # depth ruler and layer names
    for m in range(0,2501,250):
        c.set_source_rgba(1,1,1,.9); c.rectangle(0,ym(m)-2,40 if m%500==0 else 22,4); c.fill()
        if m and m%500==0: text(c,f"{m:,} m",56,ym(m)+13,36,(1,1,1,1))
    sf.flush(); return a
BG1=BG2=TB=None
def init():
    global BG1,BG2,TB
    BG2=bg_close(2.2); BG1=cv2.resize(BG2,(W,H),interpolation=cv2.INTER_AREA); TB=bg_tall()
# ---------------- moving parts
def rad(d,L):      # tunnel half-width against distance from the well axis
    if d<RC: return 8
    if d<RO: return 9
    u=(d-RO)/(L-RO); return 15*(1-u)**.55+.0
JIT=np.random.default_rng(9).uniform(-2.2,2.2,(8,2,60))
def tunnel_path(c,k,reach,grow=0):
    y,s,L=YS[k],SD[k],LEN[k]; ds=list(np.arange(RI,min(reach,L),11))+[min(reach,L)]
    for sg in(-1,1):
        for i,d in (enumerate(ds) if sg<0 else reversed(list(enumerate(ds)))):
            r=rad(d,L)+ (grow*(1 if d>RO else 0)); r+=JIT[k][(sg+1)//2][i%60]*(1 if RO<d<L-12 else 0)
            c.line_to(CX+s*d,y+sg*max(r,0))
    c.close_path()
PR=np.random.default_rng(11); ND=34
DEB=[[(PR.uniform(RO+5,LEN[k]-30),PR.uniform(-1,1),PR.uniform(2.6,6),PR.uniform(0,1),PR.uniform(72,112),PR.uniform(.7,1.3)) for _ in range(ND)] for k in range(8)]
T_H=25.4                                    # hero shot
def fire_t(k): return T_H if k==2 else 31.1+.17*[0,1,None,2,3,4,5,6][k]
def reach(k,t):
    u=t-fire_t(k)
    if u<0: return 0
    if k==2: return float(np.interp(u,[0,.5,1.2,2.0,3.9],[40,RI,RC,RO,LEN[k]]))
    return float(np.interp(u,[0,.32],[40,LEN[k]]))
S5=34.4
def draw_tunnels(c,t):
    for k in range(8):
        r=reach(k,t)
        if r<=RI: continue
        y,s=YS[k],SD[k]
        c.save(); c.rectangle(0,0,CX-RO,H); c.rectangle(CX+RO,0,W,H); c.clip()
        tunnel_path(c,k,r,9); c.set_source_rgba(*hx('#8a7350',.75)); c.fill(); c.restore()
        tunnel_path(c,k,r); c.set_source_rgba(*hx('#1a130c')); c.fill()
        clean=ss(t,S5+.6+.1*k,S5+4.6)
        oil=ss(t,S5+3.2,S5+6.4)
        if clean<1: tunnel_path(c,k,r); c.set_source_rgba(*hx('#6f665b',.75*(1-clean))); c.fill()
        if oil>0: tunnel_path(c,k,r); c.set_source_rgba(*hx('#b8720f',oil)); c.fill()
def draw_debris(c,t):
    for k in range(8):
        r=reach(k,t); s=SD[k]
        if r<RO: continue
        for d0,v,sz,q,xw,sp in DEB[k]:
            if d0>r: continue
            t0=S5+.5+q*2.6*(d0/LEN[k])+.1*k; d,y=d0,YS[k]+v*rad(d0,LEN[k])*.7; a=1
            if t>t0:
                u=t-t0; run=(d0-xw); mv=min(run,300*sp*u*u/(.5+u)); d=d0-mv
                y=YS[k]+v*min(rad(max(d,RI),LEN[k])*.6,8)
                if mv>=run-1e-6:
                    # time since it reached the annulus, then it sinks
                    A=300*sp; tr=(run+math.sqrt(run*run+2*A*run))/(2*A); w=max(0,u-tr); y+=70*sp*w+45*w*w; d=xw+4*math.sin(w*3+q*9)
            if y>H: continue
            c.arc(CX+s*d,y,sz,0,7); c.set_source_rgba(*hx(['#a39a8c','#c7b48f','#7d766c'][int(q*2.99)])); c.fill()
def gun_off(t):
    if t<23: x=cl((t-15.2)/6.2); return -900*(1-x)**2.2
    x=cl((t-41.0)/2.8); return -960*x*x*(1.6-.6*x)
def draw_gun(c,t):
    if not 15.2<t<43.9: return
    o=gun_off(t); c.save(); c.rectangle(CX-RI,0,2*RI,H); c.clip(); c.translate(0,o)
    c.set_source_rgba(*hx('#0d1318')); c.set_line_width(7); c.move_to(CX,-1000); c.line_to(CX,60); c.stroke(); c.set_source_rgba(*hx('#8996a0')); c.set_line_width(2.5); c.move_to(CX,-1000); c.line_to(CX,60); c.stroke()
    def cyl(hw,y0,y1,a,b,r=8):
        g=cairo.LinearGradient(CX-hw,0,CX+hw,0)
        for p,k in((0,a),(.38,b),(1,a)): g.add_color_stop_rgba(p,*hx(k))
        rr(c,CX-hw,y0,2*hw,y1-y0,r); c.set_source(g); c.fill()
    cyl(15,48,100,'#59656f','#b8c3ca'); cyl(38,92,206,'#30506a','#6d96b4'); cyl(30,200,232,'#3c4650','#94a0a9')
    cyl(62,226,800,'#39434c','#77848e',14); cyl(36,794,830,'#39434c','#77848e',14)
    rr(c,CX-46,250,92,530,8); c.set_source_rgba(*hx('#1a2127')); c.fill()     # cutaway
    for k in range(8):
        y,s=YS[k],SD[k]; f=t>fire_t(k)
        c.save(); c.translate(CX,y); c.scale(s,1)
        if not f:
            c.move_to(-26,-9); c.line_to(-26,9); c.line_to(34,24); c.line_to(34,-24); c.close_path(); c.set_source_rgba(*hx('#c9772f')); c.fill()
            c.move_to(34,-17); c.line_to(2,0); c.line_to(34,17); c.close_path(); c.set_source_rgba(*hx('#f3cf9a')); c.fill()
        else:
            c.move_to(-26,-9); c.line_to(-26,9); c.line_to(34,24); c.line_to(34,-24); c.close_path(); c.set_source_rgba(*hx('#3d342d')); c.fill()
            c.rectangle(44,-8,19,16); c.set_source_rgba(*hx('#0b0e11')); c.fill()
        c.restore()
    c.restore()
def draw_jets(c,t):
    for k in range(8):
        u=t-fire_t(k)
        if u<0: continue
        L=3.9 if k==2 else .32; r=reach(k,t); fade=1-ss(u,L,L+(.7 if k==2 else .3))
        if fade<=0: continue
        y,s=YS[k],SD[k]; x0,x1=CX+s*6,CX+s*r; c.set_line_cap(cairo.LINE_CAP_ROUND)
        fl=1+.12*math.sin(t*57+k)
        for w,col in((26*fl,hx('#ff5a1f',.22)),(15*fl,hx('#ff8a2b',.5)),(8,hx('#ffd06a',.95)),(3.4,(1,1,.94,1))):
            c.set_line_width(w); c.set_source_rgba(*col[:3],col[3]*fade); c.move_to(x0,y); c.line_to(x1,y); c.stroke()
        if u<L:
            for R,a in((34,.25),(20,.45),(10,.95)): c.arc(x1,y,R*fl,0,7); c.set_source_rgba(1,.86 if R<30 else .5,.5 if R<30 else .15,a*fade); c.fill()
        b=math.exp(-u*(4 if k==2 else 9))
        for R,a in((70,.3),(42,.5)): c.arc(CX+s*20,y,R,0,7); c.set_source_rgba(1,.75,.35,a*b); c.fill()
FL=np.random.default_rng(5); NF=44
FP=[[(FL.uniform(RO+25,LEN[k]-40),FL.choice([-1,1]),FL.uniform(26,85),FL.uniform(0,1),FL.uniform(-95,95),FL.uniform(3.2,6.4),FL.uniform(-50,50)) for _ in range(NF)] for k in range(8)]
T6=42.9; CYC=5.2
def draw_flow(c,t):
    # oil front rising in the well
    p=ss(t,T6,T6+3.6)
    if p>0:
        yb=770; yt=yb-(yb+150)*p; g=cairo.LinearGradient(0,yt,0,yb+60)
        h=yb+60-yt; g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(min(.45,120/h),0,0,0,1); g.add_color_stop_rgba(max(.5,1-110/h),0,0,0,1); g.add_color_stop_rgba(1,0,0,0,0)
        o=cairo.LinearGradient(CX-RI,0,CX+RI,0)
        for q,k in((0,'#6f430a'),(.5,'#b37621'),(1,'#6f430a')): o.add_color_stop_rgba(q,*hx(k))
        c.save(); c.rectangle(CX-RI,yt,2*RI,h); c.clip(); c.set_source(o); c.mask(g); c.restore()
    if t<T6-1.4: return
    for k in range(8):
        s,L,y0=SD[k],LEN[k],YS[k]
        for d0,sg,off,ph,xw,sz,dx in FP[k]:
            tt=t-(T6-1.4)-ph*CYC
            if tt<0: continue
            u=(tt%CYC); a=1
            if u<1.4:                         # seep through the rock
                e=u/1.4; d=d0+dx*(1-e); y=y0+sg*(off*(1-e)+rad(d0,L)*.3*e); a=min(1,u/.4)
            else:
                v=u-1.4; tm=(d0-RI)/260; 
                if v<tm: d=d0-260*v; y=y0+sg*rad(d0,L)*.3*(1-v/tm)
                else:
                    w=v-tm; e=1-math.exp(-w*3.2); d=RI+(s*xw-RI)*e; y=y0-(150*w+150*w*w); 
            if y<-20: continue
            if y>y0-1000 and u>CYC-.3: a*=(CYC-u)/.3
            x=CX+s*d; c.arc(x,y,sz,0,7); c.set_source_rgba(*hx('#f2ae3d',a)); c.fill(); c.arc(x-sz*.3,y-sz*.3,sz*.36,0,7); c.set_source_rgba(1,.95,.8,a*.85); c.fill()
def gr(p): return .80+.07*math.sin(p*41)+.05*math.sin(p*97+1)-.52*ss(p,.55,.66)+.03*math.sin(p*160)
def log_panel(c,t):
    a=win(t,15.6,23.3,.5)
    if a<=0: return
    c.push_group(); x,y,w,h=80,60,560,800
    rr(c,x,y,w,h,14); c.set_source_rgba(*INK); c.fill()
    text(c,'Gamma ray',x+36,y+62,34,(1,1,1,1)); text(c,'Collars',x+390,y+62,34,(1,1,1,1))
    y0,y1=y+95,y+h-120; c.set_source_rgba(1,1,1,.14)
    for i in range(9): c.rectangle(x+30,y0+(y1-y0)*i/8,w-60,2); c.fill()
    prog=1-(gun_off(t)/-900); prog=cl(prog); n=240; top=.0
    def cur(f,lim,col,lw):
        c.new_path(); m=max(2,int(n*lim))
        for i in range(m+1): p=i/n; c.line_to(f(p),y0+(y1-y0)*p)
        c.set_line_width(lw); c.set_source_rgba(*col); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    col=lambda p:x+450+ sum(52*math.exp(-((p-q)/.007)**2)-34*math.exp(-((p-q-.017)/.007)**2) for q in(.16,.44,.72))
    g=lambda p:x+40+300*gr(p)
    lim=prog*.86
    cur(g,1,(1,1,1,.38),5); cur(col,1,(1,1,1,.38),5); cur(g,lim,HOT,6); cur(col,lim,hx('#6fc3e6'),6)
    yy=y0+(y1-y0)*lim; c.set_source_rgba(1,1,1,1); c.rectangle(x+24,yy-2,w-48,4); c.fill(); c.move_to(x+w-26,yy); c.line_to(x+w,yy-15); c.line_to(x+w,yy+15); c.close_path(); c.fill()
    d=ss(t,21.4,21.8); text(c,f"{2100+int(250*prog):,} m",x+36,y+h-40,52,(1,1,1,1))
    if d>0: pill(c,'On depth',x+w-30,y+h-58,d,side='r',col=OK,size=36)
    c.pop_group_to_source(); c.paint_with_alpha(a)
CAP=[(.6,7.6,["A well is drilled, then lined with steel casing","and cement down to the oil-bearing rock."]),
(8.2,14.8,["The casing and cement seal the well,","so the oil outside can't get in yet."]),
(15.2,22.9,["A perforating gun goes down on a wireline. Gamma ray","and casing collar logs show when it is at the right depth."]),
(23.4,27.0,["Seen in slow motion, a shaped charge fires","a thin, very fast jet of metal."]),
(27.2,30.6,["The jet goes through the casing and cement","and deep into the rock."]),
(30.9,34.2,["The whole gun fires in a split second,","leaving a row of tunnels."]),
(34.6,40.8,["The well pressure is kept below the rock pressure,","so fluid rushes in and washes debris out of the tunnels."]),
(41.2,49.4,["The gun is pulled out. Oil flows through","the tunnels and up the well."]),
(49.8,99,["Perforation gives the oil a path","from the rock into the well."])]
def cam(t):
    p=ss(t,23.1,24.5)-ss(t,30.2,31.1); z=2.2**p; q=(z-1)/1.2
    return z,CX+(1196-CX)*q,465+(424-465)*q
def warp(img,sc,z,cx,cy,sx=960,sy=465):
    k=z/sc; M=np.float32([[k,0,sx-cx*z],[0,k,sy-cy*z]]); return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def close(t):
    z,cx,cy=cam(t)
    sh=sum(math.exp(-(t-fire_t(k))*7)*5 for k in range(8) if t>=fire_t(k) and (k!=2 or True))
    if sh>.05: cx+=sh/z*math.sin(t*83); cy+=sh/z*math.cos(t*71)
    if z==1 and sh<=.05: a=BG1.copy()
    elif z>=2.19: a=warp(BG2,2.2,z,cx,cy)
    else:
        m=math.log(z)/math.log(2.2); a=cv2.addWeighted(warp(BG1,1,z,cx,cy),1-m,warp(BG2,2.2,z,cx,cy),m,0)
    a=np.ascontiguousarray(a); sf=cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)),cairo.FORMAT_RGB24,W,H,W*4); c=cairo.Context(sf)
    c.save(); c.translate(960,465); c.scale(z,z); c.translate(-cx,-cy)
    draw_tunnels(c,t); draw_flow(c,t); draw_gun(c,t); 
    if t<43.9: draw_debris(c,t)
    draw_jets(c,t); c.restore()
    P=lambda x,y:((x-cx)*z+960,(y-cy)*z+465)
    # scene labels
    for i,(s,yy,tx) in enumerate((('Steel casing',200,1092),('Cement',300,1134),('Oil-bearing sandstone',400,1236))): pill(c,s,1300,yy,win(t,9+i*.9,15,.4),(tx,yy))
    pill(c,'Inside of the well',640,200,win(t,11.9,15),(870,200),'r')
    log_panel(c,t); pill(c,'Gamma ray and collar tool',1300,150,win(t,20.2,23.1),(985,150)); pill(c,'Perforating gun',1300,500,win(t,20.7,23.1),(1005,500))
    for s,yy,wx,t1 in(('Steel casing',80,1092,T_H+.5),('Cement',165,1134,T_H+1.2),('Reservoir rock',250,1290,T_H+2.0)):
        h=ss(t,t1,t1+.15); col=tuple(INK[i]+(hx('#c8480f')[i]-INK[i])*h for i in range(3)); pill(c,s,1240,yy,win(t,24.3,30.4,.35),(P(wx,0)[0],yy),col=col)
    pill(c,'Slow motion',60,80,win(t,24.3,30.4,.35))
    pill(c,'Lower pressure',620,110,win(t,34.9,40.6),(850,110),'r'); pill(c,'Higher pressure',1300,110,win(t,35.4,40.6),(1220,110))
    e=ss(t,50.2,50.7); pill(c,'Perforation tunnel',1310,150,e,(1300,YS[0]-4)); e=ss(t,50.9,51.4); pill(c,'Oil rising in the well',640,150,e,(900,150),'r')
    fl=sum(.22*math.exp(-(t-fire_t(k))*6) for k in(2,0) if t>=fire_t(k))
    if fl>.01: c.set_source_rgba(1,.93,.8,min(fl,.42)); c.paint()
    sf.flush(); return a
def opening(t):
    off=(3300+0-465)*ss(t,2.6,6.9); p=ss(t,7.0,8.5); z=6**p; q=(1-1/z)/(1-1/6)
    # the screen centre slides to the well while zooming
    cx=SX-(SX-960)*(1-ss(t,7.0,7.85))/z; cy=465+off
    a=warp(TB,1,z,cx,cy); a=np.ascontiguousarray(a)
    la=1-ss(t,6.75,7.15)
    if la>0:
        sf=cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)),cairo.FORMAT_RGB24,W,H,W*4); c=cairo.Context(sf); k=ss(t,.1,.7)
        text(c,'Well',100,240-off,150,INK,a=k); text(c,'perforation',100,390-off,150,INK,a=k); text(c,'How a sealed well is opened up',104,478-off,48,INK,a=ss(t,.5,1.1),bold=False)
        for m,s in((440,'Sandstone and clay'),(980,'Shale'),(1440,'Limestone'),(1840,'Shale'),(2150,'Cap rock'),(2365,'Oil-bearing sandstone')):
            yy=ym(m)-off
            if -60<yy<VIEW+60: pill(c,s,330,yy,la,size=44)
        sf.flush()
    return a
def frame(t):
    if t<7.8: a=opening(t)
    elif t<8.5: m=ss(t,7.8,8.5); a=np.ascontiguousarray(cv2.addWeighted(opening(t),1-m,close(t),m,0))
    else: a=close(t)
    sf=cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)),cairo.FORMAT_RGB24,W,H,W*4); c=cairo.Context(sf)
    c.set_source_rgba(*INK); c.rectangle(0,VIEW,W,H-VIEW); c.fill()
    for t0,t1,ls in CAP:
        k=win(t,t0,t1,.25)
        if k>0:
            for i,l in enumerate(ls): text(c,l,960,VIEW+63+i*58,46,(1,1,1,1),'c',a=k)
    e=ss(t,DUR-.6,DUR-.05)
    if e>0: c.set_source_rgba(*INK[:3],e); c.paint()
    sf.flush(); return a
def seg(i,f0,f1):
    out=f"seg{i:02d}.mp4"; tmp=f"tmp{i:02d}.mp4"
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-threads','1',tmp],stdin=subprocess.PIPE)
    for f in range(f0,f1): p.stdin.write(cv2.cvtColor(frame(f/FPS),cv2.COLOR_BGRA2RGB).tobytes())
    p.stdin.close()
    if p.wait()==0: os.replace(tmp,out)
    else: raise SystemExit('encode failed')
if __name__=='__main__':
    init()
    if sys.argv[1]=='still':
        import time
        for s in sys.argv[2:]:
            t0=time.time(); a=frame(float(s)); print(s,round(time.time()-t0,3)); cv2.imwrite(f'st_{s}.jpg',a[:,:,:3],[1,90])
    else:
        from multiprocessing import get_context
        N=int(DUR*FPS); b=[int(x) for x in np.linspace(0,N,9)]
        with get_context('fork').Pool(2) as p: p.starmap(seg,[(i,b[i],b[i+1]) for i in range(8)],chunksize=1)
        open('l.txt','w').write(''.join(f"file seg{i:02d}.mp4\n" for i in range(8)))
        subprocess.check_call('ffmpeg -y -loglevel error -f concat -i l.txt -c copy silent.mp4',shell=True)
