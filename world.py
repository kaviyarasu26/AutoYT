"""Layered locations, drawn for each shot in the YT portrait renderer."""
import shorts as a
from shorts import box,oval,line,pt,INK,GOLD,WHITE,txt
from PIL import Image,ImageDraw,ImageColor
from math import sin,cos,pi
from functools import lru_cache

def rect(x,y,w,h,c,r=0):box(x,y,w,h,c,r,0)
def disc(x,y,r,c):oval(x,y,r,r,c,0)
def polygon(points,c):a.g.polygon([pt(*p) for p in points],fill=c)

@lru_cache(None)
def gradient(stops):
    stripe=Image.new('RGB',(1,1920))
    for (y,c),(z,d) in zip(stops,stops[1:]):
        c,d=map(ImageColor.getrgb,(c,d))
        for i in range(y*2,z*2):
            stripe.putpixel((0,i),tuple(round(x+(b-x)*(i-2*y)/(2*z-2*y)) for x,b in zip(c,d)))
    return stripe.resize((1080,1920))

def skyline(t,night):
    if night:
        for i in range(36):
            disc((i*87)%540,(i*i*13)%290,1.1+.6*sin(i+2*t),'#ffedba')
    disc(411,314,63,'#ffedaa' if not night else '#fbefdd')
    if night:disc(434,295,52,'#7364a6')
    for i in range(6):
        x=(i*173+t*8)%800-142
        y=250+(i%4)*43
        rect(x,y,94,6,'#ebafad' if night else '#ffe3bc',3)
        rect(x+27,y-9,48,12,'#ebafad' if night else '#ffe3bc',6)
    for layer in range(2):
        c=(['#776195','#504776'] if night else ['#e49276','#b56268'])[layer]
        for i in range(15):
            x=(i*63-t*(2+layer*4))%945-100
            y=370+layer*57+44*sin(i*7+layer)
            rect(x,y,60,560-y,c)
            rect(x+12,y-10,27,10,c)
            if i%3==1:rect(x+29,y-37,3,40,c)
            for j in range(3):
                for n in range(4):
                    if (i+3*j+n)%4:rect(x+7+15*j,y+9+19*n,8,10,'#ffd186' if night else '#ffbe88',1)
    rect(0,528,540,44,'#35345c' if night else '#80495c')
    for i in range(14):rect(i*43,538,23,5,'#fcaa76',2)

def palm(x,y,h,t):
    c='#323357'
    line([(x,y),(x+2,y-h*.52),(x+17,y-h)],c,10)
    for i in range(7):
        dx=cos(i*.88)*75
        dy=sin(i*.88)*46
        root=x+17,y-h
        polygon([root,(x+16+dx*.48,y-h+dy*.48-21),(x+17+dx,y-h+dy+6*sin(t+i)),(x+19+dx*.56,y-h+dy*.51-6)],c)

def plant(x,y,t):
    for i in range(8):
        angle=-2.6+i*.29
        dx=cos(angle)*(53+12*sin(3*i+t*.7))
        dy=sin(angle)*(80+17*cos(i+t*.6))
        line([(x,y),(x+dx,y+dy)],'#236053',3)
        oval(x+dx,y+dy,12,24,['#268775','#53ae80','#195d61'][i%3],0)
    polygon([(x-26,y),(x+26,y),(x+19,y+48),(x-19,y+48)],'#bc5e4d')
    rect(x-30,y,60,13,'#f49661',4)

def apartment(t):
    rect(22,211,498,300,'#683d57',14)
    rect(31,221,480,280,'#f2aa79',8)
    for i in range(5):
        x=48+i*96
        rect(x,238,73,232,'#ffcc90',36)
        rect(x+13,258,47,190,'#f2a476',23)
    rect(0,456,540,89,'#8a5059')
    for i in range(4):
        rect(74+132*i,464,92,58,'#ad6260',8)
    rect(0,539,540,11,'#76394b')
    for x in (40,495):plant(x,527,t)
    for x in [56,478]:
        line([(x,0),(x,136)],INK,3)
        disc(x,147,18,'#fff0a8')
        polygon([(x-32,146),(x-14,117),(x+14,117),(x+32,146)],INK)

