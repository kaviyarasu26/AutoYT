from studio import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from math import sin,cos,pi
INK='#192138'; PAPER='#fff9e9'; GOLD='#ffcb39'; GREEN='#46d4ad'; RED='#ff775e'; BLUE='#9582ff'; WHITE='#ffffff'
music=ROOT/'music-112s-5ce9a4dafb50.wav'
def clamp(x):return max(0,min(1,x))
def spring(x):return 1-math.exp(-7*max(x,0))*cos(10*max(x,0))
def pt(x,y):return round(2*x),round(2*y)
def box(x,y,w,h,c,r=10,b=3):
    if w<1 or h<1:return
    g.rounded_rectangle((*pt(x,y),*pt(x+w,y+h)),radius=round(r*2),fill=c,outline=INK,width=round(b*2))
def oval(x,y,w,h,c,b=3):
    g.ellipse((*pt(x-w,y-h),*pt(x+w,y+h)),fill=c,outline=INK,width=round(b*2))
def line(points,c=INK,b=3):
    g.line([pt(*p) for p in points],fill=c,width=round(b*2),joint='curve')
def arc(x,y,w,h,a,z,b=3,c=INK):
    g.arc((*pt(x-w,y-h),*pt(x+w,y+h)),a,z,fill=c,width=round(b*2))
@lru_cache(None)
def font(s,hand):return ImageFont.truetype('comicbd.ttf' if hand else 'seguibl.ttf',s*2)
def txt(x,y,s,size,c=INK,w=440,hand=False):
    size=max(8,int(size))
    while size>8 and font(size,hand).getlength(s)>w*2:size-=1
    g.text(pt(x,y),s,font=font(size,hand),anchor='mm',fill=c)
def coin(x,y,r=22):
    oval(x,y,r,r,GOLD,2.5)
    arc(x,y,r-4,r-4,195,290,2,WHITE)
    txt(x,y-1,'₹',r*1.35)
def spark(x,y,s):
    for i in range(4):
        a=i*pi/2+.2
        line([(x+cos(a)*s*.25,y+sin(a)*s*.25),(x+cos(a)*s,y+sin(a)*s)],INK,2.5)
def wallet(x,y,t):
    box(x-78,y-53,156,101,'#ca7445',16)
    box(x-70,y-48,140,12,INK,5)
    box(x-78,y-26,156,84,'#ec9762',13)
    box(x+19,y-6,63,35,GOLD,11)
    oval(x+39,y+11,5,5,INK)
    for i in range(3):
        f=(t*.85+i/3)%1
        oval(x+15+f*92,y-65-f*82,5,4,INK,1)
        oval(x+10+f*92,y-70-f*82,5,3,WHITE,1)
def savings(x,y,t):
    for side in [-1,1]:box(x+side*37-9,y+31,18,29,'#ff98ac')
    oval(x,y,75,51,'#ff98ac')
    oval(x+65,y+10,22,17,'#ffbed1')
    for a in [58,71]:oval(x+a,y+10,2,4,INK,1)
    oval(x+43,y-9,4,5,INK)
    line([(x+22,y-38),(x+40,y-61),(x+48,y-32)],INK,4)
    line([(x-28,y-39),(x+7,y-39)],INK,5)
    arc(x-74,y-7,13,12,70,335)
    f=(t*1.5)%1
    coin(x-10,y-154+98*f*f,17)
def bars(x,y,t):
    for i in range(4):
        h=(28+i*25)*clamp(t*2-i*.18)
        box(x+i*39,y-h,28,h,GREEN,4)
    line([(x-6,y+2),(x+154,y+2)])
    u=clamp(t*.9)
    a=x+144*u;b=y-50-u*103
    line([(x,y-50),(a,b)],INK,4)
    line([(a-17,b),(a,b),(a-4,b+15)],INK,4)
def top(title,local):
    size=48
    while font(size,False).getlength(title)>900:size-=1
    y=162-15*math.exp(-8*local)
    for dy,color in [(5,INK),(0,GOLD if '40,000' in title or '?' in title else WHITE)]:
        g.text(pt(261,y+dy),title,font=font(size,False),anchor='mm',fill=color,stroke_width=5,stroke_fill=INK)
