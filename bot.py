import time,requests,hashlib,secrets,shutil
from datetime import datetime,timedelta,timezone
from render import *
import channel
IST=timezone(timedelta(hours=5,minutes=30))
HELP="""Send audio (up to 19 MB) to start a new project.
/sampleShot • Short
/sample • Full video
/jobs • /open • /preview • /covers • /review
/edit then a voice note for a correction, or send text:
1:25 caption Your replacement line
1:25 clip comedy
/intro 5 • /title New title • /headline New thumbnail text
/thumb 2 • /undo • /clips
/approve CODE • /schedule CODE YYYY-MM-DD HH:MM (IST)
/publish CODE • /report
Send /cancel to leave voice edit mode. /stop shuts down the bot."""
def tg(method,files=None,**data):
    r=requests.post(base+method,data=data,files=files,timeout=180)
    if not r.ok: raise RuntimeError('Telegram '+method+' failed '+str(r.status_code))
    return r.json()['result']
def say(s):
    return tg('sendMessage',chat_id=owner,text=s[:4000])
class Progress:
    def __init__(self):
        self.mid=None
    def __call__(self,n,label):
        text=f"🎬 {label}\n{'▰'*(n//10)}{'▱'*(10-n//10)} {n}%"
        try:
            if self.mid is None:
                self.mid=say(text)['message_id']
            else:
                tg('editMessageText',chat_id=owner,message_id=self.mid,text=text)
        except (RuntimeError,requests.RequestException,TypeError,KeyError):
            pass
def send(k,p,caption):
    with p.open('rb') as f:
        tg('send'+k.capitalize(),files={k:f},chat_id=owner,caption=caption)
def fingerprint(d):
    h=hashlib.sha256()
    for p in [d/'video.mp4',d/'timeline.json',d/f"thumb{read(d/'timeline.json')['thumb']}.jpg"]:
        with p.open('rb') as f:
            for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
def review_notes(j):
    if not j.get('shots'):return 'Render first for a pacing check.'
    notes=[]
    def note(t,s):
        notes.append(f'{int(t)//60}:{int(t)%60:02} {s}')
    for a,b,s in j['rows']:
        if (b-a)<.75 or len(s)>21*(b-a):note(a,'Give the caption more time.')
    start=0
    last=None
    for a,mode,title in j['shots']+[[j['rows'][-1][1],None,'']]:
        if mode!=last:
            if a-start>(5 if j.get('format')=='short' else 8) and last not in ('budget','buffer','outro'):note(start,'Consider a cut or a new action.')
            start=a
            last=mode
    if len(set(m for _,m,_ in j['shots']))<3:note(0,'Vary the scene types.')
    score=max(0,10-len(notes))
    return f'Automated pacing check {score}/10 · one point off per flag\n'+('\n'.join(notes[:8]) or 'No timing flags. Review acting and meaning manually.')
def preview(d,progress=None):
    if (d/'dirty').exists(): raise ValueError('Render incomplete. Use /retry.')
    (d/'review.json').unlink(missing_ok=True)
    work=d/'work'
    work.mkdir(exist_ok=True)
    video=d/'video.mp4'
    j=read(d/'timeline.json')
    bar=progress or Progress()
    bar(90,'Sending preview')
    send('photo',d/f"thumb{j['thumb']}.jpg",f"🖼️ Your thumbnail · {j['thumb']} of 3  /covers")
    short=j.get('format')=='short'
    direct=video.stat().st_size<48_000_000
    if direct: send('video',video,'🎥 Your Short' if short else '🎥 Your video')
    for start in ([] if direct else range(0,math.ceil(duration(video)),540)):
        p=work/'preview.mp4'
        if start==0 and duration(video)<=540 and p.exists() and p.stat().st_mtime>video.stat().st_mtime and 0<p.stat().st_size<48_000_000 and abs(duration(p)-duration(video))<.15:
            send('video',p,'🎥 Full video · review copy' if not short else '🎥 Short preview')
            continue
        ff('-ss',start,'-i',video,'-t',540,'-vf','scale=540:960' if short else 'scale=960:540','-c:v','h264_nvenc','-b:v','510k','-maxrate','550k','-bufsize','1000k','-c:a','aac','-b:a','80k','-movflags','+faststart',p)
        send('video',p,f'🎥 Full video · review from {start//60:02}:00' if not short else '🎥 Short preview')
    code=secrets.token_hex(4)
    save(d/'review.json',dict(code=code,approved=False,digest=fingerprint(d)))
    bar(100,'Complete ✅')
    check='\n📋 /review for automated timing checks' if j.get('shots') else ''
    say(f"🎉 Ready for review!\n{j['title']}{check}\n\n✏️ /edit   ✅ /approve_{code}\n📋 /details")
