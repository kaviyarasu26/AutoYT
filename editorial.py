"""Transcript-based story and cover choices. No job IDs or per-video timestamps."""
import re,textwrap
from collections import Counter
from pathlib import Path
from PIL import Image,ImageDraw
import shorts as art
from shorts import INK,GOLD,WHITE,RED,GREEN,txt,box,oval,line,coin,pt,font,wallet
from acting import actor
from world import gradient,skyline

def amount(text):
    m=re.search(r'(?:₹\s*|(?:INR|Rs\.?)\s*)(\d[\d,]*\d|\d)|\b(\d{1,3}(?:,\d{2,3})+|\d{4,})\b',text,re.I)
    return '₹'+(m[1] or m[2]) if m else ''

def brief(j):
    rows=j['rows']
    transcript=' '.join(r[2] for r in rows)
    money=Counter(amount(s) for _,_,s in rows if amount(s) and re.search('salary|earn|payday|income',s,re.I))
    pay=money.most_common(1)[0][0] if money else ''
    q=[]
    for a,b,s in rows:
        for part in re.findall(r'[^.!?]*\?',s):
            part=part.strip(' “”"')
            part=re.sub(r'^.*?[“"]','',part)
            if 10<=len(part)<=54 and not re.search('shall we|today|your name|next video|usually do',part,re.I):
                score=3*bool(re.search('salary|money|save|debt|habit|invest',part,re.I))+2*bool(re.search('why|where|how',part,re.I))+(a<60)
                q.append((score,-a,part))
    best=max(q,default=(0,0,''))[2]
    label=j.get('series','Hidden Quest').split('/')[0].strip().title()
    if not best:
        if pay: best=f'Where does {pay} go?'
        elif re.search(r'\b(debt|EMI)\b',transcript,re.I): best='What does debt cost?'
        elif re.search(r'\b(savings?|save)\b',transcript,re.I): best='How can you save more?'
        elif re.search('habit|routine',transcript,re.I): best='Which habit sticks?'
        else:
            terms=Counter(re.findall(r'\b[a-z]{5,}\b',transcript.lower()))
            for w in 'there their little thing going because would should where about which every never everythink something think today hello really before after'.split():terms.pop(w,None)
            best=('Why '+terms.most_common(1)[0][0]+' matters') if terms else label+' explained'
    if j.get('headline'):best=j['headline']
    alt='Same pay. What changed?' if pay and re.search('both|same salary',transcript,re.I) else label+' explained'
    return pay,[best,alt,next((s for _,_,s in sorted(q,reverse=True) if s!=best and s!=alt),'Where does it go?' if pay else j['title'][:45])]

def plan(j,short):
    j.update(format='short' if short else 'long',intro=0,shots=[],automatic=True)
    rules=[
        ('skip','avoid|unnecessary|impulse|skip','Think twice'),('shock','unexpected|emergency|accident|repair','Unexpected costs'),
        ('empty','nothing left|broke|empty|no savings','Month end'),('walk','friends|walking',''),
        ('buy','buy|shopping|purchase|orders','Spending'),('debt','debt|loan|credit|emi|repay','Borrowing'),
        ('grow','invest|compound|returns?|growth','Investing'),('save','sav(e|ing)|fund|reserve','Savings'),
        ('ledger','track|budget|expenses?|record|statement','Track spending'),('years','years|future','Looking ahead'),
        ('pay','salary|payday|income|earn','Payday'),('story','book|story|read|chapter','Book notes'),
        ('compare','different|compare|choices','Choices'),('goals','goal|purpose|target','Your goals'),
        ('habit','habit|routine|daily|discipline','Small steps'),('challenge','challenge|comment|subscribe','Your turn')]
    for a,b,s in j['rows']:
        if j['shots'] and a-j['shots'][-1][0]<(2.1 if short else 3.3):continue
        mode,title=next(((mode,title) for mode,regex,title in rules if re.search(regex,s,re.I)),('idea',''))
        if not title:
            words=re.findall(r'[A-Za-z]{4,}',s)
            title=max(words,key=len,default='Hidden Quest').capitalize()
        if j['shots'] and mode==j['shots'][-1][1]:
            mode='idea'
        start=a if j['shots'] else 0
        j['shots'].append([start,mode,title])
    if not short:
        from cinema import curate
        curate(j)
    j['amount']=brief(j)[0]
    j['title']=brief(j)[1][0].replace('<','').replace('>','')[:95]
    j['intro']=0
    j['description']=j.get('series','Hidden Quest')+' • Hidden Quest'
    if short:j['title']+=' #Shorts'

def stroke(x,y,s,size,width,color):
    size=int(size)
    while size>10 and font(size,False).getlength(s)>width*2:size-=1
    for off,fill in [(5,INK),(0,color)]:
        art.g.text(pt(x,y+off),s,font=font(size,False),fill=fill,stroke_width=7,stroke_fill=INK,anchor='mm')

def covers(d,j,total):
    pay,hooks=brief(j)
    short=j.get('format')=='short'
    jmoney=pay or ('₹' if any(re.search('salary|budget|money',s,re.I) for a,b,s in j['rows']) else '')
    for k,hook in enumerate(hooks,1):
        im=gradient(((0,['#181d4e','#362263','#132639'][k-1]),(360,['#994674','#f78a5a','#228e86'][k-1]),(960,INK))).copy()
        art.g=ImageDraw.Draw(im)
        skyline(1,k!=2)
        if short:
            art.g.rectangle((0,1100,1080,1920),fill=INK)
            if k==2:
                actor(145,656,1.03,2,False,'regret','think')
                actor(394,656,1.03,2,True,'proud','wave',face=-1)
            else:
                actor(245,943,2.12,1.25,k==3,'shock' if k==1 else 'excited','shock' if k==1 else 'offer')
                if jmoney:wallet(422,495,0)
                box(-10,629,560,400,INK,0,0)
            stroke(262,126,pay or 'HIDDEN QUEST',70,470,GOLD)
            lines=textwrap.wrap(hook.upper(),16)
            for i,s in enumerate(lines):stroke(260,719+i*57,s,54,463,GOLD if i==0 else WHITE)
            cover=im
        else:
            wide=gradient(((0,'#131935'),(540,'#283653'),(960,INK))).crop((0,0,1080,1080)).resize((1920,1080))
            wide.paste(im.crop((0,180,860,1260)),(1060,0))
            art.g=ImageDraw.Draw(wide)
            art.g.polygon([pt(500,0),pt(578,0),pt(510,540),pt(500,540)],fill='#161d38')
            line([(578,0),(510,540)],GOLD,7)
            if k==2:
                actor(646,529,1.06,1,False,'regret','think')
                actor(846,529,1.06,1,True,'proud','wave',face=-1)
            else:
                actor(738,687,1.87,1,k==3,'shock' if k==1 else 'excited','shock' if k==1 else 'wave')
                if jmoney:wallet(868,396,0)
            txt(280,63,'H I D D E N    Q U E S T',19,WHITE)
            stroke(280,155,pay or j.get('series','Hidden Quest').split('/')[0].strip(),94,476,GOLD)
            lines=textwrap.wrap(hook.upper(),14)
            gap=min(85,245/max(1,len(lines)))
            for i,s in enumerate(lines):stroke(277,349+gap*(i-(len(lines)-1)/2),s,gap*.99,470,GOLD if i==len(lines)-1 else WHITE)
            cover=wide.resize((1280,720),Image.Resampling.LANCZOS)
        cover.save(d/f'thumb{k}.jpg',quality=93)
