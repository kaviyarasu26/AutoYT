import json, subprocess as sp, os, re, sys, math, textwrap
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
assets=ROOT.parent/'utilities'
def ff(*args):
    sp.run(['ffmpeg','-nostdin','-loglevel','error','-y',*map(str,args)],check=True)
def duration(p):
    return float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
def save(p,data):
    tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
    tmp.replace(p)
def read(p):
    return json.loads(p.read_text('utf8'))
def recognize(p,task='translate'):
    return json.loads(sp.check_output(["node","speech.mjs",p,task]).splitlines()[-1])
def prepare(d):
    d.mkdir(parents=True,exist_ok=True)
    src=ROOT.parent/'smple audio/FirstFull_Video.mp3' if d.name=='sample' else d/'source.audio'
    wav=d/'clean.wav'
    ff('-i',src,'-vn','-ac',1,'-af','highpass=f=70,afftdn=nr=7:nf=-45,silenceremove=stop_periods=-1:stop_duration=1.4:stop_threshold=-48dB:stop_silence=0.55:window=0.05,loudnorm=I=-16:TP=-1.5:LRA=10','-ar',48000,wav)
    rows=list(recognize(wav))
    if not rows: raise ValueError('No speech detected')
    save(d/'timeline.json',dict(rows=rows,title='Hidden Quest',clips={},intro=10,thumb=1))
if __name__=='__main__' and sys.argv[1]=='prepare':
    prepare(Path('jobs/sample'))

