"""Listens to the finished film the way a viewer does: music and effects included. Prints the lines it could not make out."""
import sys, json, subprocess, difflib, numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent)); from voice import norm, TOOLS
def main(reel):
    import sherpa_onnx
    reel=Path(reel); T=json.loads((reel/'build/timing.json').read_text(encoding='utf-8')); S={l['id']:l for l in json.loads((reel/'script.json').read_text(encoding='utf-8'))['lines']}
    raw=subprocess.run(['ffmpeg','-v','error','-i',str(reel/'build/final.mp4'),'-map','0:a','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout; x=np.frombuffer(raw,np.float32)
    d=next((TOOLS/'models/asr').glob('*/')); f=lambda n:str(d/n)
    rec=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f('encoder.int8.onnx'),decoder=f('decoder.int8.onnx'),joiner=f('joiner.int8.onnx'),tokens=f('tokens.txt'),model_type='nemo_transducer',num_threads=6)
    L=[l for l in T['lines'] if l['who']!='X']; bad=[]; tot=0
    for l in L:
        a=x[max(0,int((l['t0']-.12)*16000)):int((l['t1']+.12)*16000)]; st=rec.create_stream(); st.accept_waveform(16000,np.concatenate([np.zeros(4800,np.float32),a,np.zeros(4800,np.float32)])); rec.decode_stream(st)
        want,got=''.join(norm(S[l['id']]['say'])),''.join(norm(st.result.text)); r=difflib.SequenceMatcher(None,want,got).ratio(); tot+=r
        if r<.8: bad.append({'id':l['id'],'said':S[l['id']]['say'],'heard':st.result.text.strip(),'score':round(r,2)})
    print(json.dumps({'average':round(tot/len(L),3),'unclear':bad}))
if __name__=='__main__': main(sys.argv[1])
