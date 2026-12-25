"""Landscape stage. Graphics and action take their timing from the transcript."""
from math import sin,cos,pi,exp
from functools import lru_cache
import re,textwrap
from PIL import Image,ImageDraw
import shorts as art
from shorts import PAPER,WHITE,RED,INK,BLUE,GOLD,GREEN,box,oval,txt,line,coin,arc,font,pt,clamp,spring,savings,wallet,bars
from world import gradient,rect,disc,polygon,palm,plant
from acting import actor
from editorial import amount,stroke

def curate(j):
    """Use the chapter headings if supplied, and transcript rules between chapter points."""
    rows=j['rows']
    shots=[]
    categories=[]
    for a,b,s in rows:
        if a and shots and a-shots[-1][0]<1.85: continue
        lower=s.lower()
        money=amount(s)
        chapter=next((x[1] for x in reversed(j.get('chapters',[])) if x[0]<=a),'')
        name=re.sub(r'^\d+\s+','',chapter).strip()
        rule=[
            ('welcome|hello|journey','coin','Personal finance'),
            ('where.*(salary|money).*go','empty','Where did it go?'),
            ('friends|go back to','walk','Meet the friends'),
            ('\bage\b|years old','meet',s.strip('.')),
            ('nothing left|no savings|entire.*gone','empty','Month end'),
            ('same salary|earn.*month|earn.*salary','pay','Payday'),
            ('after|few years|years later','years','Fast forward'),
            ('different|differently|manage.*money matters','compare','Two paths'),
            ('step |^first, track','chapter',name),
            ('pay yourself first|save first','save','Save first'),
            ('your phone breaks','repair','A cracked screen'),
            ('bike','bike','An unexpected bill'),
            ('lose your job|unexpected','shock','What if?'),
            ('three to six months','calendar','3–6 months'),
            ('7 days|seven days|30 days|week|repeated over time','calendar','One week' if 'seven' in lower else 'Day by day'),
            ('safety|protect|emergency|buffer','shield','Safety net'),
            ('high.interest|debt|repay|borrow|loan|credit card|instalment','debt','The cost of credit'),
            ('shopping|purchase|buying|orders|impulse','buy','Before you buy'),
            ('avoid|skip|unnecessary','skip','Needs or wants?'),
            ('where.*goes|note|track|record|statement|category|expenses|daily|check|budget|history','ledger','Follow the money'),
            ('home|house','house','A place of your own'),
            ('travel|trip','travel','Travel'),
            ('business','business','Start a business'),
            ('comment|type |share it|subscribe|one word|see you','challenge','Your turn'),
            ('clear goal|purpose|goal|plan','goals','Choose a goal'),
            ('risk|lesson|learn|book|story','story','Think it through'),
            ('invest|grow','grow','Long term'),
            ('save|saving|set aside|build|fund','save','Savings'),
            ('month|salary|earn|account|income','cash','Your money'),
            ('spend','debits','Spending'),
            ('start|habits?|small|choices','habit','Small steps'),
            ('friends','meet','Two friends')]
        mode,label=next(((m,label) for pattern,m,label in rule if re.search(pattern,lower)),('idea',name or 'Hidden Quest'))
        if mode=='chapter':
            # Match the nearest stated heading even when it begins a fraction later.
            label=next((c[1] for c in j.get('chapters',[]) if abs(c[0]-a)<1.1),label)
        if money and mode not in ('chapter','pay','ledger'): label=money
        if mode=='idea' and shots and shots[-1][1]=='idea':mode='coin'
        shots.append([a,mode,label])
    j['shots']=shots