def correction(j,text):
    lower=text.lower()
    for field in ['title','headline','description']:
        if lower.startswith('/'+field+' '):
            value=text.split(maxsplit=1)[1]
            if len(value)>100 or '<' in value or '>' in value: raise ValueError('Use 1–100 characters without angle brackets.')
            j[field]=value
            return
    if 'intro' in lower or 'thumb' in lower:
        field='intro' if 'intro' in lower else 'thumb'
        m=re.search(r'\b(\d+)\b',lower)
        if not m: raise ValueError('Use /intro 0–10 or /thumb 1–3.')
        x=int(m[1])
        if x not in (range(11) if field=='intro' else range(1,4)): raise ValueError('Outside range')
        j[field]=x
        return
    m=re.search(r'(\d+):([0-5]\d)',text)
    if not m:
        m=re.search(r'(\d+)\s*minutes?\D{0,15}(\d+)\s*seconds?',lower)
    if not m: raise ValueError('Include a time such as 1:25. See /help.')
    t=int(m[1])*60+int(m[2])-(0 if j.get('format')=='long' else j['intro'])
    if not 0<=t<=j['rows'][-1][1]: raise ValueError('Time outside narration')
    if 'caption' in lower:
        s=text[lower.index('caption')+7:].strip(' :')
        if not s or len(s)>160: raise ValueError('Include a short replacement caption.')
        min(j['rows'],key=lambda r: max(r[0]-t,t-r[1],0))[2]=s
    elif 'clip' in lower or 'reaction' in lower:
        if 'remove' in lower:
            j['clips'].pop(str(t),None)
            return
        matches=[p for p in Path('clips').glob('*.mp4') if p.stem.lower() in lower]
        if len(matches)!=1: raise ValueError('Specify one local MP4 stem from /clips.')
        j['clips'][str(t)]=matches[0].name
    else: raise ValueError('Unknown action. See /help.')
def suggest():
    now=datetime.now(IST)
    times=[(now+timedelta(days=i)).replace(hour=19,minute=30,second=0,microsecond=0) for i in range(1,4)]
    return 'Experimental evening slots (IST)\n'+'\n'.join(t.strftime('%a %Y-%m-%d %H:%M') for t in times)
def auto_plan(j):
    words=' '.join(x[2] for x in j['rows']).lower()
    j['series']='Personal finance' if re.search('salary|invest|debt|savings',words) else 'Book notes' if 'book' in words else 'Self improvement'
    j['title']=next((s[:90] for _,_,s in j['rows'] if len(s)>20),'Hidden Quest').replace('<','').replace('>','')
    j['chapters']=[]
    used=set()
    for t in range(0,int(j['rows'][-1][1]),24):
        block=' '.join(s for a,b,s in j['rows'] if a<t+24 and b>t)
        terms=[x for x in re.findall('[a-z]{5,}',block.lower()) if x not in 'their about because these where there would could which going should other people think really'.split()]
        terms=list(dict.fromkeys(sorted(terms,key=terms.count,reverse=True)))
        j['chapters'].append([t,j['series'],*[x.title() for x in terms[:4]]])
        for p in Path('clips').glob('*.mp4'):
            if p.name in used: continue
            tags=p.stem.lower().split('_')
            context={'debt':'stress','salary':'payday','unexpected':'shock','mistake':'reaction','sleep':'tired','expense':'wallet'}
            if set(tags)&(set(terms)|{context.get(x) for x in terms}):
                j['clips'][str(t)]=p.name
                used.add(p.name)
                break
