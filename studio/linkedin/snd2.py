import numpy as np, subprocess
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000; D=70; n=SR*D; t=np.arange(n)/SR; r=np.random.default_rng(1)
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def env(a,b,fi,fo): return np.clip((t-a)/fi,0,1)*np.clip((b-t)/fo,0,1)
nz=lambda:r.normal(0,1,n)
mus=np.zeros(n); f=lambda m:440*2**((m-69)/12)
ch=[(45,57,60,64,71),(41,57,60,65,72),(48,55,60,64,71),(43,55,59,62,69)]
for i in range(10):
    a=i*7; e=np.clip((t-a+.8)/1.8,0,1)*np.clip((a+7.8-t)/1.8,0,1)
    for j,m in enumerate(ch[i%4]):
        for d in(-.35,.35): mus+=e*np.sin(2*np.pi*(f(m)+d)*t+j)*(.055 if j else .11)+e*np.sin(4*np.pi*(f(m)+d)*t)*.012
    for k in range(14):                         # soft plucked notes
        s=a+k*.5
        if s<4.4 or 21.8<s<32.8 or s>68: continue
        L=int(1.6*SR); q=np.arange(L)/SR; m=ch[i%4][1:][[0,2,1,3,2,1,3][k%7]]+12; i0=int(s*SR); w=np.sin(2*np.pi*f(m)*q+1.2*np.sin(4*np.pi*f(m)*q)*np.exp(-q*9))*np.exp(-q*4.2)*np.minimum(q/.004,1)*.07
        w=w[:n-i0]; mus[i0:i0+len(w)]+=w
fx=np.zeros(n)
u=np.clip((t-11.6)/4.6,0,1); fx+=(np.sin(2*np.pi*np.cumsum(62+50*(1-u))/SR)*.10+bp(nz(),900,2200)*.03)*(env(11.6,16.3,.4,.6)+.8*env(16.7,20.4,.4,.6))
for s,fr in((20.5,880),(20.65,1318)): q=np.maximum(t-s,0); fx+=np.sin(2*np.pi*fr*q)*np.exp(-q*6)*(t>s)*.14
def boom(s,g,fr=95,dc=3.2):
    q=np.maximum(t-s,0); on=(t>s)*np.minimum(q/.002,1)
    return g*on*(np.sin(2*np.pi*(38*q+(fr-38)*(1-np.exp(-q*14))/14))*np.exp(-q*dc)+.55*N1*np.exp(-q*16)+.35*N2*np.exp(-q*5))
N1=bp(nz(),300,3500); N1/=N1.std()*3; N2=bp(nz(),40,260); N2/=N2.std()*3
fx+=boom(23.6,.95,95,1.6)+boom(.03,.8,95,1.8); fx+=bp(nz(),700,3800)*(env(23.6,29,.05,1.4)+env(0,4.6,.03,1.2))*.12
fx+=bp(nz(),50,160)*env(22.4,23.6,1.1,.05)*.3
for k in range(7): fx+=boom(31.5+.17*k,.6,85+6*k,4)
fx+=bp(nz(),250,1500)*env(42.6,50,.8,3)*.20
for s in np.sort(r.uniform(54,68.5,140)):
    q=np.maximum(t-s,0); i0=int(s*SR); L=min(int(.12*SR),n-i0); q=np.arange(L)/SR; b=r.uniform(260,620); fx[i0:i0+L]+=np.sin(2*np.pi*(b*q+b*2.2*q*q))*np.exp(-q*38)*r.uniform(.03,.09)
fx+=bp(nz(),120,500)*env(54,69.5,1.5,1.5)*.08
for i in range(6): fx+=boom(37.3+.28*i,.28,80+5*i,6)
L=int(1.8*SR); q=np.arange(L)/SR; out=[]
for c in(0,1):
    ir=np.random.default_rng(30+c).normal(0,1,L)*np.exp(-q*3.4); ir/=np.sqrt((ir**2).sum()); d=mus*.8+fx
    out.append(d+.22*fftconvolve(d,ir)[:n])
x=np.stack(out,1)*np.minimum(1,(D-t)/1.2)[:,None]; x=np.tanh(x*1.1); x/=abs(x).max()*1.12
wavfile.write('snd2.wav',SR,(x*32767).astype(np.int16))
