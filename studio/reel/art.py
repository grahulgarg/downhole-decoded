import cairocffi as cairo, numpy as np, math
W,H=1080,1920
class Ctx(cairo.Context):          # a pop-in may start at zero size; cairo refuses a zero scale
    def scale(self,sx,sy=None):
        sy=sx if sy is None else sy; g=lambda v: v if abs(v)>1e-3 else 1e-3
        super().scale(g(sx),g(sy))
def hx(s,a=1.): s=s.lstrip('#'); return tuple(int(s[i:i+2],16)/255 for i in(0,2,4))+(a,)
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def ss(t,a,b): x=cl((t-a)/(b-a)); return x*x*(3-2*x)
def back(t,a,b,k=1.9): x=cl((t-a)/(b-a))-1; return 1+x*x*((k+1)*x+k)
def out(t,a,b): return 1-(1-cl((t-a)/(b-a)))**3
def inn(t,a,b): return cl((t-a)/(b-a))**3
def rnd(i,s=0): v=math.sin(i*127.1+s*311.7+.5)*43758.5453; return v-math.floor(v)
def mix(a,b,m): return tuple(a[i]+(b[i]-a[i])*m for i in range(4))
def rgba(c,col,a=1): col=hx(col) if isinstance(col,str) else col; c.set_source_rgba(col[0],col[1],col[2],col[3]*a)
def lin(c,x0,y0,x1,y1,cols,a=1):
    g=cairo.LinearGradient(x0,y0,x1,y1)
    for i,k in enumerate(cols):
        o,k=(k if isinstance(k,tuple) and isinstance(k[0],(int,float)) and len(k)==2 else (i/(len(cols)-1),k)); q=hx(k); g.add_color_stop_rgba(o,q[0],q[1],q[2],a)
    c.set_source(g)
def rad(c,x,y,r,cols,fx=0,fy=0):
    g=cairo.RadialGradient(x+fx,y+fy,0,x,y,r)
    for o,k,a in cols: g.add_color_stop_rgba(o,*hx(k,a))
    c.set_source(g)
def ell(c,x,y,rx,ry,rot=0): c.save(); c.translate(x,y); c.rotate(rot); c.scale(max(rx,1e-3),max(ry,1e-3)); c.new_sub_path(); c.arc(0,0,1,0,7); c.restore()
def rr(c,x,y,w,h,r):
    r=min(r,w/2,h/2); c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def glow(c,x,y,r,col,a=.6): rad(c,x,y,r,[(0,col,a),(.35,col,a*.45),(1,col,0)]); c.arc(x,y,r,0,7); c.fill()
def bg(c,*cols): lin(c,0,0,0,H,cols); c.paint()
def rays(c,x,y,t,col,a=.12,n=14):
    rgba(c,col,a)
    for i in range(n):
        th=i/n*2*math.pi+t*.15; c.move_to(x,y); c.line_to(x+2400*math.cos(th),y+2400*math.sin(th)); c.line_to(x+2400*math.cos(th+math.pi/n),y+2400*math.sin(th+math.pi/n)); c.close_path()
    c.fill()
def motes(c,t,col,n=26,s=1,a=.35):
    for i in range(n):
        x=(rnd(i,s)*W+30*math.sin(t*.5+i))%W; y=(rnd(i,s+1)*H-t*(12+30*rnd(i,s+2)))%H; r=3+9*rnd(i,s+3)
        rgba(c,col,a*(.4+.6*math.sin(t*1.3+i)**2)); c.arc(x,y,r,0,7); c.fill()
AB="Archivo Black"
def txt(c,s,x,y,size,col='#ffffff',al='c',ol=None,olw=0,a=1,rot=0,sc=1):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(sc,sc); c.select_font_face(AB,0,0); c.set_font_size(size); w=c.text_extents(s)[4]
    c.move_to(-w/2 if al=='c' else 0 if al=='l' else -w,size*.35); c.set_line_join(cairo.LINE_JOIN_ROUND)
    if ol: c.text_path(s); c.set_line_width(olw); rgba(c,ol,a); c.stroke(); c.move_to(-w/2 if al=='c' else 0 if al=='l' else -w,size*.35)
    c.text_path(s); rgba(c,col,a); c.fill(); c.restore(); return w*sc
