"""Original Hidden Quest vector puppets. All coordinates use half-resolution units."""
from shorts import INK,RED,GOLD,PAPER,WHITE,GREEN,BLUE,clamp,spring,oval,line,arc,box,txt,pt,coin,spark,wallet,savings,bars
import shorts as art
from math import sin,cos,pi,exp

def poly(points,c,b=0):
    art.g.polygon([pt(*p) for p in points],fill=c)
    if b: line(points+[points[0]],INK,b)

def actor(x,y,k,t,second=False,mood='smile',pose='idle',step=None,face=1):
    skin='#c97948' if second else '#ee9c60'
    shirt='#29bba1' if second else '#ff523c'
    shadow='#248e83' if second else '#c4493b'
    hair="#171b32"
    walking=step is not None
    beat=step if walking else 0
    dip=(5*cos(beat*2) if walking else 2.3*sin(t*4+second))+(12 if mood=='regret' else 0)
    def p(a,b):return x+face*k*a,y+k*(b+dip)
    def e(a,b,w,h,c,z=2):oval(*p(a,b),w*k,h*k,c,z*k)
    def l(points,c=INK,z=3):line([p(*u) for u in points],c,z*k)
    def blob(points,c,b=0):poly([p(*u) for u in points],c,b*k)
    def r(a,b,w,h,c,rad=6,z=2):
        box(*p(a if face==1 else a+w,b),w*k,h*k,c,rad*k,z*k)
    def limb(points,c,width):
        l(points,INK,width+5)
        l(points,c,width)
    oval(x,y+1,69*k,7*k,'#583a55',0)
    for side in (-1,1):
        phase=beat+(pi if side<0 else 0)
        f=(phase/(2*pi))%1
        stride=1-4*f if f<.5 else -cos(2*pi*(f-.5))
        lift=max(0,-sin(phase)) if walking else 0
        foot=side*22 if not walking else 34*stride+side*5
        ankle=-12-dip-23*lift
        knee=foot*.55+side*9+lift*24
        pts=[(side*18,-108),(knee,-64-6*lift),(foot,ankle)]
        limb(pts,'#4b5478' if side==1 else '#353c5a',24)
        l([(foot-8,ankle-9),(foot+9,ankle-9)],'#8794ae',4)
        r(foot-14,ankle-5,42,17,WHITE,7,3)
        l([(foot-10,ankle+5),(foot+8,ankle+5)],shirt,4)
    r(-41,-201,82,106,shirt,21,3)
    r(-40,-115,80,15,shadow,6,0)
    l([(-40,-102),(40,-102)],INK,3)
    blob([(-37,-179),(-20,-169),(-26,-141),(-11,-115),(-37,-110)],shadow)
    l([(27,-174),(33,-142),(32,-126)],'#8fe4d0' if second else '#ff9465',4)
    r(-14,-219,28,33,skin,10,3)
    if second:
        blob([(-26,-199),(-13,-186),(0,-178),(-16,-163)],WHITE,2)
        blob([(26,-199),(14,-186),(0,-178),(15,-164)],WHITE,2)
        blob([(-14,-185),(0,-178),(15,-185),(20,-112),(-12,-112)],'#fff4da',2)
        l([(-14,-178),(-18,-155),(-14,-115)],'#135767',3)
        l([(15,-178),(22,-158),(19,-115)],'#135767',3)
        r(13,-154,18,18,shadow,4,0)
    else:
        l([(-30,-195),(-14,-181),(0,-178),(15,-180),(31,-195)],shadow,9)
        blob([(-8,-135),(-1,-146),(9,-140),(3,-136),(10,-130),(0,-131),(-6,-124)],GOLD)
        for s in [-1,1]: l([(s*10,-177),(s*12,-153)],WHITE,3)
        l([(-23,-128),(-15,-137),(15,-137),(23,-128)],shadow,3)
    for side in (-1,1):
        wave=sin(6*t)
        elbow=(side*55,-149)
        hand=(side*55,-107+wave*3)
        if walking:
            elbow=(side*44-side*13*cos(beat),-149)
            hand=(side*45-side*30*cos(beat),-114-9*abs(cos(beat)))
        elif pose=='shock':
            elbow=(side*78,-167); hand=(side*60,-223+3*wave)
        elif side==1:
            if pose=='wave':elbow=(76,-163);hand=(89+12*wave,-215)
            if pose in ('pay','offer'):elbow=(64,-143);hand=(105+7*wave,-162+3*wave)
            if pose=='phone':elbow=(66,-140);hand=(75,-179+wave*3)
            if pose=='think':elbow=(56,-155);hand=(17,-205)
            if pose=='stop':elbow=(59,-150);hand=(88,-176)
        pts=[(side*34,-182),elbow,hand]
        limb(pts,skin,15)
        limb(pts[:2],shirt,23)
        e(*elbow,10,9,shirt,0)
        l([(elbow[0]-6,elbow[1]-3),(elbow[0]+7,elbow[1]-3)],'#ffac75' if not second else '#9ce8c6',3)
        if pose=='wave' and side==1 and not walking:
            for idx in range(4):
                hx=hand[0]-8+5*idx
                hy=hand[1]-17-3*sin(idx)
                r(hx,hy,6,17,skin,3,1.5)
        e(*hand,10,11,skin,2)
        if pose not in ('phone','pay','stop') or side==-1:
            e(hand[0]-side*8,hand[1]-2,4.4,6,skin,1.25)
            if pose!='wave':l([(hand[0]+2*side,hand[1]+5),(hand[0]+6*side,hand[1]+3)],'#a6563d',1.1)
        if side==1 and pose=='phone':
            r(hand[0]-9,hand[1]-40,28,45,INK,5)
            r(hand[0]-6,hand[1]-35,22,32,'#d4f5ff',3,0)
            e(hand[0]-8,hand[1]-6,5,7,skin,1)
        if side==1 and pose=='pay':
            r(hand[0]-4,hand[1]-16,47,31,BLUE,5)
            r(hand[0]+3,hand[1]-10,11,8,GOLD,2,0)
            e(hand[0],hand[1]+1,6,5,skin,1)
        if side==1 and pose=='stop':
            for a in range(4):r(hand[0]-10+a*5,hand[1]-20,6,16,skin,3,1)
    # Silhouettes, eyelines, brows and jaw all change with the beat.
    old=p
    tilt={'shock':-.08,'regret':.13,'proud':-.075}.get(mood,.022*sin(t*3))
    def head(a,b):
        return old(a*cos(tilt)-(b+218)*sin(tilt),-218+a*sin(tilt)+(b+218)*cos(tilt))
    p=head
    for s in (-1,1):
        e(s*53,-242,12,15,skin,3)
        l([(s*59,-246),(s*55,-243),(s*57,-239)],'#a2543e',2)
    e(0,-258,56,60,'#8d493b' if second else '#cb674a',3)
    e(6,-261,49,56,skin,0)
    e(-3,-286,57,43,hair,0)
    e(7,-250,46,49,skin,0)
    e(21,-258,29,33,'#d88452' if second else '#ffb876',0)
    e(-43,-235,6,8,'#b46147' if second else '#e78458',0)
    if second:
        for a,b in [(-44,-289),(-27,-312),(-6,-317),(16,-320),(39,-309),(48,-292)]:
            e(a,b,19,18,hair,0)
            l([(a-11,b-6),(a-6,b-10),(a,b-11)],'#474965',3)
        e(-48,-268,7,21,hair,0)
        for a,b in [(-25,-304),(1,-306),(24,-311)]:
            e(a,b,17,19,hair,0)
            l([(a-10,b-3),(a-4,b-10),(a+4,b-11)],'#393f5d',3)
        l([(-43,-233),(-35,-217),(-19,-208),(0,-204),(21,-207),(32,-216),(39,-225)],'#613736',5)
        for z in (-18,-10,0,10,18):l([(z,-214),(z+1,-210)],'#8d483b',1)
    else:
        e(-46,-281,14,30,hair,0)
        e(-20,-306,37,24,hair,0)
        e(14,-312,40,21,hair,0)
        blob([(-41,-281),(-15,-308),(29,-324),(59,-345),(56,-326),(68,-332),(59,-305),(42,-292),(11,-284),(-11,-287),(-36,-277)],hair)
        l([(-42,-296),(-27,-311),(-8,-316),(16,-317),(39,-324)],'#414762',5)
        l([(-17,-299),(4,-306),(26,-308),(44,-316)],'#323951',4)
        e(-41,-269,7,14,hair,0)
        e(-55,-236,3,3,GOLD,1)
    if second:l([(-42,-258),(48,-258)],INK,3)
    for s in (-1,1):
        u=6+s*23
        if second:
            e(u,-253,21,19,'#ffe6c6',3)
            l([(u-14,-258),(u-9,-264)],WHITE,3)
        surprised=mood=='shock'
        if (t+.46*second)%2.63<.10 or (mood=='proud' and sin(t*4)>.6):
            l([(u-8,-252),(u,-256),(u+8,-252)],INK,3)
        else:
            e(u,-252,13 if surprised else 11,15 if surprised else 12,WHITE,1.5)
            e(u+(1 if surprised else 3),-250+(4 if mood=='regret' else 0),6.6,8.5,'#442d33',0)
            e(u+3,-249+(4 if mood=='regret' else 0),4.4,6,INK,0)
            e(u+1,-254,2.4,2.4,WHITE,0)
            e(u+6,-247,1,1,WHITE,0)
        z=-278 if surprised else -271
        slope=5*s if mood in ('regret','shock') else -2*s
        l([(u-10,z-slope),(u,z-2),(u+9,z+slope)],hair,3.8)
        e(s*36,-231,8,3,'#ae5b44' if second else '#e48362',0)
    l([(8,-245),(13,-239),(7,-238)],'#8f4e39',2)
    if mood=='shock':
        e(6,-219,9,12,INK,0)
        e(6,-213,6,4,RED,0)
        e(-48,-245+sin(t*7)*5,5,9,'#8bdcff',1.5)
    elif mood=='regret':l([(-5,-218),(5,-222),(16,-218)],INK,3)
    elif mood=='excited':
        e(6,-222,15,10,INK,0)
        r(-6,-229,23,7,WHITE,3,0)
    else:l([(-6,-224),(1,-220),(10,-219),(18,-225)],INK,3)