def caption(s,phase):
    parts=textwrap.wrap(s,21,break_long_words=False)
    for i,v in enumerate(parts):
        y=708+(i-(len(parts)-1)/2)*53+12*math.exp(-phase*18)
        size=31
        while font(size,False).getlength(v)>780 and size>12:size-=1
        w=font(size,False).getlength(v)/2+32
        box(253-w/2+3,y-22+4,w,48,INK,12)
        box(253-w/2,y-22,w,48,GOLD if i==len(parts)-1 else WHITE,12)
        txt(253,y-2,v,size,INK,405,False)
def frame(j,t,total):
    global g
    from world import backdrop
    start,mode,title=next(x for x in reversed(j['shots']) if x[0]<=t)
    im=backdrop(mode,t)
    g=ImageDraw.Draw(im)
    txt(260,87,'H I D D E N   Q U E S T',14,WHITE)
    from acting import draw,transition
    draw(mode,title,t,t-start,j)
    transition(t,start,mode)
    for a,b,s in j['rows']:
        if a<=t<b:
            caption(s,t-a)
            break
    return im
def render_short(d,j,progress=None):
    wav=d/'clean.wav'
    total=duration(wav)
    tmp=d/'work'
    tmp.mkdir(exist_ok=True)
    (d/'english.srt').write_text(__import__('render').subtitles(j['rows'],0),'utf8')
    from editorial import covers
    covers(d,j,total)
    wide=j.get("format")=="long"
    if wide:
        from cinema import frame as paint
    else: paint=frame
    fps=15 if wide else 30
    count=math.ceil(total*fps)
    from soundtrack import mix
    audio=mix(d,j,music,total)
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080' if wide else '1080x1920','-framerate',str(fps),'-i','-','-i',str(audio)]
    graph=['[1:a]anull[a]']
    video='0:v'
    if wide:
        graph.append('[0:v]fps=30[base]')
        video='base'
    extra=0
    if wide and j.get('intro') and (ROOT/'branding/intro.mp4').exists():
        extra=1
        seconds=min(10,j['intro'])
        cmd+=['-i','branding/intro.mp4']
        sub=(d/'english.srt').as_posix()
        graph.extend([f"[2:v]setpts=PTS*{seconds}/10,fps=30,subtitles={sub}:force_style='FontName=Arial,Fontsize=17,Bold=1,MarginV=12',format=yuva420p,fade=t=out:st={seconds-.22}:d=0.2:alpha=1[id]",f'[{video}][id]overlay=eof_action=pass[intro]'])
        video='intro'
    geom='760:650' if wide else '880:640'
    point='550:180' if wide else '80:570'
    for k,(ts,name) in enumerate(j['clips'].items(),2+extra):
        path=ROOT/'clips'/name
        if path.resolve().parent!=ROOT/'clips' or path.suffix.lower()!='.mp4': raise ValueError('Invalid clip')
        cmd+=['-i',str(path)]
        graph.extend([f'[{k}:v]trim=duration=3,scale={geom}:force_original_aspect_ratio=increase,crop={geom},setpts=PTS-STARTPTS+{float(ts)}/TB[c{k}]',f'[{video}][c{k}]overlay={point}:eof_action=pass[v{k}]'])
        video=f'v{k}'
    cmd+=['-filter_complex',';'.join(graph),'-map','0:v' if video=='0:v' else f'[{video}]','-map','[a]','-c:v','h264_nvenc','-pix_fmt','yuv420p','-preset','p4','-rc','vbr','-cq','19','-b:v','3600k','-maxrate','4800k','-bufsize','8M','-c:a','aac','-b:a','160k','-movflags','+faststart',str(tmp/'new.mp4')]
    with sp.Popen(cmd,stdin=sp.PIPE) as proc:
        for i in range(count):
            proc.stdin.write(paint(j,i/fps,total).tobytes())
            if progress and i%max(1,count//5)==0:progress(30+int(54*i/count),'Animating scenes')
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Video render failed')
    if abs(duration(tmp/'new.mp4')-total)>.12:raise ValueError('Duration mismatch')
    ff('-xerror','-i',tmp/'new.mp4','-map','0:v','-map','0:a','-f','null','-')
    ff('-i',tmp/'new.mp4','-vf',f'fps={12/total},scale=384:216,tile=3x4' if wide else f'fps={12/total},scale=180:320,tile=4x3','-frames:v',1,d/'review.jpg')
    (tmp/'new.mp4').replace(d/'video.mp4')
    (d/'dirty').unlink(missing_ok=True)

