"""Script -> voice.wav + timing.json. Lines are cached, so changing one line re-voices only that line.
Also listens back to every line and reports words that were not said clearly."""
import sys, json, re, hashlib, subprocess, glob, difflib
from pathlib import Path
import numpy as np, soundfile as sf
ENG=Path(__file__).resolve().parent; TOOLS=ENG.parent/'tools'; SR=48000; FPS=30
ONES='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(); TENS='x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
def num(m):
    n=int(m[0])
    if n<20: return ONES[n]
    if n<100: return TENS[n//10]+(' '+ONES[n%10] if n%10 else '')
    if 1100<=n<2000 and n%100: return num([str(n//100)])+' '+num([str(n%100)])
    if n<1000: return ONES[n//100]+' hundred'+(' '+num([str(n%100)]) if n%100 else '')
    if n<10000 and n%1000 and not n%100: return num([str(n//100)])+' hundred'
    if n<100000: return num([str(n//1000)])+' thousand'+(' '+num([str(n%1000)]) if n%1000 else '')
    return m[0]
def norm(s):
    s=re.sub(r'\d+',num,re.sub(r'(?<=\d),(?=\d)','',s)); return re.sub(r"[^a-z0-9 ]","",s.lower().replace('-',' ').replace('meter','metre')).split()
def main(reel,part=None):
    reel=Path(reel); S=json.loads((reel/'script.json').read_text(encoding='utf-8')); out=reel/'build'; cache=out/'cache'; cache.mkdir(parents=True,exist_ok=True)
    k=rec=None
    def tts():
        nonlocal k
        if k is None:
            from kokoro_onnx import Kokoro; k=Kokoro(str(TOOLS/'models/kokoro.onnx'),str(TOOLS/'models/voices.bin'))
        return k
    def asr():
        nonlocal rec
        if rec is None:
            import sherpa_onnx; d=glob.glob(str(TOOLS/'models/asr/*/'))[0].replace('\\','/').rstrip('/')+'/'
            rec=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',joiner=d+'joiner.int8.onnx',tokens=d+'tokens.txt',model_type='nemo_transducer',num_threads=3)
        return rec
    if part is None:
        ps=[subprocess.Popen([sys.executable,__file__,str(reel),str(i)],stdout=subprocess.DEVNULL) for i in range(4)]; [q.wait() for q in ps]
    t=.1; lines=[]; buf=np.zeros(SR*150); warn=[]
    for n_,L in enumerate(S['lines']):
        if part is not None and (n_%4!=part or L['who']=='X'): continue
        if L['who']=='X':
            lines.append(dict(id=L['id'],who='X',t0=round(t,3),t1=round(t+L['gap'],3),text='',words=[],env=[])); t+=L['gap']; continue
        c=S['cast'][L['who']]; sp=L.get('speed',c['speed']); key=hashlib.md5(json.dumps([L['say'],L['show'],c['voice'],sp,c['pitch']]).encode()).hexdigest()[:16]
        w=cache/f'{key}.wav'; j=cache/f'{key}.json'
        if not(w.exists() and j.exists()):
            a,_=tts().create(L['say'],voice=c['voice'],speed=sp,lang='en-gb' if c['voice'][0]=='b' else 'en-us'); raw=cache/f'{key}.raw.wav'; sf.write(raw,a,24000); p=c['pitch']; tr='silenceremove=start_periods=1:start_threshold=-45dB'
            subprocess.check_call(['ffmpeg','-y','-loglevel','error','-i',str(raw),'-af',f'asetrate={int(24000*p)},aresample=48000,atempo={1/p**.8:.4f},{tr},areverse,{tr},areverse,loudnorm=I=-17:TP=-2','-ar','48000','-ac','1',str(w)])
            x,_=sf.read(w); dur=len(x)/SR; st=asr().create_stream()
            y=np.interp(np.arange(0,dur+.6,1/16000),np.arange(len(x))/SR+.3,x,left=0,right=0).astype(np.float32); st.accept_waveform(16000,y); asr().decode_stream(st)
            tk=list(zip(st.result.tokens,st.result.timestamps)); hw=[]
            for a_,b_ in tk:
                if a_.startswith((' ','\u2581')) or not hw: hw.append([a_.strip(' \u2581'),b_-.3])
                else: hw[-1][0]+=a_
            ws=L['show'].split(); cw=[len(re.sub(r'\W','',q))+2+(3 if q[-1] in '.,?!' else 0) for q in ws]; cum=np.cumsum([0]+cw)/sum(cw)*dur
            # word starts: match the words we show to the words heard; fill the gaps by length
            A=[''.join(norm(q)) for q in ws]; B=[''.join(norm(h[0])) for h in hw]; pos=[None]*len(ws)
            for m in difflib.SequenceMatcher(None,A,B,autojunk=False).get_matching_blocks():
                for i in range(m.size): pos[m.a+i]=max(0,hw[m.b+i][1]-.05)
            pos[0]=0 if pos[0] is None else min(pos[0],.1); known=[i for i,v in enumerate(pos) if v is not None]+[len(ws)]; T=[v for v in pos]+[dur]; Cq=list(cum[:-1])+[dur]
            for a_,b_ in zip(known,known[1:]):
                for i in range(a_+1,b_): T[i]=T[a_]+(T[b_]-T[a_])*(Cq[i]-Cq[a_])/max(1e-6,Cq[b_]-Cq[a_])
            score=difflib.SequenceMatcher(None,norm(L['say']),norm(st.result.text)).ratio()
            j.write_text(json.dumps(dict(words=[[q,round(float(z),3)] for q,z in zip(ws,T)],heard=st.result.text,score=round(score,2))),encoding='utf-8')
        x,_=sf.read(w); m=json.loads(j.read_text(encoding='utf-8')); m['score']=difflib.SequenceMatcher(None,''.join(norm(L['say'])),''.join(norm(m['heard']))).ratio(); dur=len(x)/SR; i=int(t*SR); r_=np.ones(len(x)); k_=int(.006*SR); r_[:k_]=np.linspace(0,1,k_); r_[-2*k_:]=np.linspace(1,0,2*k_); buf[i:i+len(x)]+=x*r_*L.get('gain',1); n=SR//FPS
        env=[round(float(min(1,5.2*np.sqrt((x[q*n:(q+1)*n]**2).mean()))),2) for q in range(max(1,len(x)//n))]
        print(f"{L['id']} {t:6.2f} {dur:5.2f} {m['score']:.2f} | {m['heard']}")
        if m['score']<.8: warn.append(f"{L['id']}: said '{L['say']}', heard '{m['heard']}'")
        lines.append(dict(id=L['id'],who=L['who'],t0=round(t,3),t1=round(t+dur,3),text=L['show'],words=[[q,round(t+z,3)] for q,z in m['words']],env=env)); t+=dur+L['gap']
    if part is not None: return
    dur=round(t*FPS)/FPS; sf.write(out/'voice.wav',buf[:int(dur*SR)],SR)
    (out/'timing.json').write_text(json.dumps(dict(dur=dur,fps=FPS,cast=S['cast'],lines=lines,warnings=warn)),encoding='utf-8'); print('total',dur); [print('CHECK',w) for w in warn]
if __name__=='__main__': main(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else None)