def shop(t,l,refuse=False):
    box(274,284,230,292,'#fee6ad',12)
    box(294,356,191,150,WHITE)
    for i in range(8):box(262+31*i,273,31,70,RED if i%2==0 else WHITE,8,2)
    arc(387,429,41,46,180,360,12)
    for s in (-1,1):box(378+s*42,419,21,42,BLUE)
    txt(388,482,'FLASH SALE',19)
    box(280,518,213,53,GOLD)
    txt(386,542,'SKIP' if refuse else 'THANK YOU' if l>.93 else 'BUY NOW',23)
    if refuse:
        walk=clamp((l-.63)/1.22)
        actor(151-195*walk,610,.95,t,True,'proud','stop' if not walk else 'idle',walk*6*pi if walk else None,-1 if walk else 1)
        if l>.32:
            u=clamp((l-.32)*4)
            line([(289,513),(289+190*u,513-154*u)],RED,10)
    else:
        actor(117+30*clamp(3*l),610,.95,t,False,'excited','pay')
        if l>.42:
            f=clamp((l-.42)*2.3)
            coin(267+126*f,428-74*sin(pi*f),17)
        if l>.93:
            box(286,363,203,145,GREEN)
            txt(387,426,'PAID!',42)
            for n in range(4):spark(298+n*59,353-28*sin(6*l+n),13)

