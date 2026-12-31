"""Music and effects made in code (nothing licensed, nothing sampled), placed by sound.json, mixed under the voice.
Times look like "a2", "a2.end", "a2:bomb" (when that word is said), each with an optional +0.2 or -0.1."""
import sys, json, re
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
from scipy.ndimage import minimum_filter1d,uniform_filter1d
SR=48000; R=np.random.default_rng(3); PI2=2*np.pi
q=lambda d:np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a): return sosfilt(butter(2,a,'low',fs=SR,output='sos'),x)
def nz(d): return R.normal(0,1,int(d*SR))
def nrm(x): return x/(abs(x).max()+1e-9)
def fade(x,a=.005,b=.03):
    n=len(x); i=min(n,int(a*SR)); o=min(n,int(b*SR)); x=x.copy(); x[:i]*=np.linspace(0,1,i); x[n-o:]*=np.linspace(1,0,o); return x
def sweep(a,b,d,dc=0): t=q(d); return fade(np.sin(PI2*np.cumsum(a*(b/a)**(t/d))/SR)*np.exp(-t*dc))
# ---- instruments
def pizz(m,d=.32): t=q(d); return (np.sin(PI2*hz(m)*t)+.5*np.sin(2*PI2*hz(m)*t)*np.exp(-t*18)+.25*np.sin(3*PI2*hz(m)*t)*np.exp(-t*30))*np.exp(-t*13)*np.minimum(t/.002,1)
def bass(m,d=.3): t=q(d); return np.tanh(1.6*np.sin(PI2*hz(m)*t)+.4*np.sin(2*PI2*hz(m)*t))*np.exp(-t*6)*np.minimum(t/.004,1)
def tuba(m,d=.26): t=q(d); return fade(lp(sum(np.sin(PI2*hz(m)*k*t)/k**1.1 for k in range(1,7)),900)*np.exp(-t*3),.015,.06)
def brass(m,d=.4): t=q(d); return fade(lp(sum(np.sin(PI2*hz(m)*k*t+.2*k)/k for k in range(1,10)),2400),.02,.08)
def bell(m,d=1.2,dc=4): t=q(d); return (np.sin(PI2*hz(m)*t)+.5*np.sin(PI2*hz(m)*2.76*t)*np.exp(-t*5)+.25*np.sin(PI2*hz(m)*5.4*t)*np.exp(-t*10))*np.exp(-t*dc)*np.minimum(t/.002,1)
def sub(m,d=.5): t=q(d); return np.tanh(2.2*np.sin(PI2*np.cumsum(hz(m)*(1+.6*np.exp(-t*40)))/SR))*np.exp(-t*3.2)
def kick(): t=q(.28); return np.sin(PI2*(46*t+110/28*(1-np.exp(-28*t))))*np.exp(-t*12)
def snare(d=.16): t=q(d); return nrm(bp(nz(d),1200,7000))*np.exp(-t*26)+.5*np.sin(PI2*190*t)*np.exp(-t*30)
def hat(): t=q(.05); return nrm(bp(nz(.05),7000,14000))*np.exp(-t*90)
def pad(ms,d): t=q(d); return fade(lp(sum(np.sin(PI2*hz(m)*t*(1+.002*s)+s)+.4*np.sin(2*PI2*hz(m)*t+s) for m in ms for s in(-1,1)),1400),.4,.4)
# ---- effects
def boom(d=2.6,f=100,dc=2.2): t=q(d); return np.sin(PI2*(34*t+(f-34)/12*(1-np.exp(-12*t))))*np.exp(-t*dc)+.7*nrm(lp(nz(d),900))*np.exp(-t*4)+.5*nrm(bp(nz(d),900,6000))*np.exp(-t*14)
def clang(m=60): t=q(1.2); return .5*sum(np.sin(PI2*hz(m)*k*t)*np.exp(-t*c) for k,c in((1,4),(2.32,6),(3.9,8),(5.7,11)))
def scratch(): t=q(.34); return nrm(bp(nz(.34),700,4200))*np.abs(np.sin(PI2*(9*t+30*t**2)))*np.sin(np.pi*t/.34)
def whoosh(d=.45,a=400,b=5000): t=q(d); return nrm(bp(nz(d),a,b))*np.sin(np.pi*(t/d)**1.8)
def riser(d=1.5): t=q(d); return fade(nrm(bp(nz(d),500,9000))*(t/d)**2.4*.6+np.sin(PI2*np.cumsum(120*(8**(t/d)))/SR)*(t/d)**2*.35,.01,.01)
def fire(d=2):              # soft roar with small rounded crackles; no sharp pops
    t=q(d); cr=np.zeros(len(t)); [cr.__setitem__(int(i),R.uniform(.3,1)) for i in R.random(int(d*9))*(len(t)-1)]; k=q(.03); body=nrm(bp(nz(d),110,480))*(.75+.25*np.sin(PI2*2.3*t))
    return fade(body+.22*lp(fftconvolve(cr,np.exp(-k*190)*np.sin(PI2*620*k))[:len(t)],1500),.25,.3)