def tw(c,s,size): c.select_font_face(AB,0,0); c.set_font_size(size); return c.text_extents(s)[4]
def bubble(c,s,x,y,size=44,a=1,tail=(0,60),sc=1,fill='#ffffff',col='#2a1650'):
    if a<=0: return
    w=tw(c,s,size)+56; h=size+44; c.save(); c.translate(x,y); c.scale(sc,sc); rgba(c,fill,a)
    c.move_to(-22,h/2-6); c.line_to(tail[0],h/2+tail[1]); c.line_to(22,h/2-6); c.close_path(); c.fill(); rr(c,-w/2,-h/2,w,h,28); c.fill(); txt(c,s,0,0,size,col,a=a); c.restore()
def limb(c,x0,y0,x1,y1,w,col,bend=0,hand=True):
    mx,my=(x0+x1)/2,(y0+y1)/2; dx,dy=x1-x0,y1-y0; L=math.hypot(dx,dy) or 1; mx+=-dy/L*bend; my+=dx/L*bend
    c.set_line_cap(cairo.LINE_CAP_ROUND); rgba(c,col); c.set_line_width(w); c.move_to(x0,y0); c.curve_to(mx,my,mx,my,x1,y1); c.stroke()
    if hand: c.arc(x1,y1,w*.95,0,7); c.fill()
def blinkf(t,s): p=(t+s*1.7)%(2.6+s%1.3); return cl(abs(p-.08)/.08) if p<.16 else 1
def eye(c,x,y,rx,ry,look,open_=1,pup=.5,lid='#000',lidamt=0,iris='#24123f'):
    if open_<.12:
        rgba(c,iris); c.set_line_width(rx*.28); c.set_line_cap(1); c.move_to(x-rx*.8,y); c.curve_to(x-rx*.3,y+ry*.25,x+rx*.3,y+ry*.25,x+rx*.8,y); c.stroke(); return
    c.save(); ell(c,x,y,rx,ry*open_); rgba(c,'#ffffff'); c.fill_preserve(); c.clip()
    px,py=x+look[0]*rx*.45,y+look[1]*ry*.4; ell(c,px,py,rx*pup*1.1,rx*pup*1.2); rgba(c,iris); c.fill(); ell(c,px-rx*.16,py-rx*.2,rx*.17,rx*.17); rgba(c,'#ffffff'); c.fill()
    if lidamt>0: c.rectangle(x-rx*1.2,y-ry*1.1,rx*2.4,ry*2.2*lidamt); rgba(c,lid); c.fill()
    c.restore()
def mouth(c,x,y,w,m,smile=.5,lip=None):
    """m opening 0..1; smile -1..1"""
    if m<.07:
        rgba(c,lip or '#3a1530'); c.set_line_width(w*.17); c.set_line_cap(1); c.move_to(x-w*.5,y-smile*w*.12); c.curve_to(x-w*.2,y+smile*w*.32,x+w*.2,y+smile*w*.32,x+w*.5,y-smile*w*.12); c.stroke(); return
    h=w*(.18+.75*m); c.save(); ell(c,x,y+h*.1,w*(.52-.1*m),h*.62)
    if lip: rgba(c,lip); c.set_line_width(w*.18); c.stroke_preserve()
    rgba(c,'#4a1030'); c.fill_preserve(); c.clip(); ell(c,x,y+h*.62,w*.36,h*.38); rgba(c,'#ff6f86'); c.fill(); c.rectangle(x-w,y-h*.62,2*w,h*.24); rgba(c,'#ffffff'); c.fill(); c.restore()
PAL={'K':('#fff0a0','#ffc436','#ef7f1a'),'D':('#ffc074','#dd7a34','#8a3a22'),0:('#ffdf8a','#ffa92e','#d9611c'),1:('#ffd0a0','#ff8f3c','#c24a22'),2:('#ffeaa8','#f5b73a','#cf7a18')}
def dpath(c,tip=0):
    c.move_to(tip,-1.5); c.curve_to(.22+tip*.4,-1.0,.98,-.6,.98,.1); c.curve_to(.98,.66,.55,1,0,1); c.curve_to(-.55,1,-.98,.66,-.98,.1); c.curve_to(-.98,-.6,-.22+tip*.4,-1.0,tip,-1.5); c.close_path()
