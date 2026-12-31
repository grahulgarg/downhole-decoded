"""One command per reel.
  make.py 003            voice -> sound -> pictures -> final film -> cover -> checks -> media/ and calendar.csv
  make.py 003 look       voice and a contact sheet only (seconds, for working on the pictures)
  make.py 003 mix        redo the sound only and keep the pictures (voice must not have changed)
  make.py 003 check      run the checks again on the finished film
Exit code 1 means a check failed: fix it, never post around it."""
import sys, json, subprocess, re, shutil, csv, os
from datetime import datetime, timedelta, timezone
from pathlib import Path
ENG=Path(__file__).resolve().parent; STUDIO=ENG.parent; ROOT=STUDIO.parent; PY=STUDIO/'tools/venv/Scripts/python.exe'; IST=timezone(timedelta(hours=5,minutes=30))
E=dict(os.environ,PYTHONIOENCODING='utf-8')
def run(*a): subprocess.check_call([str(x) for x in a],env=E)
def probe(f): return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)]))
def check(reel,film,S):
    bad=[]; note=[]; T=json.loads((reel/'build/timing.json').read_text(encoding='utf-8')); p=probe(film); v=next(s for s in p['streams'] if s['codec_type']=='video'); d=float(p['format']['duration'])
    if (v['width'],v['height'],v['r_frame_rate'])!=(1080,1920,'30/1'): bad.append(f"picture is {v['width']}x{v['height']} at {v['r_frame_rate']}")
    if not 35<=d<=75: bad.append(f'{d:.0f} s long; aim for 45 to 65')
    if abs(d-T['dur'])>.2: bad.append(f"film is {d:.1f} s but the voice is {T['dur']:.1f} s")
    a=subprocess.Popen(['ffmpeg','-hide_banner','-nostats','-i',str(film),'-map','0:a','-af','ebur128=peak=true','-f','null','-'],stderr=subprocess.PIPE,text=True,encoding='utf-8')
    b=subprocess.Popen(['ffmpeg','-hide_banner','-nostats','-i',str(film),'-map','0:v','-vf','scale=108:192,blackdetect=d=0.12:pix_th=0.05,freezedetect=n=0.0005:d=1.5','-f','null','-'],stderr=subprocess.PIPE,text=True,encoding='utf-8')
    h=subprocess.Popen([str(PY),str(ENG/'listen.py'),str(reel)],stdout=subprocess.PIPE,text=True,encoding='utf-8',env=E)
    raw=subprocess.run(['ffmpeg','-v','error','-i',str(film),'-map','0:v','-vf','scale=54:96,format=gray','-f','rawvideo','-'],capture_output=True).stdout; ea=a.communicate()[1]; eb=b.communicate()[1]
    I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',ea)[-1]); pk=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',ea)[-1])
    if not -15.5<=I<=-12.5: bad.append(f'loudness {I} LUFS; should be about -14')
    if pk>-.5: bad.append(f'sound peaks at {pk} dB; it may crackle')
    bad+=json.loads((reel/'build/sound_report.json').read_text(encoding='utf-8'))
    if 'black_start' in eb: bad.append('black picture: '+', '.join(re.findall(r'black_start:([\d.]+)',eb))+' s')
    for z in re.findall(r'freeze_start: ([\d.]+)',eb): bad.append(f'nothing moves from {float(z):.1f} s')
    # flashes: big swings of overall brightness, up and back down, inside one second (3 a second can harm people with epilepsy)
    n=54*96; m=[sum(raw[i*n:(i+1)*n:7])/len(raw[i*n:(i+1)*n:7])/255 for i in range(len(raw)//n)]; sw=[]; last=0
    for i in range(1,len(m)):
        j=max(0,i-3); g=m[i]-m[j]
        if abs(g)>.18 and (not sw or i-sw[-1][0]>3 or (g>0)!=sw[-1][1]): sw.append((i,g>0))
    for i in range(len(sw)):
        k=[x for x in sw[i:] if x[0]-sw[i][0]<30]
        if len(k)>=6: bad.append(f'flashing too fast at {sw[i][0]/30:.1f} s'); break
    mb=Path(film).stat().st_size/1e6
    if mb>40: bad.append(f'{mb:.0f} MB; GitHub needs it under 40')
    H=json.loads(h.communicate()[0].strip().splitlines()[-1])
    if H['average']<.9 or len(H['unclear'])>3: bad.append('the voices are hard to hear over the music')
    for z in H['unclear']: note.append(f"in the final mix {z['id']} was heard as '{z['heard']}'")
    note.append(f"{mb:.0f} MB, voices {H['average']*100:.0f}% clear in the final mix")
    note.append(f'{d:.1f} s, {I} LUFS, peak {pk} dB, {len(sw)} hard light changes')
    for w in T['warnings']: note.append('listen to '+w)
    ids=set(re.findall(r'^\| (F\d+) \|',(reel/'facts.md').read_text(encoding='utf-8'),re.M)); 
    for l in S['lines']:
        f=l.get('fact')
        if f!='joke' and f not in ids: bad.append(f"line {l['id']} has no source in facts.md (fact {f})")
    used={l.get('fact') for l in S['lines']}
    if len(used-{'joke'})<5: bad.append('fewer than five sourced facts; a viewer should learn more than that')
    J=[l['id'] for l in S['lines'] if l.get('fact')=='joke']
    if len(J)<5: bad.append('fewer than five jokes')
    t0=0; LN={l['id']:l for l in T['lines']}
    for j in J+['END']:
        t=LN[j]['t0'] if j!='END' else T['dur']
        if t-t0>14: note.append(f'no joke between {t0:.0f} and {t:.0f} s')
        t0=t
    cap=(reel/'caption.txt').read_text(encoding='utf-8').strip()
    if len(cap)>2200 or len(re.findall(r'#\w+',cap))>8: bad.append('caption too long or more than 8 hashtags')
    q=reel/'review.md'
    if not q.exists() or 'PASS' not in q.read_text(encoding='utf-8').splitlines()[0]: note.append('review.md does not say PASS yet: watch the sheet and write the review')
    print('\nCHECKS'); [print('  FAIL',x) for x in bad]; [print('  note',x) for x in note]; print('  '+('NOT READY' if bad else 'all automatic checks passed')); return not bad
def main(id_,what='all'):
    reel=next(iter(sorted((STUDIO/'reels').glob(f'{id_}-*'))),None)
    if not reel: raise SystemExit(f'There is no studio/reels/{id_}-... folder.')
    S=json.loads((reel/'script.json').read_text(encoding='utf-8')); R=ENG/'render.mjs'; B=reel/'build'; name=f"{id_}-{S['slug']}"; film=B/'final.mp4'
    if what not in('all','look','mix','check'): raise SystemExit(__doc__)
    if what in('all','look'): run(PY,ENG/'voice.py',reel)
    if what=='look': run('node',R,reel,'strip','2'); return
    if what in('all','mix'):
        ps=[subprocess.Popen([str(x) for x in c],env=E) for c in ([PY,ENG/'sound.py',reel],*([['node',R,reel,'video']] if what=='all' else []),['node',R,reel,'cover'])]
        if any([p.wait() for p in ps]): raise SystemExit('A step failed, see above.')
        m=subprocess.run(['ffmpeg','-hide_banner','-i',str(B/'mix.wav'),'-af','loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json','-f','null','-'],stderr=subprocess.PIPE,text=True,encoding='utf-8').stderr; q=json.loads(m[m.rindex('{'):m.rindex('}')+1])
        run('ffmpeg','-y','-loglevel','error','-i',B/'silent.mp4','-i',B/'mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf','24','-maxrate','8M','-bufsize','16M','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-af',f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={q['input_i']}:measured_TP={q['input_tp']}:measured_LRA={q['input_lra']}:measured_thresh={q['input_thresh']}:offset={q['target_offset']}",'-ar','48000','-c:a','aac','-b:a','160k','-use_editlist','0','-movflags','+faststart',film)
    ok=check(reel,film,S)
    if ok and what in('all','mix'):
        shutil.copy(film,ROOT/f'media/{name}.mp4'); shutil.copy(B/'cover.jpg',ROOT/f'media/{name}.jpg'); shutil.copy(reel/'caption.txt',ROOT/f'captions/{name}.txt'); f=ROOT/'calendar.csv'; rows=list(csv.reader(open(f,encoding='utf-8-sig',newline='')))
        row=next((r for r in rows if r[0]==id_),None)
        if row is None: row=[id_,'','','','','']; rows.append(row)
        if not row[1]:
            last=max([datetime.fromisoformat(r[1]) for r in rows[1:] if r[1] and r[3]],default=datetime.now(IST)); w=(last.astimezone(IST)+timedelta(days=1)).replace(hour=19,minute=0,second=0); lo=datetime.now(IST)+timedelta(hours=1)
            while w<lo: w+=timedelta(days=1)
            row[1]=w.isoformat(timespec='minutes')
        row[2:]=[S['title'],f'media/{name}.mp4',f'media/{name}.jpg',f'captions/{name}.txt']
        with open(f,'w',encoding='utf-8',newline='') as h: csv.writer(h,lineterminator='\n').writerows([rows[0]]+sorted(rows[1:],key=lambda r:r[0]))
        print(f'\nReady for approval: media/{name}.mp4, planned for {row[1]}')
    if not ok: sys.exit(1)
if __name__=='__main__':
    if len(sys.argv)<2: raise SystemExit(__doc__)
    main(*sys.argv[1:3])