@lru_cache(6)
def place(kind):
    palettes=[('#172747','#435082','#fc937a','#462949'),('#164461','#48b5b1','#d6e8b4','#28627c'),
              ('#361f54','#bc546a','#fdc077','#7d4051'),('#1c3158','#365492','#9585bf','#242644')]
    a,b,c,e=palettes[kind]
    im=gradient(((0,a),(205,b),(379,c),(540,e),(960,e))).crop((0,0,1080,1080)).resize((1920,1080))
    art.g=ImageDraw.Draw(im)
    if kind==1:
        for i in range(4):
            x=44+i*228
            rect(x,49,184,309,'#194959',25)
            rect(x+7,58,170,292,'#68c5bc',20)
            rect(x+7,152,170,5,'#2a6b79')
            for n in range(4):
                y=235+26*sin(n*5+i*3)
                rect(x+12+40*n,y,38,349-y,'#489c9a')
                for w in range(3):rect(x+19+n*40+9*w,y+10,4,9,'#93ddc8')
        rect(0,335,960,33,'#b66756')
        rect(0,334,960,10,'#fcc478')
        for x in [60,890]: plant(x,300,0)
    else:
        disc(748,161,70,'#ffedbf')
        for i in range(20):
            x=59*i-86
            y=239+44*sin(i*1.7)
            rect(x,y,57,380-y,b)
            rect(x+9,y-9,24,10,b)
            for k in range(4):
                for n in range(3):
                    if (i+n+k)%3:rect(x+7+15*n,y+10+20*k,7,9,c,1)
        if kind==2:
            for i in range(8):
                x=i*127-28
                rect(x,280,124,100,'#613653')
                for m in range(6):rect(x+20*m,267,20,33,'#c86a63' if m%2 else '#ffcf89',6)
        else:
            rect(0,329,960,7,a)
            for i in range(22):rect(46*i,336,5,46,a)
        for x in (13,931):palm(x,379,235,0)
    rect(0,374,960,6,a)
    for y in (401,439,501):rect(0,y,960,1,e)
    return im

def location(mode):
    if mode in ('skip','walk','buy','business','bike','travel','meet'):return 2
    if mode in ('cash','ledger','save','debt','shield','repair','budget','habit','split'):return 1
    if mode in ('shock','empty','debits','calendar','challenge','idea'):return 3
    return 0

def panel(x,y,w,h,color=WHITE):
    box(x+5,y+7,w,h,INK,19)
    box(x,y,w,h,color,19)
def typein(x,y,text,size,t,w=390):
    txt(x,y,text[:max(1,int(t*24))],size,INK,w)