def drop(c,x,y,r,t,who=0,look=(0,0),m=0,smile=.6,sx=1,sy=1,rot=0,arms=None,legs=None,brow=0,wide=1,seed=0,lid=0,shadow=False,tip=None,closed=False,shades=False):
    P=PAL[who]; c.save(); c.translate(x,y)
    if shadow: ell(c,0,r*1.28,r*.9,r*.14); rgba(c,'#000000',.28); c.fill()
    c.rotate(rot); c.scale(r*sx,r*sy); tip=.12*math.sin(t*4+seed) if tip is None else tip
    if legs is not None:
        for s in(-1,1): a=legs*s; limb(c,.35*s,.85,.35*s+.45*math.sin(a),1.32+.10*math.cos(a),.13,P[2],0)
    if arms:
        for s,(ax,ay) in zip((-1,1),arms): limb(c,.86*s,.3,ax,ay,.13,P[2],.18*s)
    dpath(c,tip); g=cairo.RadialGradient(-.35,-.25,.05,0,.1,1.5)
    for o,k in((0,P[0]),(.45,P[1]),(1,P[2])): g.add_color_stop_rgba(o,*hx(k))
    c.set_source(g); c.fill()
    c.save(); dpath(c,tip); c.clip(); rgba(c,P[2],.45); c.set_fill_rule(1); c.rectangle(-2,-2,4,4); ell(c,-.14,-.06,1.0,1.03); c.fill(); c.set_fill_rule(0); c.restore()
    ell(c,-.55,-.32,.13,.27,.5); rgba(c,'#ffffff',.75); c.fill(); ell(c,-.68,.12,.06,.09,.2); c.fill()
    for s in(-1,1): ell(c,s*.62,.36,.15,.09); rgba(c,'#ff5a5a',.35); c.fill()
    op=(0 if closed else blinkf(t,seed+1)); ey=-.02
    for s in(-1,1): eye(c,s*.32,ey,.25*min(wide,1.25),.31*wide,look,op,.5 if wide<1.1 else .34,P[1],lid)
    if who=='D':
        rgba(c,'#3a1a2a'); c.set_line_width(.07)
        for s in(-1,1): c.new_sub_path(); c.arc(s*.33,ey,.34,0,7); c.stroke()
        c.move_to(-.03,ey); c.line_to(.03,ey); c.stroke()
    if who=='K':
        rgba(c,'#2f8fff'); c.move_to(-.62,-.62); c.curve_to(-.5,-1.12,.5,-1.12,.62,-.62); c.close_path(); c.fill(); rr(c,.1,-.70,.95,.13,.06); rgba(c,'#1d63c9'); c.fill(); ell(c,0,-1.0,.08,.07); c.fill()
    if shades:
        rgba(c,'#1a1030'); rr(c,-.66,-.2,.6,.36,.1); c.fill(); rr(c,.06,-.2,.6,.36,.1); c.fill(); c.rectangle(-.2,-.17,.4,.09); c.fill()
    if brow:
        rgba(c,P[2] if who!='K' else '#8a4a10'); c.set_line_width(.1); c.set_line_cap(1)
        for s in(-1,1): c.move_to(s*.18,-.46-(.12*brow if brow<0 else 0)+ (.12*brow if brow>0 else 0)); c.line_to(s*.56,-.46+(.14*brow if brow<0 else 0)*-1-(.1*brow if brow>0 else 0)); c.stroke()
    mouth(c,0,.5,.46,m,smile); c.restore()
STEEL=[(0,'#1c6f90'),(.18,'#54cfe0'),(.34,'#c9fbf7'),(.55,'#4fc4d8'),(1,'#175a7c')]
def tube(c,x,y,w,h,cols=STEEL,collar=True):
    lin(c,x-w/2,0,x+w/2,0,cols); rr(c,x-w/2,y,w,h,8); c.fill()
    if collar:
        for yy in(y,y+h-w*.2): lin(c,x-w*.6,0,x+w*.6,0,cols); rr(c,x-w*.6,yy,w*1.2,w*.2,10); c.fill(); rgba(c,'#0d3c57',.4); c.rectangle(x-w*.5,yy+w*.2,w,6); c.fill()
