import numpy as np, soundfile as sf, json
from scipy.signal import butter,sosfilt,fftconvolve
import reel
from reel import A,Z,wt,BOOM
SR=48000; D=reel.DUR; n=int(D*SR); r=np.random.default_rng(3); T=np.arange(n)/SR
mus=np.zeros(n); fx=np.zeros(n)
def add(b,s,x,g=1):
    i=int(s*SR)
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,n-i)]; b[i:i+len(x)]+=x*g
q=lambda d:np.arange(int(d*SR))/SR
f=lambda m:440*2**((m-69)/12)
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a): return sosfilt(butter(2,a,'low',fs=SR,output='sos'),x)
def nz(d): return r.normal(0,1,int(d*SR))
def norm(x): return x/(abs(x).max()+1e-9)
def sw(f0,f1,d,dc=0,shape=np.sin): t=q(d); fr=f0*(f1/f0)**(t/d); return shape(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t*dc)*np.minimum(t/.004,1)*np.minimum((d-t)/.01,1)
def pizz(m,d=.32): t=q(d); return (np.sin(2*np.pi*f(m)*t)+.5*np.sin(4*np.pi*f(m)*t)*np.exp(-t*18)+.25*np.sin(6*np.pi*f(m)*t)*np.exp(-t*30))*np.exp(-t*13)*np.minimum(t/.002,1)
def bass(m,d=.3): t=q(d); return np.tanh(1.6*np.sin(2*np.pi*f(m)*t)+.4*np.sin(4*np.pi*f(m)*t))*np.exp(-t*6)*np.minimum(t/.004,1)
def kick(): t=q(.28); return np.sin(2*np.pi*(46*t+110/28*(1-np.exp(-28*t))))*np.exp(-t*12)
def snap(): t=q(.14); return norm(bp(nz(.14),1400,5200))*np.exp(-t*38)
def hat(): t=q(.05); return norm(bp(nz(.05),7000,14000))*np.exp(-t*90)
def bell(m,d=1.4,dc=4): t=q(d); return (np.sin(2*np.pi*f(m)*t)+.5*np.sin(2*np.pi*f(m)*2.76*t)*np.exp(-t*5)+.25*np.sin(2*np.pi*f(m)*5.4*t)*np.exp(-t*10))*np.exp(-t*dc)*np.minimum(t/.002,1)
def brass(m,d=.7): t=q(d); s=sum(np.sin(2*np.pi*f(m)*k*t+.2*k)/k for k in range(1,9)); return lp(s,2600)*np.minimum(t/.03,1)*np.minimum((d-t)/.12,1)
def boom(fr=100,dc=2.2,d=2.6): t=q(d); return np.sin(2*np.pi*(34*t+(fr-34)/12*(1-np.exp(-12*t))))*np.exp(-t*dc)+.7*norm(lp(nz(d),900))*np.exp(-t*4)+.5*norm(bp(nz(d),900,6000))*np.exp(-t*14)
def whoosh(d=.45,a=400,b=5000,up=True): t=q(d); x=norm(bp(nz(d),a,b)); e=np.sin(np.pi*(t/d)**(1.8 if up else .6)); return x*e
def clang(m=62): t=q(1.2); return sum(np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*d_) for k,d_ in((1,4),(2.32,6),(3.9,8),(5.7,11)))*.5
# ---- music: bouncy pizzicato in blocks that start and stop with the jokes
B=60/114
def groove(t0,t1,style=0,key=0):
    ch=[(48,60,64,67),(45,57,60,64),(41,57,60,65),(43,59,62,67)]; k=0; t=t0
    while t<t1-.05:
        bar=(k//8)%4; e=k%8; c=[x+key for x in ch[bar]]
        if e in(0,4): add(mus,t,bass(c[0]-12 if e==0 else c[0]-5),.34)
        if e in(2,6,5): 
            for m in c[1:]: add(mus,t,pizz(m+12),.085)
        mel=[76,None,79,76,None,72,74,None,72,None,76,72,None,69,71,None,69,None,72,77,None,76,74,72,71,None,74,79,None,78,79,None][(k%32)]
        if mel and style<2: add(mus,t,pizz(mel+key,.4),.15)
        if style>=1:
            if e in(0,3,4): add(mus,t,kick(),.42)
            if e in(2,6): add(mus,t,snap(),.22)
            add(mus,t,hat(),.06)
        else:
            if e in(2,6): add(mus,t,snap(),.10)
        t+=B/2; k+=1
groove(.0,wt('a2','shoot')-.35,0); groove(A('b1')-.05,A('b3')-.1,0); groove(A('c1'),A('c4')-.15,1); groove(A('c5'),wt('c5','no')-.1,0)
groove(A('d3'),A('d4')-.05,1,2); groove(A('e3')+.05,A('g1')-.05,1,2); groove(A('g1'),A('g2')-.05,0); 
g=wt('d1','gun')
for i in range(8): add(mus,A('d1')+i*B/2,kick(),.4); add(mus,A('d1')+i*B/2,bass(33),.3)
for m in(45,57,60,64,69): add(mus,g,brass(m,1.0),.055)
for i in range(8): 
    if g+1.0+i*B/2<A('d3')-.1: add(mus,g+1.0+i*B/2,bass(33 if i%4 else 36),.32); add(mus,g+1.0+i*B/2,kick() if i%2==0 else snap(),.35 if i%2==0 else .2)
# ---- effects
for i in range(5): add(fx,wt('a1','millions')+.07*i,bell(88+[0,4,7,12,16][i],.5,9),.09)
sh=wt('a2','shoot'); add(fx,sh-.24,whoosh(.3),.25); add(fx,sh+.02,clang(74)[:int(.2*SR)],.2)
w=wt('a3','what')
for k in range(3): add(fx,w+.16*k,boom(130,7,.5),.42)
add(fx,A('b0')-.2,norm(bp(nz(.32),700,4200))*np.abs(np.sin(2*np.pi*(9*q(.32)+30*q(.32)**2)))*np.sin(np.pi*q(.32)/.32),.38); add(fx,A('b0')+.05,boom(120,6,.6),.35)
x=wt('b1','lake')+.35; t=q(.55); add(fx,x,np.sign(np.sin(2*np.pi*116*t))*np.minimum((.55-t)/.03,1)*.5+np.sign(np.sin(2*np.pi*123*t))*.3*np.minimum((.55-t)/.03,1),.20); add(fx,x,boom(120,6,.6),.4)
for j,m in enumerate((79,76,72)): add(fx,A('b2')+.02+.18*j,bell(m,.9,5),.10)
add(fx,A('b2'),norm(bp(nz(4.4),70,240))*(.6+.4*np.sin(2*np.pi*2.2*q(4.4)))*np.minimum(q(4.4)/.4,1),.10)
add(fx,A('b3')-.08,sw(500,1500,.13),.16)
add(fx,Z('b4')+.12,kick(),.4); add(fx,Z('b4')+.25,snap(),.3); add(fx,Z('b4')+.38,norm(bp(nz(.5),5000,13000))*np.exp(-q(.5)*7),.13)   # ba-dum-tss
dd=A('c2')-A('c1'); t=q(dd); add(fx,A('c1'),norm(bp(nz(dd),90,900))*(.55+.45*np.sign(np.sin(2*np.pi*17*t)))*np.minimum(t/.1,1)*np.minimum((dd-t)/.15,1),.20)
add(fx,wt('c2','steel')-.02,clang(57),.30); add(fx,wt('c2','steel')-.02,boom(110,6,.6),.3); add(fx,wt('c2','cement'),lp(nz(1.0),700)/3*(.6+.4*np.sin(2*np.pi*11*q(1.0)))*np.sin(np.pi*q(1.0)),.35)
for k in range(3): add(fx,A('c3')-.30+.12*k,boom(260,30,.12),.40)
add(fx,A('c4')+.03,boom(140,6,.7),.5); add(fx,A('c4')+.03,snap(),.3)
for k in range(5): add(fx,A('c5')+.5+.62*k,norm(bp(nz(.4),500,2600))*np.abs(np.sin(2*np.pi*21*q(.4)))*np.sin(np.pi*q(.4)/.4),.07)
c0=Z('c5')+.12; add(fx,c0-.05,norm(bp(nz(1.5),250,700))*np.sin(np.pi*q(1.5)/1.5),.09)
for k in range(4):
    for j in range(3): add(fx,c0+.05+.36*k+.045*j,np.sin(2*np.pi*4350*q(.03))*np.sin(np.pi*q(.03)/.03),.15)
add(fx,g+.10,bell(96,1.2,4),.16); add(fx,g+.02,boom(110,3.5,1.2),.45); add(fx,A('d1')+.1,whoosh(1.0,200,2400,False),.16)
j=wt('d3','20'); add(fx,j-.12,whoosh(.5,500,9000),.5); add(fx,j+.05,boom(150,4,.9),.45); add(fx,wt('d3','speed'),sw(900,420,.16),.13)
for k in range(8): add(fx,A('d4')+.24*k,bell(84,.1,30),.10)
for k,s in enumerate((.10,.42)): add(fx,A('e0')+s,boom(70,14,.2),.75); add(fx,A('e0')+s+.13,boom(60,16,.2),.5)
add(fx,A('e0')+.60,bell(100,.35,14),.06)
add(fx,BOOM,boom(120,1.5,3.2),1.15); add(fx,BOOM,norm(bp(nz(1.8),300,7000))*np.exp(-q(1.8)*3.2),.55)
for w_,m in(('steel',72),('cement',76),('rock',79)): add(fx,wt('e1',w_),bell(m+12,.7,6),.16)
d=A('e2'); 
for m in(60,64,67,72,76): t=q(2.0); add(fx,d-.1,np.sin(2*np.pi*f(m+12)*t+2.5*np.sin(2*np.pi*5*t)*.1)*np.sin(np.pi*t/2.0)**.7,.030)
for k in range(26): add(fx,A('e3')+.05+.052*k,boom(190+60*r.random(),34,.08),.22)
add(fx,A('f1')-.1,whoosh(4.2,300,3000),.13); add(fx,wt('f1','up'),sw(300,1300,.9),.10)
for k in range(34): add(fx,A('f1')+3.9*r.random(),sw(300+400*r.random(),900+500*r.random(),.09),.06)
for w_ in('petrol','plastic','phone'): add(fx,wt('f2',w_)-.03,sw(420,1050,.10),.24)
for k in range(6): add(fx,wt('f2','phone')+.02+.05*k,bell(84+k*2,.45,10),.03)
add(fx,wt('g1','holes')-.25,boom(130,8,.4),.35); add(fx,wt('g1','oil')-.25,boom(130,8,.4),.35)
for k,(a_,b_) in enumerate(((697,1209),(770,1336),(852,1477))): t=q(.09); add(fx,A('g2')-.40+.11*k,np.sin(2*np.pi*a_*t)+np.sin(2*np.pi*b_*t),.035)
add(fx,A('g3')+.9,whoosh(D-A('g3')-.92,300,5000),.2)
v,_=sf.read('voice.wav'); v=np.concatenate([v,np.zeros(max(0,n-len(v)))])[:n]
for i_ in('g2','f3','b3'): v[int((A(i_)-.02)*SR):int((Z(i_)+.02)*SR)]*=1.3
e=np.abs(v); e=sosfilt(butter(1,5,'low',fs=SR,output='sos'),e); duck=1-.62*np.clip(e*9,0,1); fd=1-.35*np.clip(e*9,0,1)
fd[int(BOOM*SR)-200:int((BOOM+1.4)*SR)]=1
L=int(.9*SR); t=q(.9); out=[]
for c in(0,1):
    ir=np.random.default_rng(9+c).normal(0,1,L)*np.exp(-t*7); ir/=np.sqrt((ir**2).sum()); m=mus*duck*.95; y=m+.16*fftconvolve(m,ir)[:n]; z=fx*fd; z=z+.14*fftconvolve(z,ir)[:n]; out.append(v*1.25+y+z)
x=np.tanh(np.stack(out,1)*.95); x/=abs(x).max()*1.1; sf.write('mix.wav',x,SR)
for nme,b in(('voice',v*1.25),('music',mus*duck*.95),('fx',fx*fd)):
    k=[int(z*SR) for z in(0,A('b1'),A('c1'),A('d1'),A('e0'),A('e1'),A('f1'),D)]; print(nme,[round(20*np.log10(b[k[i]:k[i+1]].std()+1e-9),1) for i in range(7)])
