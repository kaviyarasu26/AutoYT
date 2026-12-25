"""Schedule original Sound effects from shot actions. Rebuild after each edit."""
from studio import ROOT,ff,save,sp
import re
import numpy as np
import wave

RATE=48000
REEL=ROOT/'music-16s-91296b9bb481.wav'
# Start, end, playback rate, peak dBFS. Cut silence from the recorded reel.
cuts={
 'credit':(.095,.57,1,-16),
 'steps':(1.96,3.85,1,-15),
 'pay':(.212,.415,1.14,-11),
 'hollow':(6.02,6.61,.82,-14),
 'shock':(7.96,8.46,1,-9),
 'drop':(9.97,11.09,1,-12),
 'swipe':(11.98,12.55,1.24,-17),
 'sparkle':(.095,.54,.84,-18),
 'ring':(10.07,11.18,1.13,-18)
}
def cues(shots,total):
    last={}
    result=[]
    def add(t,key):
        if 0<=t<total and t-last.get(key,-10)>1.2:
            result.append((round(t,3),key))
            last[key]=t
    for i,(start,mode,_) in enumerate(shots):
        end=shots[i+1][0] if i+1<len(shots) else total
        if mode in ('story','walk','cash','future','buy') and start>0:
            if i==0 or shots[i-1][1]!=mode:add(start-.17,'swipe')
        actions={
            'hook':('hollow',.72),'walk':('steps',.32),'pay':('credit',.04),
            'buy':('pay',.92),'shock':('shock',0),'empty':('hollow',.03),
            'save':('drop',.56),'skip':('steps',.65),'compare':('drop',.16)
        }
        if mode in actions:
            key,offset=actions[mode]
            if start+offset<end:add(start+offset,key)
    if total>2:
        add(total-1.19,'sparkle')
        add(total-.93,'ring')
    return sorted(result)

def samples(path,options=()):
    b=sp.check_output(['ffmpeg','-v','error',*options,'-i',str(path),'-ar',str(RATE),'-ac','1','-f','f32le','-'])
    return np.frombuffer(b,np.float32)
def effect_track(j,length):
    reel=samples(REEL)
    fx=np.zeros(length,dtype=np.float32)
    events=cues(j['shots'],length/RATE)
    for ts,name in events:
        a,b,speed,db=cuts[name]
        v=reel[round(a*RATE):round(b*RATE)]
        v=np.interp(np.arange(0,len(v),speed),np.arange(len(v)),v)
        v*=10**(db/20)/max(.0001,np.max(np.abs(v)))
        v[:144]*=np.linspace(0,1,144)
        v[-960:]*=np.linspace(1,0,960)
        i=round(ts*RATE)
        n=min(length-i,len(v))
        fx[i:i+n]+=v[:n]
    return fx,events

def mix(d,j,music,total):
    tmp=d/'work'
    tmp.mkdir(exist_ok=True)
    fx,events=effect_track(j,round(total*RATE))
    with wave.open(str(tmp/'effects.wav'),'wb') as out:
        out.setparams((1,2,RATE,0,'NONE',''))
        out.writeframes((np.clip(fx,-1,1)*32767).astype('<i2').tobytes())
    # Lift the bed between phrases, with gentle compression keyed to narration.
    level=max(-34,min(-21,float(j.get('music_lufs',-25.5))))
    # Overlap one bar of the 90 bpm bed to prevent abrupt loops.
    bed=samples(music)
    overlap=min(round(48000*8/3),len(bed)//4)
    step=len(bed)-overlap
    length=round(RATE*total)
    ramp=np.linspace(0,np.pi/2,overlap)
    track=np.empty(length,dtype=np.float32)
    track[:min(length,len(bed))]=bed[:length]
    for pos in range(step,length,step):
        n=min(length-pos,overlap)
        track[pos:pos+n]=track[pos:pos+n]*np.cos(ramp[:n])+bed[:n]*np.sin(ramp[:n])
        end=min(length,pos+len(bed))
        track[pos+n:end]=bed[n:end-pos]
    with wave.open(str(tmp/'bed.wav'),'wb') as out:
        out.setparams((1,2,RATE,0,'NONE',''))
        out.writeframes((np.clip(track,-1,1)*32767).astype('<i2').tobytes())
    del track,bed,fx
    scan=sp.run(['ffmpeg','-hide_banner','-nostats','-i',str(d/'clean.wav'),'-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True)
    match=re.search(r'I:\s*(-?\d+\.\d+) LUFS',scan.stderr.decode(errors='replace').split('Summary:')[-1])
    gain=round(max(-8,min(8,-16-float(match[1]))),2) if match else 0
    if abs(gain)<.5: gain=0
    graph=(f'[1:a]atrim=duration={total},loudnorm=I={level}:TP=-6:LRA=6,aresample=48000,'
        f'afade=t=in:d=0.12,afade=t=out:st={max(0,total-.48)}:d=0.47[bed];'
        f'[0:a]aresample=48000,volume={gain}dB,asplit=2[voice][key];'
        '[bed][key]sidechaincompress=threshold=0.06:ratio=1.4:attack=35:release=360:link=average:detection=rms[bg];'
        '[voice][bg][2:a]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.78:attack=5:release=75:level=false:latency=true[out]')
    dest=tmp/'mix.wav'
    ff('-i',d/'clean.wav','-i',tmp/'bed.wav','-i',tmp/'effects.wav','-filter_complex',graph,'-map','[out]','-ar',RATE,'-ac',2,'-c:a','pcm_s16le',dest)
    save(d/'sound-cues.json',dict(music_lufs=level,voice_gain_db=gain,events=events,bed_seconds=total,loop_step=step/RATE))
    return dest