def pface(c,x,y,s,t,look=(0,0),m=0,mood=0,wide=1,sweat=0,tiara=True,pearls=True,lid=.0):
    """the pipe's face; mood -1 cross .. 1 pleased"""
    c.save(); c.translate(x,y); c.scale(s,s); op=blinkf(t,.6)
    for q in(-1,1): ell(c,q*78,48,24,14); rgba(c,'#ff6fa0',.45); c.fill()
    for q in(-1,1):
        eye(c,q*42,0,31*min(wide,1.2),36*wide,look,op,.5 if wide<1.1 else .3,'#8d5bd6',lid if lid else (.28 if wide<=1 else 0),'#16324a')
        rgba(c,'#16324a'); c.set_line_width(6); c.set_line_cap(1)
        for k in range(3): a=-.55+.42*k; bx,by=q*(42+31*math.cos(a)),-36*wide*op*.8*abs(math.cos(a-.2))+4; c.move_to(bx,by); c.line_to(bx+q*15,by-13+k*2); c.stroke()
        c.set_line_width(9); yb=-58*wide; c.move_to(q*20,yb-(-mood*16 if mood<0 else 0)*1); c.curve_to(q*36,yb-10,q*56,yb-10,q*70,yb+(-10*-mood if mood<0 else 6)*(1 if mood>=0 else -1)); c.stroke()
    mouth(c,0,78,54,m,.8*mood if mood else .3,'#e8336d')
    if tiara:
        rgba(c,'#ffd24a'); yy=-104; c.move_to(-62,yy+24)
        for px,py in((-70,-18),(-34,2),(0,-40),(34,2),(70,-18),(62,24)): c.line_to(px,yy+py)
        c.close_path(); c.fill()
        for px,py,k in((-70,-20,'#ff6fa0'),(0,-42,'#7af0ff'),(70,-20,'#ff6fa0')): ell(c,px,yy+py,8,8); rgba(c,k); c.fill()
    if pearls:
        for k in range(9): a=math.pi*(.1+.8*k/8); ell(c,-90*math.cos(a),128+34*math.sin(a),11,11); rad(c,-90*math.cos(a),128+34*math.sin(a),13,[(0,'#ffffff',1),(1,'#cdbfe6',1)],-3,-3); c.fill()
    if sweat:
        for k in range(4): p=(t*1.3+k*.27)%1; ell(c,(-1)**k*(96+8*k),-60+150*p,8,13); rgba(c,'#bff4ff',(1-p)*sweat); c.fill()
    c.restore()
def gun(c,x,y,s,t,shades=1,m=0,smile=.8,wire=True,fired=False,flex=0,hot=0,arms=True):
    """origin at the centre of the body"""
    c.save(); c.translate(x,y); c.scale(s,s)
    if wire: rgba(c,'#2a1238'); c.set_line_width(14); c.move_to(0,-2600); c.line_to(0,-330); c.stroke(); rgba(c,'#b9a7d6'); c.set_line_width(5); c.move_to(-2,-2600); c.line_to(-2,-330); c.stroke()
    G=[(0,'#7a1030'),(.2,'#e23047'),(.36,'#ff9a7a'),(.55,'#e8334a'),(1,'#66092c')]; M=[(0,'#4c4668'),(.35,'#d7d3ec'),(1,'#383355')]
    lin(c,-46,0,46,0,M); rr(c,-46,-360,92,80,14); c.fill()
    if arms:
        for q in(-1,1):
            f=flex; hx_,hy=q*(215-10*f),-40-150*f+60*(1-f); limb(c,q*105,-60,q*220,10-10*f,40,'#c9243f',0,False); limb(c,q*220,10-10*f,hx_,hy,34,'#c9243f',0); ell(c,q*165,-44-16*f,40,26+14*f,q*.45); rgba(c,'#e23047'); c.fill()
    lin(c,-118,0,118,0,G); rr(c,-118,-300,236,600,70); c.fill()
    for yy in(-262,238): lin(c,-122,0,122,0,M); rr(c,-122,yy,244,26,10); c.fill()
    for k in range(4):
        yy=24+k*56; ell(c,0,yy,34,22); rgba(c,'#3a0a22'); c.fill()
        if fired: ell(c,0,yy,24,15); rgba(c,'#120414'); c.fill()
        else: ell(c,0,yy,25,16); rad(c,0,yy,26,[(0,'#fff3b0',1),(.5,'#ffb52e',1),(1,'#e0641c',1)]); c.fill()
        if hot and not fired: glow(c,0,yy,90,'#ffb52e',hot*.6)
    # face
    for q in(-1,1): eye(c,q*46,-158,30,30,(0,0),1,.5)
    yy=-160-(1-shades)*520
    if shades>0:
        rgba(c,'#150a24'); c.rectangle(-126,yy-30,252,16); c.fill()
        for q in(-1,1):
            c.rectangle(q*56-48,yy-30,96,30); c.fill(); c.rectangle(q*56-36,yy,72,16); c.fill(); c.rectangle(q*56-22,yy+16,44,14); c.fill()
            rgba(c,'#ffffff'); c.rectangle(q*56-32,yy-14,14,14); c.fill(); c.rectangle(q*56-18,yy,14,14); c.fill(); rgba(c,'#150a24')
    mouth(c,8,-72,84,m,smile); 
    if m<.07: rgba(c,'#ffffff'); 
    c.restore()