def room(t):
    rect(57,201,426,292,'#225067',18)
    rect(69,212,402,267,'#8bdacf',10)
    disc(394,285,44,'#fff1ac')
    for n in range(10):
        x=72+n*40
        y=362+25*cos(n*5)
        rect(x,y,37,475-y,'#53b2af')
        rect(x+9,y+14,8,13,'#a1dfcb')
    for x in (200,338):rect(x,212,8,264,'#28616d')
    rect(62,314,418,8,'#28616d')
    rect(40,477,460,17,'#173f53',6)
    for side in [0,1]:
        for i in range(4):
            x=(0 if side==0 else 454)+i*24
            rect(x,0,27,489+7*sin(i),['#244767','#2c5872'][i%2],9)
    rect(0,524,540,22,'#ab6652')
    rect(0,519,540,12,'#ffbe76')
    for x in (18,472):rect(x,545,34,83,'#6b4849')
    for i in range(5):
        rect(15,505-13*i,65-3*(i%3),12,['#ffbc6e','#fc795c','#429f97'][i%3],2)
    plant(494,482,t)

def street(t):
    for i in range(7):
        x=(i*125)%875-135
        y=266+36*cos(i*4)
        rect(x,y,123,550-y,['#db7972','#f1a565','#d58367'][i%3])
        rect(x-2,y,127,10,'#aa5955')
        for j in (0,1):
            rect(x+14+j*52,y+27,40,87,'#864b55',18)
            rect(x+18+j*52,y+32,32,74,'#5e5771',14)
        rect(x+12,406,97,142,'#4c495d')
        for j in range(6):rect(x+j*20,386,21,39,'#ffe4a5' if j%2 else '#419d90',6)
    rect(0,532,540,34,'#474058')
    for i in range(6):rect((i*130-100*t)%780-100,546,65,4,'#ffcc81')
    palm(12,540,348,t)
    palm(512,540,284,t)
    # A passing scooter behind the actors.
    x=(t*175)%840-145
    for z in (x,x+56):
        disc(z,542,12,INK)
        disc(z,542,5,'#9babb7')
    rect(x-9,517,59,19,'#608997',8)
    line([(x+48,532),(x+43,501),(x+52,497)],INK,5)
    rect(x+4,510,29,7,INK,3)
    disc(x+14,482,10,INK)
    line([(x+15,495),(x+36,504),(x+47,501)],'#37516b',6)
    rect(x+5,491,19,21,'#37516b',6)
    for i in range(6):line([(i*150-110,709),(i*115-20,568)],'#c28072',2)

def backdrop(mode,t):
    kind=('street' if mode in ('walk','meet','buy','skip') else
          'home' if mode in ('save','cash','ledger','debt','grow') else
          'warm' if mode in ('story','years','debits') else
          'dusk' if mode in ('pay','future','compare','coin') else 'night')
    palette={'street':('#285e86','#8edada','#ffda87','#f5bb82','#6f3856'),
             'home':('#143452','#286478','#64c4b5','#bc7552','#14284b'),
             'warm':('#722e56','#eb7764','#ffca70','#b75753','#452751'),
             'night':('#101e48','#51438d','#bd78a2','#695385','#151a3b'),
             'dusk':('#463077','#fc836e','#ffcc73','#cd785b','#3b2448')}[kind]
    im=gradient(tuple(zip((0,300,565,566,960),palette))).copy()
    a.g=ImageDraw.Draw(im)
    if kind=='home':room(t)
    elif kind=='warm':apartment(t)
    elif kind=='street':street(t)
    else:
        skyline(t,kind=='night')
        for x in (-12,510):palm(x,553,258,t)
        rect(0,507,540,7,'#302e51')
        for i in range(11):rect(i*54,513,4,54,'#302e51')
    for i in range(4):
        y=614+i*88
        line([(0,y),(540,y)],palette[4],1)
    return im