def month(x,y,l,days,count=28):
    panel(x-146,y-118,292,238)
    box(x-146,y-118,292,57,RED,16)
    txt(x,y-93,days,24)
    for i in range(count):
        x1=x-110+(i%7)*36;y1=y-32+(i//7)*32+(40 if count==7 else 0)
        box(x1-14,y1-14,30,30,GREEN if i<l*(3 if count==7 else 9) else '#e1e9f3',7,0)
        txt(x1,y1-2,str(i+1),13)

def property_icon(x,y,mode,l):
    if mode=='travel':
        for i in range(3):
            u=x-175+(l*110+i*167)%330
            box(u,y+40-i*65,79,18,'#adc9fa',9,0)
        h=y+25-52*sin(l*.55)
        polygon([(x-130,h-19),(x+115,h-47),(x-25,h+74),(x-44,h+17)],BLUE)
        polygon([(x-43,h+18),(x+115,h-47),(x-70,h+59)],INK)
    elif mode=='bike':
        for i in (-1,1):
            oval(x+i*84,y+60,39,39,INK)
            oval(x+i*84,y+60,24,24,WHITE)
        line([(x-80,y+49),(x-27,y),(x+30,y+32),(x+46,y-35),(x+81,y+61)],INK,11)
        box(x-104,y-7,122,46,RED)
        box(x-94,y-21,68,18,INK)
        coin(x+101,y-68+6*sin(l*5),23)
    else:
        box(x-97,y-45,194,129,'#fecf88')
        if mode=='house':
            polygon([(x-124,y-43),(x,y-120),(x+124,y-43)],INK)
            polygon([(x-107,y-49),(x,y-113),(x+107,y-49)],RED)
        else:
            for i in range(8):box(x-116+i*29,y-79,29,58,RED if i%2 else PAPER,7)
        box(x-19,y+13,38,71,BLUE)
        for s in (-1,1):box(x+s*57-19,y,38,41,'#95deef')
        coin(x+91,y-92+6*sin(4*l),27)

def checklist(x,y,items,l):
    for i,s in enumerate(items):
        yy=y-66+66*i
        box(x-160,yy-25,320,50,'#dfe9f0' if l<i*.4 else [GOLD,GREEN,'#b9b0ff'][i%3],9,0)
        txt(x,yy-2,s,22,w=282)

def expense_panel(j,t,l,x):
    panel(x-223,88,446,327)
    items=j['expenses']
    yy=159
    total=0
    for i,(start,name,value) in enumerate(items):
        u=clamp((t-start)*1.5)
        if not u:continue
        total+=round(value*u)
        y=yy+i*36
        txt(x-145,y,name,16,w=118)
        box(x-69,y-9,145*value*u/max(v for _,_,v in items),18,[GREEN,RED,GOLD,BLUE][i%4],5,0)
        txt(x+143,y,'₹'+format(round(value*u),','),17,w=105)
    txt(x,116,'Spent   ₹'+format(total,','),28)
    line([(x-185,375),(x+185,375)],INK,2)
    txt(x,393,'Left   ₹'+format(j['budget']-total,','),19)

def frame(j,t,total):
    import bisect
    k=bisect.bisect_right([s[0] for s in j['shots']],t)-1
    start,mode,title=j['shots'][max(0,k)]
    l=t-start
    kind=location(mode)
    im=place(kind).copy()
    art.g=ImageDraw.Draw(im)
    now=next((s for a,b,s in j['rows'] if a<=t<b),'')
    money=amount(now)
    if kind in (0,3):
        for i in range(16):disc((i*67+7*t)%950,24+(i*71)%144,1.2+sin(i+3*t),WHITE)
    box(33,22,169,34,INK,14,0)
    txt(118,38,'HIDDEN QUEST',15,GOLD)
    txt(807,39,j.get('series','').split('/')[0].strip().upper(),14,WHITE,230)
    right=(k//3)%2==1 and mode not in ('walk','compare','future','pay','meet','chapter','budget','buffer')
    x=290 if right else 667
    person=699 if right else 245
    face=-1 if right else 1
    amount_text=j.get('amount','')
    if mode in ('walk','compare','future','pay','meet'):
        for i,X in enumerate((260,695)):
            reaction=mode in ('compare','future')
            if mode=='walk':
                u=clamp((l-i*.13)/1.95)
                X+=(-1 if i==0 else 1)*335*(1-u)
            else:u=1
            actor(X,406,.85,t,bool(i),('regret' if not i else 'proud') if reaction else 'excited',
                  'phone' if mode=='pay' else 'think' if not i and reaction else 'wave',
                  5.4*pi*u if u<1 else None,1-2*i)
            if reaction:
                for n in range(1 if not i else min(11,int(l*6)+1)):oval(X+103*(2*i-1),398-10*n,25,8,GOLD,2)
            name=j.get('cast',['A','B'])[i]
            label=(amount_text or 'Payday') if mode=='pay' else name
            box(X-82,75,164,38,INK,16)
            txt(X,92,label,21,WHITE,147)
        if mode!='walk' or l>1.5:
            box(382,195,196,85,INK,20)
            txt(480,232,title,26,GOLD,176)
    elif mode=='protection':
        actor(214,421,1,t,True,'smile','offer')
        panel(427,113,438,276)
        txt(644,160,'The emergency fund',30)
        for i,text in enumerate(['Rent','Food','Transport']):
            x=479+136*i
            oval(x+22,263,53,53,[GOLD,GREEN,BLUE][i])
            txt(x+22,263,text,16,w=93)
            if l>i*.47:line([(x,334),(x+14,348),(x+46,318)],INK,7)
    elif mode=='math':
        panel(112,108,736,296)
        txt(480,158,'Two small payments',35)
        for i,s in enumerate(j.get('payments',[])):
            if l>i*.35:
                xx=245+231*i
                box(xx-95,215,190,88,[GOLD,GOLD,GREEN][i])
                txt(xx,254,s,34)
                if i:txt(xx-115,254,'+' if i==1 else '=',29)
        txt(480,353,'Monthly commitment',21)
    elif mode=='outro':
        actor(236,411,.95,t,False,'excited','wave')
        actor(722,411,.95,t,True,'excited','wave',face=-1)
        box(335,146,291,166,INK,30)
        txt(480,198,'HIDDEN QUEST',28,GOLD,264)
        txt(480,255,title,22,WHITE,252)
        for i in range(3):art.spark(383+i*97,111+6*sin(t*5+i),14)
    elif mode=='choice':
        for i,(name,color) in enumerate(zip(['Food','Shopping','Online orders'],[GOLD,RED,GREEN])):
            x=200+280*i
            y=265+8*sin(l*4+i)
            panel(x-122,y-112,244,225,color)
            txt(x,y+57,name,24,w=209)
            if i==0:
                oval(x,y-22,73,31,WHITE)
                oval(x,y-30,42,20,'#ffa136')
                oval(x,y-36,20,13,WHITE)
            elif i==1:
                arc(x,y-49,28,31,180,360,7)
                box(x-50,y-48,100,64,WHITE)
            else:
                box(x-52,y-66,104,81,'#fed8aa')
                line([(x,y-65),(x,y+12)],INK,5)
                line([(x-49,y-38),(x+49,y-38)],INK,4)
        txt(480,85,title,31,WHITE,640)
    elif mode=='chapter':
        num,_,s=title.partition(' ')
        if not num.isdigit():s=title;num='HQ'
        actor(726,433,1.04,t,True,'excited','wave')
        panel(59,118,468,244,INK)
        txt(291,166,'MONEY HABIT    /    '+num,21,GOLD)
        for i,v in enumerate(textwrap.wrap(s.strip(),19)[:2]):txt(293,232+55*i,v,42,WHITE,414)
        line([(140,327),(140+303*clamp(l*1.6),327)],GREEN,6)
    else:
        trouble=mode in ('debt','empty','shock','debits','buy','repair','bike')
        mood={'shock':'shock','buy':'excited','debt':'regret','bike':'shock','repair':'shock','empty':'regret','habit':'proud','save':'proud','shield':'proud','challenge':'excited'}.get(mode,'smile')
        pose={'shock':'shock','buy':'pay','skip':'stop','empty':'think','cash':'phone','challenge':'wave','idea':'think','debt':'think','budget':'phone','repair':'shock'}.get(mode,'offer')
        actor(person,419,1.01,t,not trouble,mood,pose,face=face)
        if mode=='budget':
            expense_panel(j,t,l,x)
        else:
            y=277+4*sin(3*t)
            panel(x-205,98,410,304,'#ffecd8' if trouble else '#fff9ea')
            txt(x,135,title,30,w=365)
            line([(x-140,162),(x-140+280*clamp(l*2),162)],RED if trouble else GREEN,4)
            if mode=='save':savings(x,y+44,l)
            elif mode in ('empty','shock'):
                wallet(x,y+45,l)
                txt(x,212,'?!' if mode=='shock' else '₹0' if j.get('zero_balance') else 'Empty',38,RED)
            elif mode in ('walkaway','skip','buy','business','house','travel','bike'):
                if mode in ('buy','skip'):
                    arc(x,y-2,64,68,180,360,13)
                    for z in [-1,1]:box(x+z*65-15,y-18,33,63,BLUE)
                    if l>.92:
                        box(x-109,y+55,218,46,RED if mode=='skip' else GREEN)
                        txt(x,y+75,'SKIPPED' if mode=='skip' else 'PAID',22)
                else:property_icon(x,y+8,mode,l)
            elif mode=='buffer':
                for i,goal in enumerate(j.get('targets',[])):
                    h=(i+1)*50*clamp((t-goal[0])*1.6)
                    if h>0:
                        box(x-156+110*i,370-h,94,h,[GREEN,BLUE,GOLD][i])
                        txt(x-109+110*i,348-h,goal[1],18,w=100)
            elif mode=='grow':
                bars(x-76,y+79,l)
                if money:txt(x+97,211,money,19)
            elif mode in ('years','calendar','habit'):
                month(x,271,l,'DAYS' if mode!='years' else 'YEAR '+str(1+int(l)),7 if title=='Seven days' else 30 if title=='30 days' else 28)
            elif mode in ('debt','cash','repair'):
                if mode=='repair':
                    box(x-58,181,116,199,INK,19)
                    box(x-47,194,94,168,'#afdaed',8)
                    line([(x-35,194),(x+10,254),(x-16,284),(x+42,333)],INK,5)
                else:
                    box(x-132,y-76,264,156,BLUE if mode=='debt' else GREEN,20)
                    box(x-100,y-50,42,28,GOLD,5)
                    txt(x,y+20,money or ('EMI' if mode=='debt' else amount_text or 'Payday'),36,INK,212)
                    coin(x+113,y+44,28)
            elif mode=='comments':
                for i,label in enumerate(['Food','Shopping','Online orders']):
                    u=clamp(3*l-i)
                    if u:
                        box(x-150+20*i,194+60*i,248*u,49,GOLD if label.lower() in title.lower() else GREEN)
                        if u>.8:txt(x-26+i*20,216+60*i,label,21)
            elif mode in ('ledger','debits','challenge','split'):
                items={'ledger':['Income','Spending','Savings'],'debits':['Bills','Everyday costs','Extras'],'challenge':['Check the total','Find the biggest item','Share your answer'],'split':j.get('split',['First save','Then spend','Repeat'])}[mode]
                checklist(x,280,items,l)
            elif mode=='story':
                for i in range(2):
                    box(x-163+163*i,215,163,135,WHITE)
                    for n in range(5):
                        X=x-146+163*i
                        line([(X,241+n*19),(X+122*clamp(2*l-.25*n),241+n*19)],INK,3)
            elif mode=='ratio':
                oval(x,y,93,93,'#e2dfed',0)
                arc(x,y,93,93,-90,-90+359*clamp(l*.6),26,BLUE)
                if l>.35:arc(x,y,93,93,-90,-90+36*clamp(l-.35),26,GREEN)
                txt(x,y-8,j.get('ratio_text',''),35)
                txt(x,y+23,'saved',16)
            elif mode=='shield':
                polygon([(x-82,216),(x,182),(x+82,216),(x+70,311),(x,372),(x-70,311)],GREEN)
                line([(x-40,265),(x-10,294),(x+44,231)],INK,12)
            elif mode=='goals':
                for i,c in enumerate([RED,WHITE,RED,WHITE,GOLD]):disc(x,y,94-18*i,c)
                u=clamp(1-l*1.4)
                line([(x+82*u,y-66*u),(x+110+82*u,y-96-66*u)],INK,8)
            else:
                coin(x,275+10*sin(5*t),71)
                for i in range(4):art.spark(x+111*cos(i*pi/2+l),275+82*sin(i*pi/2+l),14)
    # Captions sit inside the phone and television safe area.
    if now and t>=j.get('intro',0):
        words=textwrap.wrap(now,59)
        for i,s in enumerate(words[:2]):
            Y=476+(i-(min(2,len(words))-1)/2)*41
            width=min(867,font(24,False).getlength(s)/2+47)
            box(480-width/2,Y-19,width,39,INK,11,0)
            txt(480,Y-2,s,24,WHITE,width-19)
    if k and l<.18 and mode in ('chapter','walk','future','years'):
        X=(l/.18)*1310-210
        polygon([(X,0),(X+121,0),(X-22,540),(X-143,540)],GOLD)
    return im