def sizzle(d=.9): t=q(d); return fade(lp(nrm(bp(nz(d),2000,6000)),5000)*np.exp(-t*2.4),.06,.2)
def drill(d=1.5):           # an electric motor under load: smooth hum, no on-off chopping
    t=q(d); f=62*(1+.03*np.sin(PI2*1.7*t)); ph=PI2*np.cumsum(f)/SR; return fade(lp(sum(np.sin(ph*k+k)/k for k in(1,2,3,4,6)),420)*(.82+.18*np.sin(PI2*9*t))*.6+.12*nrm(bp(nz(d),150,600)),.15,.2)
def stamp(): t=q(.5); return boom(.5,130,9)+.5*nrm(bp(nz(.5),800,3500))*np.exp(-t*60)
def rumble(d=2): t=q(d); return fade(nrm(lp(nz(d),120))*(.8+.2*np.sin(PI2*7*t)),.1,.5)
def buzz(): t=q(.5); return fade(lp(np.sign(np.sin(PI2*116*t))*.5+np.sign(np.sin(PI2*123*t))*.3,1800),.01,.08)
def horn(): return sum(fade(x,.02,.1) for x in(brass(57,.7),brass(60,.7),brass(64,.7)))/3
def poof(): t=q(.6); return fade(nrm(bp(nz(.6),200,2500))*np.exp(-t*7),.02,.2)
def party(): t=q(.55); return fade(lp(np.sign(np.sin(PI2*np.cumsum(430+60*np.sin(np.pi*t/.55))/SR))*.4,2600)+.1*nrm(bp(nz(.55),800,3000)),.02,.08)
def deflate(d=1.1): t=q(d); return fade(lp(np.sin(PI2*np.cumsum(520*(.3**(t/d))*(1+.03*np.sin(PI2*9*t)))/SR),1400)*.8+.10*nrm(bp(nz(d),500,2500)),.05,.3)
def wind(d=2): t=q(d); return fade(nrm(bp(nz(d),200,800))*(.6+.4*np.sin(PI2*.7*t)),.3,.4)
def geiger(d=1.2): x=np.zeros(int(d*SR)); k=q(.012); c=np.sin(PI2*1500*k)*np.exp(-k*420)*np.minimum(k/.0008,1); [x.__setitem__(slice(i,i+len(k)),x[i:i+len(k)]+c*.6) for i in np.linspace(.03,.95,int(d*9))*(len(x)-len(k))+R.uniform(-900,900,int(d*9)) for i in [int(max(0,i))]]; return x
FX=dict(boom=boom,clang=clang,scratch=scratch,whoosh=whoosh,riser=riser,fire=fire,sizzle=sizzle,drill=drill,stamp=stamp,rumble=rumble,buzz=buzz,horn=horn,poof=poof,party=party,deflate=deflate,wind=wind,geiger=geiger,
 pop=lambda:sweep(420,1050,.1),blip=lambda:bell(88,.4,9),ding=lambda:bell(84,1.2,4),tick=lambda:np.sin(PI2*1900*q(.035))*np.exp(-q(.035)*120),thud=lambda:boom(.5,120,9),slide=lambda:sweep(900,300,.35,1),up=lambda:sweep(300,1300,.8),
 heart=lambda:np.concatenate([boom(.22,70,14)*.9,boom(.3,60,16)*.6]),snap=lambda:snare(.12),cash=lambda:np.concatenate([bell(91,.09,8),bell(96,.7,6)]),beep=lambda:fade(np.sin(PI2*880*q(.13))),typew=lambda:nrm(bp(nz(.04),1500,6000))*np.exp(-q(.04)*110),sad=lambda:np.concatenate([brass(m,.28) for m in(58,57,56)]+[brass(55,.8)*np.exp(-q(.8)*1.5)]))