def draw(mode,title,t,l,job=None):
    auto=(job or {}).get('automatic')
    income=(job or {}).get('amount','')
    cast=(job or {}).get('cast',['A','B'])
    if mode in ('idea','habit','challenge','goals'):
        actor(255,626,1.04,t,True,'smile','wave' if mode=='challenge' else 'think')
        for i in range(3):spark(146+i*108,282+8*sin(4*t+i),13)
    elif mode=='walk':
        for i in (0,1):
            u=clamp((l-.18*i)/1.6)
            actor([132,382][i]+(1 if i else -1)*157*(1-u),590,.93,t,bool(i),'smile','wave',u*2.5*pi if u<1 else None,-1 if i else 1)
        if l>1.75 and not auto:
            for x,name in zip((132,382),cast):
                box(x-62,598,124,44,INK)
                txt(x,618,name,21,WHITE)
    elif mode in ('buy','skip'):shop(t,l,mode=='skip')
    elif mode=='debits':
        box(112,255,294,371,INK,31)
        box(120,266,278,348,WHITE,25,0)
        box(212,273,91,10,INK)
        txt(259,319,'MONTHLY SPENDING',17)
        rows=['Rent + bills','Food + rides','Impulse buys']
        for i,s in enumerate(rows):
            u=clamp(l*2.6-i*.92)
            if u>0:
                yy=383+i*62
                box(141,yy-24,236*u,49,[GOLD,'#ffbda8',RED][i])
                if u>.72:txt(259,yy-2,s,22)
        if l>1.08:txt(258,570,'CHECK TOTAL' if auto else '₹0 LEFT',30,RED)
    elif mode=='ledger':
        box(81,282,362,329,INK,19)
        box(73,274,362,329,WHITE,19)
        for a in range(6):box(108+a*55,259,10,35,BLUE,5)
        txt(255,336,'PAYDAY PLAN',27)
        for i,name in enumerate(['Savings','Bills','Everyday costs']):
            y=400+i*73
            box(103,y-21,40,40,[GREEN,GOLD,'#d5ceff'][i])
            txt(277,y-2,name,25,w=226,hand=True)
            u=clamp((l-.22-.62*i)*4)
            if u>.05:
                line([(110,y),(110+11*min(1,u*2),y+9*min(1,u*2)),(121+25*max(0,2*u-1),y+9-31*max(0,2*u-1))],INK,5)
    elif mode=='years':
        for i in range(3):
            box(117-i*6,302-i*6,304,262,WHITE,16)
        box(105,290,304,74,RED,15)
        txt(257,324,'YEAR',29)
        for a in (148,359):box(a,270,12,42,INK)
        f=(l*1.65)%1
        txt(257,443+12*exp(-6*f),str(1+int(l*1.65)),108)
        line([(147,515),(147+212*f,515)],GREEN,6)
        for i in range(3):coin(163+i*90,583+10*sin(i+t*6))
    elif mode=='shock':
        oval(248,457,226,194,'#ffd3ba',0)
        for i in range(19):
            a=2*pi*i/19
            line([(248+r*cos(a),457+r*.82*sin(a)) for r in (166+9*sin(t*15+i),216)],RED,4)
        zoom=clamp(l*3.5)
        scale=1.04+.39*zoom
        actor(248,628+(scale-1.04)*245,scale,t,False,'shock','shock')
        txt(411,354,'?!',54)
    elif mode=='empty':
        actor(138,620,1.02,t,False,'regret','think')
        wallet(358,494+6*sin(t*5),t)
        box(275,284,147,85,INK,25)
        txt(345,322,'?!' if auto else '₹0',61,GOLD)
    elif mode=='hook':
        actor(156,623,1.01,t,False,'shock' if l>.78 else 'excited','shock' if l>.78 else 'phone')
        wallet(366,492,t)
        box(249,274,204,96,INK,23)
        txt(351,325,income if l<.78 else '₹0?!',48,GOLD,193)
        for i in range(4):
            u=clamp(l*1.6-i*.13)
            if 0<u<1:coin(366+180*u,411-115*sin(pi*u),18)
    elif mode=='compare':
        for i,x in enumerate((144,372)):
            box(x-103,274,206,335,['#ffe2d8','#cff3df'][i],30,0)
            txt(x,308,['Spent it all','Saved first'][i],22,hand=True,w=182)
            actor(x,594,.71,t,bool(i),'proud' if i else 'regret','wave' if i else 'think',face=-1 if i else 1)
            if not i:oval(x-74,584,17,5,GOLD,2)
            else:
                for n in range(10):
                    f=clamp((l-.18*n)*4)
                    if f:oval(x+72,584-9*n-178*(1-f*f),18,6,GOLD,2)
    elif mode in ('meet','pay','future'):
        for i,x in enumerate((139,375)):
            sad=mode=='future' and not i
            actor(x,616,.85,t,bool(i),'regret' if sad else 'proud' if mode=='future' else 'excited','think' if sad else 'phone' if mode=='pay' else 'wave',face=-1 if i else 1)
            if mode=='future':
                for n in range(1 if not i else min(10,int(l*2.1)+1)):oval(x-67,604-n*10,24,7,GOLD,2)
            else:
                box(x-86,252,172,52,INK,18)
                txt(x,278,(' + '+income if income else 'Payday') if mode=='pay' else cast[i],24,WHITE,158,False)
                if mode=='pay':
                    for n in range(3):
                        u=(l*.85+.3*n)%1
                        coin(x+(-81 if i else 81),324+241*u,14)
    elif mode=='story':
        for i in range(2):
            box(69+193*i,354,194,226,WHITE,9)
            for z in range(4):line([(92+193*i,473+22*z),(92+193*i+143*clamp(l*2-z*.28),473+22*z)],INK,3)
            box(91+i*194,374,144,76,GOLD if not i else GREEN)
            txt(163+i*194,407,'A' if not i else 'K',43)
        for i in range(3):spark(124+i*130,302+15*sin(t*4+i),18)
    else:
        actor(136,620,1,t,True,'proud' if mode=='save' else 'smile','phone' if mode=='cash' else 'offer')
        if mode=='save': savings(365,490,t)
        elif mode=='cash':
            box(274,277,177,302,INK,24)
            box(283,289,159,277,WHITE,16,0)
            txt(363,336,'PAYDAY',22)
            txt(363,394,income or 'Income',32,w=146)
            for i,w in enumerate([115,85,46]):box(303,450+i*28,w*clamp(2*l-i*.32),17,[GREEN,GOLD,BLUE][i],5,0)
        elif mode=='debt':
            box(278,352,184,118,BLUE,14)
            box(278,376,184,22,INK,0)
            txt(369,431,'EMI',29,WHITE)
            box(287,515,165,21,WHITE)
            box(287,515,165*(1-.8*clamp(l/1.7)),21,RED)
        elif mode=='grow':bars(282,528,l)
        else:
            coin(361,427+12*sin(t*4),62)
            for i in range(3):spark(298+i*65,324+8*cos(t*6+i),17)
    art.top(title,l)

def transition(t,start,mode):
    # Full-frame ink wipe. Captions are composited on top.
    if mode not in ('walk','cash','future','story','buy') or start==0:return
    u=(t-start)/.24
    if 0<=u<1:
        x=820*u-120
        poly([(x+55,0),(690,0),(690,960),(x-45,960)],GOLD)
        poly([(x+55,0),(x+85,0),(x-15,960),(x-45,960)],INK)