def rock(c,x,y,r,seed,cols=('#a77be8','#6d43b8','#3f2380'),sq=1):
    n=9; P=[]
    for i in range(n): a=i/n*2*math.pi; k=r*(.93+.13*rnd(i,seed)); P.append((x+k*math.cos(a),y+k*sq*math.sin(a)))
    M=[((P[i][0]+P[(i+1)%n][0])/2,(P[i][1]+P[(i+1)%n][1])/2) for i in range(n)]; c.move_to(*M[-1])
    for i in range(n): p=c.get_current_point(); a,b=P[i],M[i]; c.curve_to(p[0]+(a[0]-p[0])*.67,p[1]+(a[1]-p[1])*.67,b[0]+(a[0]-b[0])*.67,b[1]+(a[1]-b[1])*.67,*b)
    c.close_path(); rad(c,x,y,r*1.15,[(0,cols[0],1),(.55,cols[1],1),(1,cols[2],1)],-r*.35,-r*.4); c.fill()
    for i in range(5): a=rnd(i,seed+3)*6.28; q=r*.62*rnd(i,seed+4); ell(c,x+q*math.cos(a),y+q*sq*math.sin(a),r*.07*(1+rnd(i,seed)),r*.045*(1+rnd(i,seed)),a); rgba(c,cols[2],.45); c.fill()
def person(c,x,y,s,t,puff=0,look=(0,0),m=0,smile=.2,skin='#c98a5e',vest='#ff7a2f',arms=None,wide=1):
    c.save(); c.translate(x,y); c.scale(s,s)
    rr(c,-70,70,140,170,46); rgba(c,vest); c.fill(); rgba(c,'#ffe95c'); c.rectangle(-70,130,140,18); c.fill(); c.rectangle(-44,72,16,160); c.fill(); c.rectangle(28,72,16,160); c.fill()
    rgba(c,'#2e3f7a'); rr(c,-58,225,50,95,14); c.fill(); rr(c,8,225,50,95,14); c.fill(); rgba(c,'#2a1238'); rr(c,-70,308,66,24,10); c.fill(); rr(c,4,308,66,24,10); c.fill()
    if arms:
        for q,(ax,ay) in zip((-1,1),arms): limb(c,q*62,105,ax,ay,30,vest,q*10,False); ell(c,ax,ay,19,19); rgba(c,skin); c.fill()
    ell(c,0,0,82,86); rad(c,0,0,100,[(0,'#e6ad7e',1),(1,skin,1)],-25,-20); c.fill()
    if puff:
        for q in(-1,1): ell(c,q*66,34,34+10*puff,30+8*puff); rad(c,q*66,34,46,[(0,'#ff9f84',1),(1,skin,1)]); c.fill()
    for q in(-1,1): eye(c,q*30,-6,19,23*wide,look,blinkf(t,x*.01),.55)
    mouth(c,0,44,36 if not puff else 16,m,smile)
    c.arc(0,-28,90,math.pi,0); c.close_path(); rad(c,0,-28,95,[(0,'#fff0a0',1),(.6,'#ffd02e',1),(1,'#e59a10',1)],-30,-50); c.fill(); rr(c,-108,-38,216,20,10); rgba(c,'#f0b01c'); c.fill(); rr(c,-13,-120,26,84,12); rgba(c,'#ffe27a'); c.fill(); c.restore()