# ---- music beds, all original
def bed(add,a,b,style,key=0,bpm=None,g=1):
    if style=='march':        # stern minor oom-pah with a marching snare
        B=60/(bpm or 132); ch=[(45,57,60,64),(45,57,60,64),(50,57,62,65),(40,56,59,64)]; mel=[69,None,69,71,72,None,71,69,74,None,72,71,69,None,None,None,77,None,76,74,72,None,71,69,68,None,71,None,76,None,None,None]
        k=0;t=a
        while t<b-.03:
            c=ch[(k//8)%4]; e=k%8
            if e%4==0: add(t,tuba(c[0]-12+(7 if e==4 else 0)+key),.34*g); add(t,kick(),.34*g)
            if e%4==2: [add(t,pizz(m+key),.10*g) for m in c[1:]]; add(t,snare(),.17*g)
            if e in(5,7,3): add(t,snare(.08),.07*g)
            m=mel[k%32]
            if m: add(t,brass(m+key-12,B*.45),.065*g); add(t,pizz(m+key),.10*g)
            t+=B/2;k+=1
    elif style=='sneaky':     # tiptoe pizzicato for plans and schemes
        B=60/(bpm or 112); mel=[57,None,60,None,59,58,57,None,52,None,56,None,57,None,None,None]; k=0;t=a
        while t<b-.03:
            m=mel[k%16]
            if m: add(t,pizz(m+key),.2*g); add(t,bass(m-12+key),.2*g)
            if k%4==2: add(t,snare(.06),.07*g)
            add(t,hat(),.04*g); t+=B/2;k+=1
    elif style=='drive':      # fast modern beat for numbers and money
        B=60/(bpm or 128); r=[33,33,36,31]; k=0;t=a
        while t<b-.03:
            e=k%16; m=r[(k//16)%4]+key
            if e in(0,3,6,10,12): add(t,sub(m,.32),.30*g)
            if e in(0,8): add(t,kick(),.5*g)
            if e in(4,12): add(t,snare(),.25*g)
            add(t,hat(),(.09 if e%4==2 else .05)*g)
            if e in(0,3,6,9,12,14): add(t,pizz(m+36+[0,3,7,10,12,7][(0,3,6,9,12,14).index(e)],.2),.10*g)
            t+=B/4;k+=1
    elif style=='dread':      # low pulse and pad for tension
        d=b-a; add(a,pad((33+key,40+key,45+key,48+key),d),.05*g); t=a
        while t<b-.05: add(t,bass(33+key,.4),.26*g); t+=60/(bpm or 96)
    elif style=='elegy':      # mock funeral
        t=a; [add(t+i*.42,brass(m+key,.5),.09*g) for i,m in enumerate((57,57,57,53,60,57)) if t+i*.42<b]
AMB=.72        # how far long noises step back while someone speaks
def deess(v,top=.045):       # sharp s-sounds, worst in pitched-up voices, are held to the strength of a normal one
    h=sosfiltfilt(butter(4,4500,'high',fs=SR,output='sos'),v); lev=np.sqrt(np.maximum(0,uniform_filter1d(h**2,int(.008*SR))))+1e-9      # rounding can dip below zero
    return v-h*(1-uniform_filter1d(minimum_filter1d(np.minimum(1,top/lev),int(.006*SR)),int(.006*SR)))
def main(reel):
    reel=Path(reel); J=json.loads((reel/'build/timing.json').read_text(encoding='utf-8')); C=json.loads((reel/'sound.json').read_text(encoding='utf-8')); LN={l['id']:l for l in J['lines']}; D=J['dur']; n=int(D*SR); mus=np.zeros(n); fx=np.zeros(n); amb=np.zeros(n); long=[]; bad=[]
    def T(s):
        if isinstance(s,(int,float)): return float(s)
        m=re.fullmatch(r"(\w+)(\.end)?(?::([\w'\-]+?))?([+-][\d.]+)?",s); 
        if not m or m[1] not in LN and m[1] not in('start','stop'): raise SystemExit(f'sound.json: cannot read the time "{s}"')
        if m[1] in('start','stop'): v=0 if m[1]=='start' else D
        elif m[3]:
            w=[x[1] for x in LN[m[1]]['words'] if m[3].lower() in x[0].lower()]
            if not w: raise SystemExit(f'sound.json: the word "{m[3]}" is not in line {m[1]}')
            v=w[0]
        else: v=LN[m[1]]['t1' if m[2] else 't0']
        return v+float(m[4] or 0)
    def put(b):
        def add(s,x,g=1):
            i=int(s*SR)
            if i<0: x=x[-i:]; i=0
            x=x[:max(0,n-i)]; b[i:i+len(x)]+=x*g
        return add
    for m in C['music']: bed(put(mus),T(m['from']),T(m['to']),m['style'],m.get('key',0),m.get('bpm'),m.get('gain',1))
    holes=[]
    for e in C['fx']:
        a=T(e['at']); d=e.get('dur') or (T(e['to'])-a if 'to' in e else None); g=e.get('gain',.3)
        if d and not e.get('loud'): x=FX[e['fx']](d)*g; put(amb)(a,x); long.append((e['fx'],a,x)); continue      # long noises sit under the voice
        for k in range(e.get('times',1)): put(fx)(a+k*e.get('every',.12),FX[e['fx']](d) if d else FX[e['fx']](),g)
        if e.get('loud'): holes.append((a,a+1.4))
    v,_=sf.read(reel/'build/voice.wav'); v=np.concatenate([v,np.zeros(max(0,n-len(v)))])[:n]; v=deess(v)
    e=sosfilt(butter(1,5,'low',fs=SR,output='sos'),np.abs(v)); duck=1-.62*np.clip(e*9,0,1); fd=1-.35*np.clip(e*9,0,1)
    ad=1-AMB*np.clip(e*14,0,1); talk=e>.02
    for name,a,x in long:                          # a long noise must be smooth, and far below any voice it runs under
        i=int(max(0,a)*SR); y=x[:n-i]*ad[i:i+len(x)]; w=talk[i:i+len(y)]; rms=np.sqrt((x**2).mean())+1e-9
        near=np.sqrt(np.maximum(0,uniform_filter1d(x**2,int(.3*SR))))+.25*rms; pop=(abs(x)/near).max()                # against its own level around that moment
        if pop>8 and abs(x).max()>.07: bad.append(f'{name} at {a:.1f} s crackles (a pop {pop:.0f} times its own level)')
        if w.mean()>.3:
            u=20*np.log10(np.sqrt((y[w]**2).mean())/np.sqrt(((v[i:i+len(y)][w]*1.3)**2).mean()))
            if u>-20: bad.append(f'{name} at {a:.1f} s is too loud under the voice ({u:.0f} dB, should be below -20)')
    for a,b in holes: fd[int(a*SR):int(b*SR)]=1
    for a,b in [(T(x['from']),T(x['to'])) for x in C.get('silence',[])]: g=np.ones(n); g[int(a*SR):int(b*SR)]=0; mus*=uniform_filter1d(g,int(.04*SR))       # short fades, so the cut to silence doesn't click
    L=int(.9*SR); t=q(.9); out=[]
    for c in(0,1):
        ir=np.random.default_rng(9+c).normal(0,1,L)*np.exp(-t*7); ir/=np.sqrt((ir**2).sum()); m=mus*duck; y=m+.14*fftconvolve(m,ir)[:n]; z=fx*fd+amb*ad; z=z+.12*fftconvolve(z,ir)[:n]; out.append(v*1.3+y+z)
    x=np.stack(out,1)
    if not np.isfinite(x).all(): raise SystemExit('The mix contains invalid numbers; nothing was written.')
    top=3.4*np.sqrt((x**2).mean()); need=np.minimum(1,top/(abs(x).max(1)+1e-9)); w=int(.006*SR)            # turn loud moments down smoothly instead of bending the wave
    g=uniform_filter1d(minimum_filter1d(need,2*w+1),w); x=x*g[:,None]; x/=abs(x).max()*1.12; sf.write(reel/'build/mix.wav',x,SR)
    (reel/'build/sound_report.json').write_text(json.dumps(bad),encoding='utf-8'); [print('SOUND PROBLEM',b) for b in bad]
    db=lambda b:round(20*np.log10(b.std()+1e-9),1); print('loudness: voice',db(v*1.3),'music',db(mus*duck),'effects',db(fx*fd))
if __name__=='__main__': main(sys.argv[1])
