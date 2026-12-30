import numpy as np, soundfile as sf, subprocess, json, re
from kokoro_onnx import Kokoro
import sherpa_onnx, glob
# who: (voice, speed, pitch)
V={'N':('bm_george',1.12,1.0),'P':('bf_emma',1.08,1.06),'K':('am_puck',1.1,1.42),'D':('am_michael',1.05,1.30),'G':('am_fenrir',.95,.84)}
# id, who, spoken text, on-screen text, gap after
L=[
('a1','N',"Oil companies spend millions building a perfect steel pipe.","Oil companies spend millions building a perfect steel pipe.",.12),
('a2','N',"And then, they shoot it.","And then they SHOOT it.",.12),
('a3','P',"Excuse me... what?!","Excuse me, WHAT?!",.2),
('b0','N',"On purpose. Here's why.","On purpose. Here's why.",.25),
('b1','N',"Oil does not sit in a big underground lake.","Oil does NOT sit in a big underground lake.",.35),
('b2','N',"It's stuck inside rock, in tiny gaps, like a metro at nine a.m.","It's stuck inside rock, in tiny gaps, like a metro at 9 a.m.",.1),
('b3','K',"Ow! That's my elbow!","Ow! That's my elbow!",.15),
('b4','D',"We are liquid, Kevin.","We are liquid, Kevin.",.6),
('c1','N',"So we drill down, two kilometres or more.","So we drill down, two kilometres or more.",.12),
('c2','N',"Then we line the hole with steel and cement, so it won't collapse or leak.","Then we line the hole with steel and cement, so it won't collapse or leak.",.2),
('c3','K',"Hi! Can we come in?","Hi! Can we come in?",.15),
('c4','P',"No.","No.",.55),
('c5','N',"Congratulations. We have built a two kilometre straw, with no hole in it.","Congratulations. We have built a 2 km straw with NO HOLE in it.",1.5),
('d1','N',"So we send down this guy. The perforating gun.","So we send down this guy. The perforating gun.",.25),
('d2','G',"Somebody order some holes?","Somebody order some holes?",.35),
('d3','N',"It fires jets of metal at about twenty times the speed of sound.","It fires jets of metal at about 20 times the speed of sound.",.15),
('d4','P',"Wait, wait, wait! Can we talk about this?","Wait, wait, wait! Can we talk about this?",.12),
('e0','X',"","",2.5),
('e1','N',"Straight through the steel, the cement, and the rock.","Straight through the steel, the cement and the rock.",.5),
('e2','K',"Guys... is that a door?","Guys... is that a DOOR?",.35),
('e3','D',"Run!","RUUUN!",.75),
('f1','N',"The oil is under huge pressure, so it rushes in, and up it goes.","The oil is under huge pressure, so it rushes in, and up it goes.",.5),
('f2','N',"Then a refinery turns it into petrol, plastic, and even your phone case.","Then a refinery turns it into petrol, plastic and even your phone case.",.15),
('f3','K',"Mom! I'm famous!","Mom! I'm famous!",.3),
('g1','N',"That's perforation. No holes, no oil.","That's perforation. No holes, no oil.",.2),
('g2','P',"I am telling H R.","I'm telling HR.",.3),
('g3','N',"And that is exactly why...","And that's exactly why...",.05),
]
if __name__=='__main__':
    k=Kokoro('kokoro.onnx','voices.bin'); d=glob.glob('asr/*')[0]+'/'
    rec=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',joiner=d+'joiner.int8.onnx',tokens=d+'tokens.txt',model_type='nemo_transducer',num_threads=2)
    SR=48000; t=.12; out=[]; buf=np.zeros(SR*110)
    for id_,w,say,show,gap in L:
        if w=='X': out.append(dict(id=id_,who=w,t0=t,t1=t+gap,text='',words=[])); t+=gap; continue
        v,s,p=V[w]; s=.62 if id_=='e3' else s; a,_=k.create(say,voice=v,speed=s,lang='en-gb' if v[0]=='b' else 'en-us')
        sf.write('t.wav',a,24000)
        subprocess.check_call(f"ffmpeg -y -loglevel error -i t.wav -af asetrate={int(24000*p)},aresample=48000,atempo={1/p**.8:.4f},silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-17:TP=-2 -ar 48000 -ac 1 u.wav",shell=True)
        x,_=sf.read('u.wav'); dur=len(x)/SR
        st=rec.create_stream(); y=np.interp(np.arange(0,dur+.6,1/16000),np.arange(len(x))/SR+.3,x,left=0,right=0).astype(np.float32); st.accept_waveform(16000,y); rec.decode_stream(st)
        tk=[(a_,b_-.3) for a_,b_ in zip(st.result.tokens,st.result.timestamps)]
        ws=show.split(); cw=[len(re.sub(r'\W','',q))+2+(3 if q[-1] in '.,?!' else 0) for q in ws]; c=np.cumsum([0]+cw)/sum(cw)
        # word starts: from the recogniser when the counts agree, by length otherwise
        hs=[b_ for a_,b_ in tk if a_.startswith((' ','▁'))]; ok=len(hs)==len(ws)
        W=[max(0,h-.05) for h in hs] if ok else [c_*dur for c_ in c[:-1]]
        print(f"{id_} {t:6.2f} {dur:5.2f} {'ts' if ok else '--'} | {st.result.text}")
        i=int(t*SR); buf[i:i+len(x)]+=x
        out.append(dict(id=id_,who=w,t0=t,t1=t+dur,text=show,words=[[q,round(t+z,3)] for q,z in zip(ws,W)])); t+=dur+gap
    print('total',t); sf.write('voice.wav',buf[:int((t+.05)*SR)],SR); json.dump(dict(lines=out,dur=t),open('voice.json','w'),indent=0)