def handle(m,state):
    text=m.get('text','').strip()
    parts=text.split(maxsplit=1)
    cmd=parts[0].split('@',1)[0].lower() if parts else ''
    args=parts[1] if len(parts)>1 else ''
    if cmd in ('/short','/sampleshot','/sample'):
        job='sample' if cmd=='/sample' else '1'
        state.update(job=job,edit=False)
        return preview(Path('jobs')/job)
    if re.fullmatch('/approve_[0-9a-f]{8}',cmd):
        cmd,args='/approve',cmd[9:]
        matches=[p.parent.name for p in Path('jobs').glob('*/review.json')
                 if re.fullmatch(r'sample|[0-9]+',p.parent.name) and read(p).get('code')==args]
        if len(matches)!=1: raise ValueError('Review expired. Request a fresh /preview.')
        state.update(job=matches[0],edit=False)
    if re.fullmatch(r'/open_[0-9]+',cmd):
        cmd,args='/open',cmd[6:]
    if cmd in ['/start','/help']: return say(HELP)
    if cmd=='/jobs' or (cmd=='/open' and not args):
        names=sorted((x.parent.name for x in Path('jobs').glob('*/timeline.json')
                      if re.fullmatch('sample|[0-9]+',x.parent.name)),reverse=True)
        if not names: return say('No projects yet. Send an audio recording to start.')
        if cmd=='/jobs' or len(names)>1:
            return say('Tap a project to open it:\n'+'\n'.join('/sample' if name=='sample' else '/open_'+name for name in names))
        args=names[0]
    if cmd=='/clips': return say(', '.join(p.stem for p in Path('clips').glob('*.mp4')) or 'No approved local clips.')
    if cmd=='/cancel':
        state['edit']=False
        return say('Voice edit mode off.')
    if cmd=='/open':
        if not re.fullmatch('sample|[0-9]+',args) or not (Path('jobs')/args/'timeline.json').exists(): return say('Project unavailable. Tap /jobs to choose one.')
        state.update(job=args,edit=False)
        return say('Selected '+args+'. Send /preview.')
    d=Path('jobs')/state.get('job','sample')
    tl=d/'timeline.json'
    rev=d/'review.json'
    media=m.get('voice') or m.get('audio') or m.get('document')
    if media:
        if media.get('file_size',0)>19000000: raise ValueError('Use a recording under 19 MB.')
        editing=state.pop('edit',False)
        if not editing:
            d=Path('jobs')/str(m['message_id'])
            d.mkdir(exist_ok=False)
            state['job']=d.name
            tl=d/'timeline.json'
        dest=d/('instruction.audio' if editing else 'source.audio')
        f=tg('getFile',file_id=media['file_id'])
        r=requests.get('https://api.telegram.org/file/bot'+key+'/'+f['file_path'],timeout=120)
        r.raise_for_status()
        dest.write_bytes(r.content)
        if not editing:
            bar=Progress()
            bar(10,'Creating your video')
            prepare(d)
            bar(20,'Planning scenes')
            j=read(tl)
            auto_plan(j)
            from editorial import plan
            plan(j,duration(d/'clean.wav')<=90)
            save(tl,j)
            render(d,bar)
            return preview(d,bar)
        text=' '.join(x[2] for x in recognize(dest))
        say('Interpreted as '+text)
    if not tl.exists(): return say(HELP)
    j=read(tl)
    up=d/'upload.json'
    if cmd=='/review':return say(review_notes(j))
    if cmd=='/details': return say(j['title']+'\n'+j.get('description',''))
    if cmd=='/covers':
        for i in (1,2,3): send('photo',d/f'thumb{i}.jpg',f'🖼️ Option {i} · /thumb {i}')
        return
    if cmd=='/report' and up.exists(): return say(channel.report(read(up)['id']))
    if cmd=='/preview': return preview(d)
    if cmd=='/retry' and not up.exists():
        rev.unlink(missing_ok=True)
        render(d)
        return preview(d)
    if cmd in ['/approve','/publish','/schedule']:
        if not rev.exists(): raise ValueError('Send /preview first.')
        review=read(rev)
        code,_,date=args.partition(' ')
        if code!=review['code'] or review['digest']!=fingerprint(d): raise ValueError('Review code invalid or expired.')
        if cmd=='/approve':
            review['approved']=True
            save(rev,review)
            return say(suggest()+f'\n/schedule {code} YYYY-MM-DD HH:MM\nor /publish {code}')
        if not review['approved']: raise ValueError('Approve this version first.')
        when=None
        if cmd=='/schedule':
            dt=datetime.strptime(date,'%Y-%m-%d %H:%M').replace(tzinfo=IST)
            if dt<datetime.now(IST)+timedelta(minutes=15): raise ValueError('Choose at least 15 minutes ahead.')
            when=dt.astimezone(timezone.utc).isoformat()
        if up.exists() and read(up).get('submitted'): raise ValueError('Already submitted.')
        vid=channel.publish(d,j,when)
        save(up,dict(id=vid,submitted=True))
        rev.unlink(missing_ok=True)
        return say('Submitted https://youtu.be/'+vid)
    if up.exists(): raise ValueError('Upload already started. Editing locked.')
    if cmd=='/edit':
        state['edit']=True
        return say('Next voice note is a correction. Example: intro 5 seconds. /cancel to exit.')
    state['edit']=False
    if cmd=='/undo':
        if not (d/'previous.json').exists(): raise ValueError('No previous version.')
        j=read(d/'previous.json')
    else:
        correction(j,text)
        if j.get('automatic') and 'caption' in text.lower():
            from editorial import plan
            title,opening=j['title'],j['intro']
            plan(j,j['format']=='short')
            j['title'],j['intro']=title,opening
        if j.get('format')=='short' and j['intro']: raise ValueError('Shorts start directly with your voice.')
    rev.unlink(missing_ok=True)
    save(d/'previous.json',read(tl))
    (d/'dirty').touch()
    save(tl,j)
    bar=Progress()
    bar(10,'Applying changes')
    render(d,bar)
    preview(d,bar)

def cleanup(d):
    work=d/'work'
    if d.resolve().parent!=(ROOT/'jobs').resolve() or work.resolve()!=d.resolve()/'work': raise ValueError('Unexpected working folder')
    if work.exists():
        for p in work.iterdir():
            if re.fullmatch(r'\d{4,}\.jpg|preview\.mp4|new\.mp4|effects\.wav|bed\.wav|mix\.wav|listen\.wav',p.name) and p.is_file(): p.unlink()
    for name in ('clean.wav','instruction.audio'): (d/name).unlink(missing_ok=True)
def tick():
    for p in Path('jobs').glob('*/upload.json'):
        u=read(p)
        if not u.get('submitted') or u.get('next',0)>time.time(): continue
        s=channel.status(u['id'])['status']
        if s['privacyStatus']!='public' or s['uploadStatus']!='processed': continue
        if not u.get('clean'):
            cleanup(p.parent)
            u['clean']=True
        say(channel.report(u['id']))
        u['next']=time.time()+[3600,82800,86400,432000,604800][min(4,u.get('count',0))]
        u['count']=u.get('count',0)+1
        save(p,u)
def configure():
    global key,owner,base
    cfg=read(Path('private/telegram.json'))
    key=cfg['token']
    owner=int(cfg['owner'])
    base='https://api.telegram.org/bot'+key+'/'

def work(inbox):
    from queue import Empty
    configure()
    statefile=Path('private/state.json')
    state=read(statefile) if statefile.exists() else {}
    nextcheck=0
    while True:
        try:
            if time.time()>nextcheck:
                nextcheck=time.time()+600
                tick()
            m=inbox.get(timeout=2)
        except Empty:
            continue
        except Exception as e:
            print('Report error',type(e).__name__)
            continue
        try:
            handle(m,state)
        except Exception as e:
            try: say(str(e)[:180] if type(e)==ValueError else 'Could not finish: '+type(e).__name__+'. Check /help.')
            except Exception: print('Delivery error')
        finally:
            save(statefile,state)

def receive(m,inbox):
    if m.get('from',{}).get('id')!=owner or m.get('chat',{}).get('id')!=owner:
        return True
    if m.get('text','').strip().lower().split('@',1)[0]=='/stop':
        return False
    try: say('Work in progress...') 
    except (RuntimeError,requests.RequestException): pass
    inbox.put(m)
    return True

def shutdown(child):
    if child.is_alive():
        if os.name=='nt':
            sp.run(['taskkill.exe','/PID',str(child.pid),'/T','/F'],capture_output=True)
        if child.is_alive(): child.terminate()
    child.join(5)

def listen():
    from multiprocessing import Process,Queue
    configure()
    cursor=Path('private/offset.json')
    old=Path('private/state.json')
    offset=read(cursor) if cursor.exists() else (read(old).get('offset',0) if old.exists() else 0)
    inbox=Queue()
    inbox.cancel_join_thread()
    child=Process(target=work,args=(inbox,))
    child.start()
    try:
        while child.is_alive():
            try:
                for u in tg('getUpdates',offset=offset,timeout=20):
                    offset=u['update_id']+1
                    save(cursor,offset)
                    if not receive(u.get('message',{}),inbox):
                        shutdown(child)
                        try: say('Bot stopped. Open Start YT.cmd to restart.')
                        except Exception: pass
                        return
            except (requests.RequestException,RuntimeError) as e:
                print(type(e).__name__)
                time.sleep(4)
    finally:
        if child.is_alive(): shutdown(child)
        inbox.close()

if __name__=='__main__':
    # Keep a second launcher from racing the running owner listener.
    if os.name=='nt':
        import msvcrt
        instance=open('private/listener.lock','a+b')
        instance.seek(0)
        try: msvcrt.locking(instance.fileno(),msvcrt.LK_NBLCK,1)
        except OSError: sys.exit('YT is already running.')
    listen()
