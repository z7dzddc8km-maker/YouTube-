import numpy as np, subprocess, sys, math, cv2, random, wave, asyncio, os
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,T=1080,1920,24,59.8
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
def M(p=(0,0,0),r=(0,0,0),s=1):
    rx,ry,rz=r
    cx,sx,cy,sy,cz,sz=math.cos(rx),math.sin(rx),math.cos(ry),math.sin(ry),math.cos(rz),math.sin(rz)
    Rx=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);Rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    m=np.eye(4);m[:3,:3]=Ry@Rx@Rz*s;m[:3,3]=p;return m
I=np.eye(4)
def box(L,P,p,s,c,r=(0,0,0),e=0,fl=1):
    m=P@M(p,r); m=m.copy(); m[:3,:3]=m[:3,:3]*np.array(s)
    L.append([*m[:3].ravel(),*c,e,fl])
def clamp(x): return max(0.,min(1.,x))
def ease(x): x=clamp(x); return x*x*(3-2*x)
def lerp(a,b,x): return a+(b-a)*x

# ---------- static world ----------
rnd=random.Random(7); ST=[]
def j(c,a=10):
    d=rnd.uniform(-a,a); return (c[0]+d,c[1]+d,c[2]+d*.6)
box(ST,I,(0,-1,-20),(90,2,70),(104,138,48),fl=0)
for xi in range(-11,12):
    for zi in range(-16,9):
        x=xi*1.0;z=zi*1.0
        col=(108,146,48)
        if -4.6<z<-2.4: col=(176,108,62)
        elif (x*x/7+(z-1)**2/4)<1: col=(180,116,64)
        box(ST,I,(x+.5,-.06+rnd.uniform(-.015,.015),z+.5),(1,.14,1),j(col,9),fl=0)
for _ in range(420):
    x=rnd.uniform(-7,7);z=rnd.uniform(-13,8)
    if -4.8<z<-2.2: continue
    for k in range(3): box(ST,I,(x+k*.09,.12,z+rnd.uniform(-.05,.05)),(.06,rnd.uniform(.14,.34),.06),j((62,126,40),14),r=(0,0,rnd.uniform(-.3,.3)),fl=0)
for _ in range(110):
    x=rnd.uniform(-5,5);z=rnd.uniform(-2,8)
    if abs(x)<2.4 and -.5<z<2.6: continue
    box(ST,I,(x,.14,z),(.04,.24,.04),(62,114,36),fl=0)
    box(ST,I,(x,.28,z),(.13,.08,.13),rnd.choice([(255,212,48),(255,255,255),(240,84,96),(200,100,245)]),fl=0)
for _ in range(90):
    x=rnd.uniform(-7,7);z=rnd.uniform(-9,8);s=rnd.uniform(.1,.4)
    if abs(x)<2.2 and -1<z<3: continue
    box(ST,I,(x,s*.25,z),(s,s*.6,s*.8),j((138,96,76),18),r=(0,rnd.uniform(0,3),0))
# cave (left)
for yi in range(10):
    for xi in range(9):
        x=-7.6+xi*.82; y=.4+yi*.62
        d=((x+4.6)/3.9)**2+(y/5.7)**2
        if d>1.05: continue
        if ((x+5.3)/1.0)**2+(y/2.5)**2<1 and x<-4.9: box(ST,I,(x,y,-7.4),(.84,.64,.5),(34,26,30),e=1); continue
        for k in range(2): box(ST,I,(x+rnd.uniform(-.1,.1),y,-6.4-k*.9+rnd.uniform(-.2,.15)),(.95,.72,1),j((112,76,64),16))
# painting slab
PX,PY,PZ=-3.3,3.75,-5.45
box(ST,I,(PX,PY,PZ-.1),(2.9,2.3,.2),(206,170,128))
for _ in range(90):
    box(ST,I,(PX+rnd.uniform(-1.38,1.38),PY+rnd.uniform(-1.08,1.08),PZ+.003+rnd.random()*.003),(rnd.uniform(.08,.22),rnd.uniform(.05,.14),.008),j((198,160,118),12),fl=0)
def paint(L,dx,dy,w,h,c,r=0,z=0.02):
    box(L,I,(PX+dx,PY+dy,PZ+z),(w,h,.012),c,r=(0,0,r),fl=0)
RED=(150,58,36); DK=(60,36,28)
def stick(L,dx,dy,c,s=1,z=.02):
    paint(L,dx,dy+.19*s,.11*s,.11*s,c,z=z);paint(L,dx,dy,.055*s,.25*s,c,z=z);paint(L,dx,dy+.04*s,.28*s,.045*s,c,.25,z=z)
    paint(L,dx-.06*s,dy-.19*s,.05*s,.2*s,c,-.45,z=z);paint(L,dx+.06*s,dy-.19*s,.05*s,.2*s,c,.45,z=z)
# cave mouth under the painting
box(ST,I,(PX,1.15,-5.65),(2.2,2.3,.3),(30,22,28),e=1)
box(ST,I,(PX,.9,-5.48),(1.5,1.8,.04),(16,12,18),e=1)
for sx in (-1.3,1.3):
    for k in range(4): box(ST,I,(PX+sx+rnd.uniform(-.08,.08),.3+k*.58,-5.35),(.5,.6,.55),j((128,104,88),14))
for k in range(6): box(ST,I,(PX-1.25+k*.5,2.45+rnd.uniform(-.04,.06),-5.3),(.54,.36,.6),j((136,110,92),14))
# mountains
def peak(x,z,h,w,c):
    n=14
    for i in range(n):
        f=i/n; cc=(255,222,200) if f>.66 else j(c,5)
        box(ST,I,(x+rnd.uniform(-.2,.2),h*(i+.5)/n,z+(.3 if f>.66 else 0)),(w*(1-f*.93),h/n*1.03,w*(1-f*.93)*.6),cc,r=(0,.35,0),fl=0)
peak(-9,-48,16,19,(150,94,108));peak(6,-52,19,22,(138,86,106));peak(17,-46,13,16,(166,104,108));peak(-20,-44,11,15,(166,104,108))
# hills and pines
for x,z,w,h in [(-10,-24,12,2.4),(9,-28,13,3),(-2,-32,14,2)]:
    box(ST,I,(x,h/2,z),(w,h,5),(92,128,42));box(ST,I,(x,h+.4,z),(w*.6,.9,4),(116,148,44))
def pine(x,z,s,y=0):
    box(ST,I,(x,y+.6*s,z),(.35*s,1.2*s,.35*s),(122,66,34))
    for i,wd in enumerate([1.8,1.45,1.1,.75,.4]):
        box(ST,I,(x,y+(1.2+i*.55)*s,z),(wd*s,.6*s,wd*s),j((48+i*14,104+i*13,36+i*3),8),r=(0,.5,0))
for x in [-9,-7,-5.6,-3.8,-2.2,-.8,.9,7,8.5,10]:
    pine(x+rnd.uniform(-.4,.4),rnd.uniform(-19,-12),rnd.uniform(.9,1.5))
for x,z,s in [(4.9,-7.5,1.2),(6.3,-9,1.5),(-1.6,-10,.9),(1.0,-11.5,1.1),(-8,-10,1.3),(5.5,-2,0.9),(-6,0,1.0)]: pine(x,z,s)
# cliff for waterfall
for xi in range(8):
    for yi in range(8):
        x=1.3+xi*.9;h=.45+yi*.8
        if yi>6-abs(xi-3.5)*.7+1: continue
        box(ST,I,(x,h,-18+rnd.uniform(-.25,.25)-(yi*.12)),(.95,.82,1.6),j((150,86,62),14))
for x in [1.8,2.8,5.8,6.8]: pine(x,-18.6,.7,4.6)
box(ST,I,(4.2,.04,-15.6),(4.4,.14,3),(122,150,180),fl=0)
# drying rack with furs (right)
for x in [2.55,4.45]:
    box(ST,I,(x,1.15,-5.6),(.16,2.3,.16),(120,82,50))
box(ST,I,(3.5,2.3,-5.6),(2.2,.14,.14),(132,92,56))
for x,c,h in [(2.95,(170,118,70),1.25),(3.55,(214,182,130),1.0),(4.1,(128,92,66),1.35)]:
    box(ST,I,(x,2.27-h/2,-5.55),(.5,h,.08),c)
    for _ in range(5): box(ST,I,(x+rnd.uniform(-.18,.18),2.27-rnd.uniform(.15,h-.15),-5.49),(.13,.11,.02),(90,60,42))
def pot(x,z,s,c):
    for yy,wd,hh in [(.09,.42,.18),(.33,.62,.32),(.55,.46,.14),(.68,.34,.14),(.77,.44,.07)]:
        box(ST,I,(x,yy*s,z),(wd*s,hh*s,wd*s),c,r=(0,.6,0))
    box(ST,I,(x,.36*s,z),(.66*s,.07*s,.66*s),(232,200,150),r=(0,.6,0))
pot(-1.75,3.3,1.15,(186,100,66));pot(-1.15,3.9,.8,(206,130,80));pot(-2.3,2.2,.85,(150,86,62));pot(-3.0,-1.0,1.1,(186,100,66))
# campfire base
FX,FZ=1.75,3.5
for i in range(9):
    a=i/9*6.283; box(ST,I,(FX+math.cos(a)*.55,.12,FZ+math.sin(a)*.5),(.28,.24,.26),j((138,134,130),12),r=(0,-a,0))
for a in [0,1.05,2.1]: box(ST,I,(FX,.18,FZ),(.9,.16,.16),(104,68,42),r=(0,a,0))
# berry bush
BX,BZ=2.05,.6
def bush():
    for x,y,z,s in [(0,.55,0,1.05),(-.55,.45,.15,.75),(.55,.45,.1,.8),(0,1.15,-.05,.75),(-.38,.95,.1,.55),(.42,.92,.05,.55)]:
        box(ST,I,(BX+x,y,BZ+z),(s,s*.9,s*.8),j((66,128,36),10),r=(0,rnd.uniform(-.4,.4),0))
    for _ in range(70):
        x=rnd.uniform(-.8,.8);y=rnd.uniform(.2,1.55)
        box(ST,I,(BX+x,y,BZ+rnd.uniform(.3,.56)-abs(x)*.15),(.17,.12,.08),j((132,176,48),14),r=(0,0,rnd.uniform(-.8,.8)),fl=0)
bush()
STA=np.array(ST,np.float32)

# ---------- dynamic ----------
SKIN=(200,134,90);HAIR=(58,36,22);FUR=(227,154,53)
CATCH=[1.25+i*.68+[0,.08,-.06,.05,-.04,.1,-.08,.02,.07,-.05,.03,-.07,.06,0][i] for i in range(14)]
FALLX=[.95,1.2,.75,1.35,1.0,.7,1.25,.9,1.4,.8,1.15,.72,1.3,1.0]
SWAP=CATCH[12]+.05
def disc(L,P,p,r,c,d=.02,e=1):
    for k in range(8): box(L,P,p,(2*r*math.cos(math.pi/16),2*r*math.sin(math.pi/16),d*(1+k*.04)),c,r=(0,0,k*math.pi/8),e=e,fl=0)
def berry(L,p,s=1):
    P=M(p,s=s)
    box(L,P,(0,0,0),(.3,.26,.26),(222,36,74),fl=1);box(L,P,(0,0,0),(.24,.33,.24),(222,36,74));box(L,P,(0,0,0),(.24,.25,.33),(230,42,80))
    box(L,P,(-.07,.07,.17),(.07,.07,.02),(255,190,200),e=1);box(L,P,(0,.2,0),(.16,.05,.1),(70,150,50))
def club(L,P):
    for y,w,h in [(0,.16,.4),(-.34,.21,.3),(-.66,.31,.36),(-.98,.42,.34)]:
        box(L,P,(0,y,0),(w,h,w),(150,98,56))
    for p in [(.23,-.9,0),(-.23,-1.05,0),(0,-.95,.23),(.1,-1.18,.05),(.17,-.68,.1)]: box(L,P,p,(.11,.11,.11),(196,150,96))
def fish(L,P):
    C=(66,168,222)
    box(L,P,(0,.02,0),(.36,.16,.1),(40,128,190));box(L,P,(0,-.1,0),(.16,.2,.14),C)
    box(L,P,(0,-.34,0),(.34,.3,.18),C);box(L,P,(0,-.66,0),(.46,.38,.22),C);box(L,P,(0,-.99,0),(.36,.32,.2),C)
    box(L,P,(0,-1.2,0),(.2,.12,.14),C)
    box(L,P,(.05,-.66,.12),(.24,.7,.02),(196,232,246));box(L,P,(-.3,-.62,0),(.16,.3,.05),(255,150,70));box(L,P,(.29,-.6,0),(.12,.24,.05),(255,150,70))
    box(L,P,(-.07,-1.02,.11),(.13,.13,.03),(255,255,255),e=1);box(L,P,(-.07,-1.03,.13),(.065,.065,.02),(20,20,30))
    box(L,P,(0,-1.23,.08),(.13,.035,.02),(30,60,100))
GX=-.45; GZ=1.0; GS=1.25
def grug(L,t,o):
    bob=math.sin(t*2.6)*.015
    B=M((GX,o.get('dip',0),GZ),(0,o.get('turn',0),0),GS)
    for sx in (-.22,.22):
        box(L,B,(sx,.27,0),(.27,.54,.3),SKIN);box(L,B,(sx,.06,.08),(.33,.13,.46),SKIN)
    U=B@M((0,bob,0))
    box(L,U,(0,.93,0),(.82,.82,.48),FUR);box(L,U,(-.2,1.35,0),(.3,.16,.5),FUR);box(L,U,(.2,1.33,0),(.34,.1,.49),SKIN)
    for k,sx in enumerate((-.34,-.12,.12,.34)): box(L,U,(sx,.47-(k%2)*.06,0),(.2,.18,.5),FUR)
    for p in [(-.24,1.1),(.2,.92),(-.1,.72),(.28,.63),(.02,1.0)]: box(L,U,(p[0],p[1],.25),(.14,.12,.02),(90,52,24))
    box(L,U,(0,.78,0),(.85,.09,.51),(120,80,46))
    Hd=U@M((0,1.38,0),(o.get('nod',0),o.get('head',0),o.get('tilt',0)))
    box(L,Hd,(0,.36,0),(.82,.68,.66),SKIN)
    box(L,Hd,(0,.76,-.03),(.92,.2,.76),HAIR);box(L,Hd,(0,.4,-.36),(.94,.82,.14),HAIR)
    for sx,sy,s in [(-.34,.9,.22),(-.08,.94,.26),(.2,.9,.2),(.38,.84,.16),(-.47,.55,.2),(.47,.55,.2)]: box(L,Hd,(sx,sy,0),(s,s,.4),HAIR,r=(0,0,sx))
    blink= (t%3.7)<.12
    look=o.get('eye',(0,0))
    for sx in (-.2,.2):
        if blink: box(L,Hd,(sx,.47,.36),(.26,.045,.03),(30,18,14))
        else:
            disc(L,Hd,(sx,.47,.345),.168,(255,252,246))
            px,py=sx*.85+look[0]*1.6,.462+look[1]*1.6
            disc(L,Hd,(px,py,.375),.085,(38,22,16))
            disc(L,Hd,(px+.028,py+.03,.402),.028,(255,255,255))
        box(L,Hd,(sx,.69+(.04 if o.get('open') else 0),.38),(.27,.05,.05),HAIR,r=(0,0,-sx*.35))
    box(L,Hd,(0,.33,.39),(.19,.2,.13),(188,116,78))
    box(L,Hd,(0,.1,.32),(.74,.3,.12),HAIR);box(L,Hd,(0,-.08,.3),(.5,.2,.12),HAIR);box(L,Hd,(-.36,.25,.2),(.14,.4,.3),HAIR);box(L,Hd,(.36,.25,.2),(.14,.4,.3),HAIR)
    if o.get('open'): box(L,Hd,(0,.16,.39),(.22,.14,.02),(96,28,24))
    else:
        box(L,Hd,(0,.155,.39),(.2,.04,.02),(112,34,26))
        for k in (-1,1): box(L,Hd,(k*.13,.185,.39),(.11,.04,.02),(112,34,26),r=(0,0,k*.6))
    box(L,Hd,(-.0,.245,.39),(.4,.07,.05),HAIR)
    # arms (screen-left holds club/fish)
    A=U@M((-.5,1.23,0),(.95,0,-.16) if o.get('noitem') else (0,0,-.72))
    box(L,A,(0,-.29,0),(.24,.62,.27),SKIN);box(L,A,(0,-.66,0),(.28,.24,.3),SKIN)
    hand=A@M((0,-.66,.06),(0,0,.72+math.pi-.42))
    o['item']=(hand@M((0,.12,.08))@np.array([0,-.55,0,1]))[:3]
    if not o.get('noitem'): (fish if o.get('fish') else club)(L,hand@M((0,.12,.08)))
    ax=o.get('ax',0)
    A2=U@M((.5,1.23,0),(-.55,0,.75+ax*.35))
    box(L,A2,(0,-.3,0),(.24,.64,.27),SKIN);box(L,A2,(0,-.68,0),(.27,.23,.3),SKIN)
    hp=(B@A2.__class__(np.linalg.inv(B)@A2) if False else A2)[:3,:]@np.array([0,-.72,0,1])
    return hp
def basket(L,p,heap=0):
    P=M(p)
    box(L,P,(0,-.14,0),(.62,.1,.5),(150,104,56))
    for z in (-.27,.27): box(L,P,(0,.02,z),(.72,.3,.07),(186,136,74))
    for x in (-.33,.33): box(L,P,(x,.02,0),(.07,.3,.52),(170,122,66))
    box(L,P,(0,.17,.28),(.8,.08,.09),(212,166,96))
    for x in (-.22,0,.22): box(L,P,(x,0,.31),(.06,.3,.02),(150,104,56))
    pts=[(-.2,.1,.05),(0,.1,.1),(.2,.1,.02),(-.1,.12,-.12),(.12,.12,-.1),(-.12,.3,0),(.1,.31,.02),(0,.46,0)]
    for q in pts[:heap]: berry(L,(p[0]+q[0],p[1]+q[1],p[2]+q[2]),.85)
IV=(250,240,214)
def mammoth(L,x,z,face,walk,trunk=None,carry=False,s=1.0,bob=0,y=0,chew=0):
    # local +x is forward
    P=M((x,y+abs(math.sin(walk*math.pi))*.07+bob,z),(0,0 if face>0 else math.pi,0),s)
    C=(128,82,52);D=(100,62,40);LT=(152,102,64)
    for i,(lx,lz) in enumerate([(.95,.45),(.95,-.45),(-.85,.45),(-.85,-.45)]):
        a=math.sin(walk*math.pi+(0 if i in (0,3) else math.pi))*.28
        G=P@M((lx,1.45,lz),(0,0,a))
        box(L,G,(0,-.66,0),(.56,1.34,.52),D);box(L,G,(0,-1.34,0),(.66,.2,.62),(78,50,34))
        for t in (-.18,0,.18): box(L,G,(.34,-1.38,t),(.04,.1,.13),IV)
    box(L,P,(0,2.0,0),(2.7,1.5,1.4),C);box(L,P,(.55,2.9,0),(1.4,.6,1.3),C);box(L,P,(-.65,2.82,0),(1.2,.34,1.2),C);box(L,P,(.7,3.27,0),(.8,.24,1.0),LT)
    r=random.Random(3)
    for k in range(46):
        xx=-1.3+(k%23)*.118; side=.72 if k<23 else -.72
        h=r.uniform(.25,.62); box(L,P,(xx,1.38-h/2+.12,side),(.12,h,.09),r.choice([C,D,D]))
        box(L,P,(xx+.02,r.uniform(1.7,2.95) if xx>-.2 else r.uniform(1.6,2.55),side),(.1,r.uniform(.2,.45),.05),r.choice([LT,D]),r=(0,0,.15))
    box(L,P,(-1.42,1.95,0),(.14,.8,.18),D,r=(0,0,-.3))
    H=P@M((1.65,2.55,0),(0,0,-chew*.08))
    box(L,H,(0,0,0),(1.0,1.2,1.15),C);box(L,H,(-.08,.72,0),(.74,.3,.9),C);box(L,H,(-.1,.95,0),(.45,.18,.6),LT)
    for t in (-.25,0,.25): box(L,H,(-.02,1.1,t),(.14,.22,.14),D,r=(0,0,t))
    for sz in (.6,-.6):
        box(L,H,(-.42,-.08,sz*1.12),(.22,.86,.5),D,r=(0,sz*.5,0))
        disc(L,H,(.24,.2,sz*.98),.15,(255,252,246),.03);disc(L,H,(.28,.19,sz*1.02),.078,(38,22,16),.03);disc(L,H,(.31,.22,sz*1.06),.026,(255,255,255),.02)
        q=[(.48,-.42),(.72,-.82),(1.02,-1.06),(1.36,-1.04),(1.6,-.82),(1.68,-.55)]
        for k,(tx,ty) in enumerate(q):
            w=.24-.025*k; box(L,H,(tx,ty,sz*(.58+.04*k)),(.38,w,w),IV,r=(0,0,[-1.0,-.7,-.3,.2,.8,1.3][k]))
    # trunk: chain toward target (local H coords)
    pts=trunk or [(.6,-.2),(.78,-.7),(.8,-1.2),(.84,-1.65),(1.0,-1.98),(1.24,-2.05)]
    sw=math.sin(walk*math.pi*.5)*.06
    pts=[(px+sw*k*.3,py) for k,(px,py) in enumerate(pts)]
    for k in range(len(pts)-1):
        (ax,ay),(bx,by)=pts[k],pts[k+1]
        d=math.hypot(bx-ax,by-ay); w=.46-.052*k
        box(L,H,((ax+bx)/2,(ay+by)/2,0),(d+w*.45,w,w),C if k%2 else (118,76,48),r=(0,0,math.atan2(by-ay,bx-ax)))
    if carry: club(L,H@M((pts[-1][0],pts[-1][1],.0),(0,0,1.9),.95))
def ambient(L,t):
    for i,(x,y,z,s) in enumerate([(-9,15.5,-40,1.3),(5,13.5,-38,1.0),(13,17,-42,1.4),(-2,19,-44,1.1),(-15,12,-36,.9)]):
        xx=(x+t*.18+22)%44-22
        for dx,dy,w,h in [(0,0,4.2,1),(.3,.75,2.4,.9),(-1.4,.45,1.6,.7),(1.7,.3,1.5,.6)]:
            box(L,I,(xx+dx*s,y+dy*s,z+dy),(w*s,h*s,1.4*s),(255,206,170),e=1,fl=0)
    for i in range(5):
        x=(-9+i*1.1+t*.75+9)%22-11; y=8.6+(i%3)*.55+math.sin(t*1.3+i)*.2; f=math.sin(t*8+i*1.7)*.55
        P=M((x,y,-22))
        box(L,P,(0,0,0),(.24,.13,.13),(48,28,40),fl=0)
        for sg in (-1,1): box(L,P,(sg*.25,math.sin(f)*.14,0),(.36,.06,.14),(48,52,70),r=(0,0,sg*f),fl=0)
    # waterfall
    box(L,I,(4.2,2.8,-16.7),(1.3,5.6,.3),(150,190,220),e=1,fl=0)
    r=random.Random(5)
    for i in range(46):
        x=4.2+r.uniform(-.6,.6); y=5.5-((t*r.uniform(2.6,3.6)+r.random()*5.5)%5.5)
        box(L,I,(x,y,-16.52),(.09,r.uniform(.25,.6),.02),(255,236,224),e=1,fl=0)
    for i in range(12):
        box(L,I,(4.2+r.uniform(-.9,.9),.2+abs(math.sin(t*3+i))*.3,-16.2+r.uniform(-.2,.4)),(.3,.22,.2),(255,232,214),e=1,fl=0)
    for i in range(16):
        x=((i*2.37)%7)-3.5+math.sin(t*.9+i)*.3; y=.5+((i*1.31)%3.2)+math.sin(t*1.7+i*2)*.2
        disc(L,I,(x,y,-2.0+((i*1.7)%5)),.035+.012*math.sin(t*5+i),[(255,212,48),(240,84,96),(200,100,245),(255,255,255)][i%4])
    # fire
    for i in range(14):
        a=i*2.4; ph=(t*1.7+i*.173)%1
        rr=(1-ph)*.24; s=(1-ph)*.26+.04
        box(L,I,(FX+math.cos(a)*rr,.26+ph*.85,FZ+math.sin(a)*rr),(s,s*1.4,s),(255,lerp(110,225,(1-ph)),40),r=(0,a+t,0),e=1,fl=0)
    for i in range(11):
        ph=(t*.22+i/11)%1; s=.1+ph*.26
        if ph<.85: box(L,I,(FX+.1+ph*.9+math.sin(ph*9+i)*.12,1.1+ph*2.6,FZ-ph*.8),(s*(1-ph*.6),)*3,(214,216,222),r=(ph*2,i,ph),e=1,fl=0)

# ---------- timeline ----------
def story(t):
    if t<3.6: return 0.
    if t<22.0: return t-3.6
    if t<30.6: return lerp(2.0,9.0,clamp((t-22.4)/8.2))
    return 30.
def mam_story(s): return lerp(6.4,-7.2,clamp((s-1.0)/10.4))
MAIN=((0,5.2,15.6),(0,2.35,-1.5),42)
def mix(a,b,x): x=ease(x); return tuple(tuple(lerp(p,q,x) for p,q in zip(u,v)) if isinstance(u,tuple) else lerp(u,v,x) for u,v in zip(a,b))
PCAM=((PX,3.9,2.8),(PX,4.0,PZ),38)
def scene(t):
    L=[]; s=story(t); ambient(L,t)
    cam=MAIN; o={}; heap=0; showb=True; bpos=None; info={}
    replay=22.0<=t<30.6
    o['fish']= s>=SWAP and not replay
    o['noitem']= 14.8<=t<22.0 or 30.6<=t<51.2 or 53.8<=t<57.4
    ax=0
    counting = 3.6<=t<14.8 or 22.0<=t<30.6
    if counting:
        nxt=[i for i,c in enumerate(CATCH) if c>s-.1]
        if nxt:
            i=nxt[0]; prev=FALLX[i-1] if i else 1.1
            ax=lerp(prev,FALLX[i],ease((s-(CATCH[i]-.6))/.45))
        else: ax=FALLX[-1]
        ax=(ax-1.05)
        o['eye']=(.025,.02); o['head']=.12; o['tilt']=-.04
        if any(0<=s-c<.16 for c in CATCH): o['open']=True
    o['ax']=ax
    if t<3.6: cam=mix(((0,5.6,17),(0,2.5,-1.5),43),MAIN,t/3.2)
    if 17<=t<19.6: o['open']=True; o['dip']=abs(math.sin((t-17)*6))*.12*clamp(1-(t-17)/1.5)
    if 19.6<=t<22: o['eye']=(-.04,.02); o['head']=-.15; o['tilt']=.08
    if 30.6<=t<35.8:
        cam=mix(MAIN,((-.2,4.2,11.5),(-.3,2.5,0),41),(t-30.6)/4.5); o['eye']=(0,0); ax=0
    if 43.2<=t<48.2:
        cam=((1.0,4.6,16),(1.0,2.2,0),42); heap=8 if t<45.3 else max(0,8-int((t-45.3)/.18))
        o['eye']=(-.02,.05); o['nod']=-.18; o['head']=-.2
    if 48.2<=t<51.2:
        cam=((GX,3.1,8.2),(GX,2.85,GZ),29); o['noitem']=True; o['eye']=(.04*math.sin((t-48.2)*3.2),0); o['tilt']=.09*math.sin((t-48.2)*1.6)
    if 53.8<=t<57.4:
        o['nod']=.32; o['eye']=(.02,-.04); o['ax']=-.2
        cam=mix(MAIN,((0,4.8,14.5),(0,2.5,-1.5),42),(t-53.8)/3.4)
    if t>=57.4:
        u=t-57.4; o['head']=.55*math.sin(u*3.3); o['turn']=.25*math.sin(u*3.3-.5); o['eye']=(.04*math.sin(u*3.3),-.03); o['nod']=.14; o['dip']=-.05
        cam=((0,4.8,15),(0,2.35,-1.5),42)
    hand=grug(L,t,o)
    if 51.2<=t<53.8:
        q=tuple(float(v) for v in o['item']); k=ease((t-51.2)/1.2)
        cam=((q[0]-.15,q[1]+lerp(.9,.55,k),q[2]+lerp(8.6,7.0,k)),(q[0],q[1]+.12,q[2]),lerp(27,23,k))
    hp=(float(hand[0]),float(hand[1])+.1,float(hand[2])+.1)
    if 53.8<=t<57.4:
        P=M((hp[0]-.08,hp[1]+.16,hp[2]+.1),(-.5,-.15,0))
        box(L,P,(0,0,0),(.42,.66,.09),(96,96,104));box(L,P,(0,0,.05),(.33,.54,.02),(150,226,255),e=1)
    elif t<57.4: basket(L,(hp[0],hp[1]+.08,hp[2]+.05),heap)
    else: basket(L,(1.05,.18,1.9),0)
    # falling berries
    if counting:
        for i,c in enumerate(CATCH):
            u=(s-(c-.8))/.8
            if 0<=u<1:
                x=GX+1.62+(FALLX[i]-1.05)*.7
                tx,ty,tz=hp[0],hp[1]+.2,hp[2]
                berry(L,(lerp(x,tx,ease(u*1.1)),lerp(6.6,ty,u*u*.6+u*.4),tz+.05),1.15)
            if 0<=s-c<.22:
                for k in range(6):
                    a=k*1.05; r=(s-c)*2.2
                    box(L,I,(hp[0]+math.cos(a)*r,hp[1]+.25+abs(math.sin(a))*r,hp[2]+.3),(.08,.08,.08),(255,120,150),e=1,fl=0)
    # mammoth
    if counting and 1.0<s<11.4:
        mx=mam_story(s); walk=s/.62
        mammoth(L,mx,-3.5,-1,walk); info['mam']=(mx-.45,2.0,-3.5)
    if 43.2<=t<48.2:
        u=ease((t-43.2)/1.7); mx=lerp(9,4.35,u)
        g=ease((t-44.6)/.7); lift=ease((t-46.3)/.6)*(1-ease((t-47.3)/.6))
        base=[(.6,-.2),(.78,-.7),(.8,-1.2),(.84,-1.65),(1.0,-1.98),(1.24,-2.05)]
        reach=[(.6,-.2),(1.1,-.7),(1.55,-1.0),(1.95,-1.15),(2.35,-1.15),(2.7,-1.0)]
        eat=[(.6,-.2),(1.15,-.65),(1.45,-1.0),(1.4,-1.35),(1.05,-1.35),(.8,-1.05)]
        tr=[(lerp(lerp(a[0],b[0],g),c[0],lift),lerp(lerp(a[1],b[1],g),c[1],lift)) for a,b,c in zip(base,reach,eat)]
        mammoth(L,mx,.7,-1,(1-u)*8,trunk=tr,chew=math.sin(t*14) if t>46 else 0)
        if t>=46:
            for k in range(5):
                ph=(t*2+k*.2)%1
                box(L,I,(mx-2.2-ph*.5,1.9-ph*1.2,1.3),(.09,.09,.09),(220,36,74),e=1,fl=0)
    if 53.8<=t<57.4:
        u=ease((t-54.3)/2.2)
        mammoth(L,1.7,-2.6,-1,(1-u)*2,s=1.15,y=lerp(-.2,0,u))
    if t>=57.4:
        mx=lerp(2.6,-1.6,(t-57.4)/2.4)
        mammoth(L,mx+1.2,-3.5,-1,(t-57.4)/.6,carry=True,trunk=[(.6,-.2),(1.0,-.6),(1.35,-.75),(1.7,-.65),(1.9,-.35),(1.95,0)])
    if not 35.8<=t<43.2:
        for dx,dy in [(-.9,-.3),(-.55,-.35),(.95,.15)]: stick(L,dx,dy,RED,1.1)
        for dx,dy,w,h in [(.1,.25,.85,.45),(.55,.42,.34,.34),(.76,.18,.09,.45),(-.2,-.1,.11,.3),(.05,-.1,.11,.3),(.3,-.1,.11,.3),(.5,-.1,.11,.3),(.8,-.04,.22,.08)]:
            paint(L,dx-.15,dy,w,h,DK)
    # cave painting story
    if 35.8<=t<43.2:
        u=t-35.8
        cam=mix(MAIN if u<0 else ((-1.5,3.6,9),(-2.8,2.4,-3),34),PCAM,u/1.1)
        if t<40.2:
            pos=[(-.85,.45),(0,.75),(.85,.42),(-.8,-.55),(.82,-.55),(0,-.72)]
            for i,(dx,dy) in enumerate(pos): stick(L,dx,dy,RED if i%2 else DK,1.15)
            seq=[0,1,2,4,5,3]; q=(u*2.0)%6; a=pos[seq[int(q)]]; b=pos[seq[(int(q)+1)%6]]; f=q%1
            paint(L,lerp(a[0],b[0],f),lerp(a[1],b[1],f)+.12+math.sin(f*math.pi)*.2,.14,.14,(232,116,30),z=.05)
            gx=lerp(-1.2,1.2,clamp((u-.8)/3.4)); w=math.sin(u*9)*.05; K=(34,28,30); Z=.04
            for dx,dy,ww,hh,rr in [(0,0,.34,.4,0),(.03,.29,.24,.22,0),(-.22,-.02,.1,.42,-.25+w*3),(.22,-.02,.1,.42,.25+w*3),(-.1,-.27,.12,.2,w*4),(.11,-.27,.12,.2,-w*4)]:
                paint(L,gx+dx,dy+abs(w)*.5,ww,hh,K,rr,z=Z)
            paint(L,gx+.04,.29,.15,.09,(150,120,100),z=.055);paint(L,gx,-.0,.2,.2,(80,70,72),z=.055)
        else:
            lit=ease((u-4.6)/.8)
            for i in range(10):
                dx=-1.0+(i%5)*.5; dy=.35 if i<5 else -.45
                missed=i in (1,3,5,7,9)
                stick(L,dx,dy,RED if (missed and lit>.5) else DK,1.3)
                if missed and u>4.9+i*.07:
                    for qx,qy,qw,qh in [(-.05,.5,.05,.05),(0,.54,.09,.045),(.05,.5,.05,.06),(.02,.45,.05,.05),(0,.4,.045,.05),(0,.32,.05,.045)]:
                        paint(L,dx+qx,dy+qy,qw,qh,RED,z=.05)
    D=np.array(L,np.float32)
    return cam,np.vstack([STA,D]),info

# ---------- overlays ----------
FB=os.path.join(ROOT,"fonts","Poppins-Bold.ttf")
CACHE={}
def card(text,size=64,color=(255,255,255),bg=(34,24,20,205),maxw=940):
    k=(text,size,color,bg)
    if k in CACHE: return CACHE[k]
    f=ImageFont.truetype(FB,size); lines=[]
    for part in text.split('\n'):
        cur=''
        for w in part.split():
            n=(cur+' '+w).strip()
            if f.getlength(n)>maxw-80 and cur: lines.append(cur);cur=w
            else: cur=n
        lines.append(cur)
    lh=int(size*1.34); w=int(max(f.getlength(l) for l in lines))+80; h=lh*len(lines)+44
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],36,fill=bg)
    for i,l in enumerate(lines): d.text((w/2,22+lh*i+lh/2),l,font=f,fill=color,anchor='mm')
    CACHE[k]=np.array(im); return CACHE[k]
def put(fr,im,cx,cy,scale=1,alpha=1):
    if scale!=1: im=cv2.resize(im,None,fx=scale,fy=scale,interpolation=cv2.INTER_LINEAR)
    h,w=im.shape[:2]; x=int(cx-w/2); y=int(cy-h/2)
    x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    s=im[y0-y:y1-y,x0-x:x1-x]; a=s[...,3:4].astype(np.float32)/255*alpha
    fr[y0:y1,x0:x1]=(fr[y0:y1,x0:x1]*(1-a)+s[...,:3]*a+.5).astype(np.uint8)
Y=(255,210,63)
def project(cam,p):
    c,tg,fov=cam; c=np.array(c,float); F=np.array(tg,float)-c; F/=np.linalg.norm(F)
    R=np.cross(F,[0,1,0]); R/=np.linalg.norm(R); U=np.cross(R,F); d=np.array(p)-c
    f=H/2/math.tan(math.radians(fov)/2); z=d@F
    return W/2+f*(d@R)/z, H/2-f*(d@U)/z
def post(fr,t,cam,info):
    sm=cv2.resize(fr,(270,480),interpolation=cv2.INTER_AREA)
    br=cv2.subtract(sm,(195,195,195,0)); br=cv2.GaussianBlur(br,(0,0),7)
    fr=cv2.addWeighted(fr,1,cv2.resize(br,(W,H)),.7,0)
    hsv=cv2.cvtColor(fr,cv2.COLOR_RGB2HSV); hsv[...,1]=cv2.multiply(hsv[...,1],1.08); fr=cv2.cvtColor(hsv,cv2.COLOR_HSV2RGB)
    if 22.0<=t<30.6:
        if 'mam' in info:
            x,y=project(cam,info['mam']); k=ease((t-22.6)/.6)
            if k>0:
                ov=fr.copy()
                cv2.ellipse(ov,(int(x*16),int(y*16)),(int(285*16),int(235*16)),-100,0,360*k,(120,0,0),30,cv2.LINE_AA,4)
                cv2.ellipse(ov,(int(x*16),int(y*16)),(int(285*16),int(235*16)),-100,0,360*k,(245,35,35),18,cv2.LINE_AA,4)
                fr=ov
        put(fr,card("◀◀ REPLAY" if False else "REPLAY",46,bg=(220,40,40,230)),170,150)
        if t<22.45:
            a=1-(t-22.0)/.45
            for i in range(0,H,60):
                off=int(a*140*math.sin(i*.13+t*60)); fr[i:i+30]=np.roll(fr[i:i+30],off,1)
    if 17.0<=t<19.6:
        put(fr,card("14",260,Y,(34,24,20,215)),W/2,700,lerp(.5,1,ease((t-17)/.25)))
    if 3.0<=t<4.3: put(fr,card("GO!",150,Y),W/2,640,lerp(.6,1,ease((t-3.0)/.18)))
    return fr

def run(times,sink):
    r=subprocess.Popen([os.path.join(HERE,'berries_bin')],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    for t in times:
        cam,B,info=scene(t)
        r.stdin.write(np.array([*cam[0],*cam[1],cam[2],len(B)],np.float32).tobytes()+B.astype(np.float32).tobytes()); r.stdin.flush()
        fr=np.frombuffer(r.stdout.read(W*H*3),np.uint8).reshape(H,W,3).copy()
        sink(t,post(fr,t,cam,info))
    r.stdin.close(); r.wait()

# ---------- voice, timing, sound ----------
src=open(os.path.join(ROOT,"make_video.py")).read().split("async def main")[0]
mv={"__file__":os.path.join(ROOT,"make_video.py"),"__name__":"mv"}
sys.path.insert(0,ROOT); exec(src,mv)                       # the project's own voice and word captions
mv["CAPTION_Y"]=.75; mv["ENERGY"]=(10,2,4)
TEST="--test" in sys.argv
# (start, end) on the picture timeline, and what Andrew says there
LINES=[(0,3.6,"Quick test. Count every berry Grug catches. Don't miss one. Ready? Go."),
(3.6,14.8,None),
(14.8,17.0,"Got your number?"),
(17.0,19.6,"It's fourteen. Nice if you got it."),
(19.6,22.0,"But... did you see the mammoth?"),
(22.0,26.6,"No? Watch again."),
(26.6,30.6,"Huge. Hairy. Walked right behind him."),
(30.6,35.8,"It's called inattentional blindness. When you focus hard on one thing, you can miss something obvious."),
(35.8,40.2,"Scientists tested it with people counting basketball passes. Someone in a gorilla suit walked through."),
(40.2,43.2,"About half the people missed the gorilla."),
(43.2,48.2,"Grug knows the feeling. Grug was so busy with berries, mammoth ate Grug's lunch."),
(48.2,51.2,"Oh, and if you did see the mammoth... what was Grug holding at the end?"),
(51.2,53.8,"Yeah. That used to be a club."),
(53.8,57.4,"So next time you're locked in on your phone, look up once in a while. There could be a mammoth."),
(57.4,59.8,"Grug is still looking for his club.")]
SR=24000
def voices():
    os.makedirs(os.path.join(HERE,"build"),exist_ok=True)
    base=[0.]; vid=[0.]; words=[]; clips=[]
    for i,(a,b,text) in enumerate(LINES):
        dur=b-a
        if text:
            path=os.path.join(HERE,"build",f"{i}.wav")
            mv["TEST"]=TEST
            marks=asyncio.run(mv["speak"](text,path,{"no":i,"mood":"happy"}))
            with wave.open(path) as f: au=np.frombuffer(f.readframes(f.getnframes()),np.int16).astype(np.float32)/32768
            end=marks[-1][1]+.2; au=au[:int(end*SR)]; lead=.12
            need=lead+end+.25
            # picture moments that need their time even when the line is short
            floor={0:3.6,3:2.4,4:2.2,5:2.6,6:4.0,10:4.6,12:2.6,14:3.2}.get(i,dur*.6)
            dur=max(need,floor)
            clips.append((vid[-1]+lead,au))
            words+=[(vid[-1]+lead+s,vid[-1]+lead+e,w) for s,e,w in marks]
        base.append(b); vid.append(vid[-1]+dur)
    return np.array(base),np.array(vid),words,clips

def soundtrack(base,vid,clips,total):
    n=int(total*SR); voice=np.zeros(n,np.float32); music=np.zeros(n,np.float32); fx=np.zeros(n,np.float32)
    rng=np.random.default_rng(1)
    def add(buf,t,sig,g=1.):
        i=int(t*SR); k=min(len(sig),n-i)
        if i>=0 and k>0: buf[i:i+k]+=sig[:k]*g
    def at(tb): return float(np.interp(tb,base,vid))
    def tt(d): return np.arange(int(d*SR))/SR
    def tone(f0,f1,d,dec):
        t=tt(d); f=f0*(f1/f0)**(t/d); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*dec)*np.minimum(1,t/.004)
    def noise(d,lo,hi):
        x=rng.standard_normal(int(d*SR)); X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X[(f<lo)|(f>hi)]=0
        return np.fft.irfft(X,len(x))
    def plop():
        a=tone(720,240,.16,22); b=tone(1400,700,.05,60); a[:len(b)]+=.25*b; return a
    def step(): t=tt(.35); return tone(75,45,.35,11)+noise(.35,40,220)*np.exp(-t*14)*.8
    for t,au in clips: add(voice,t,au)
    if np.abs(voice).max()>0: voice*=.8/np.percentile(np.abs(voice[voice!=0]),99.7)
    P=[261.6,293.7,329.6,392.0,440.0,523.3]; seq=[0,2,3,2,4,3,2,1,0,2,3,5,4,3,2,1]
    for k in range(int(total/.27)):
        t=k*.27; p=k%8
        if p in (0,3,4): add(music,t,tone(110,55,.3,14),.45)
        if p in (2,6): add(music,t,tone(180,110,.2,20),.22); add(music,t,noise(.1,1200,6000)*np.exp(-tt(.1)*40),.1)
        add(music,t,noise(.05,4000,9000)*np.exp(-tt(.05)*90),.05)
        if k%2==0: f=P[seq[(k//2)%16]]; add(music,t,tone(f,f,.5,8),.13)
    add(fx,at(3.0),tone(520,780,.3,8),.35)
    for c in CATCH: add(fx,at(3.6+c),plop(),.5)
    last=None
    for f in range(int(total*FPS)):
        t=f/FPS; tb=float(np.interp(t,vid,base)); s=story(tb)
        if (3.6<=tb<14.8 or 22<=tb<30.6) and 1.0<s<11.4 and abs(mam_story(s))<6.5:
            k=int(s/.62)
            if k!=last: add(fx,t,step(),.22 if tb<20 else .36); last=k
    for k in range(5): add(fx,at(43.25+k*.38),step(),.35)
    wh=noise(.8,300,3000)*np.exp(-((tt(.8)-.45)/.18)**2); add(fx,at(22.0),wh,.6)
    add(fx,at(17.0),tone(880,880,1.2,3.5),.2)
    for k in range(5): add(fx,at(46.0+k*.3),noise(.14,300,2500)*np.exp(-tt(.14)*25),.3)
    add(fx,at(51.25),tone(180,520,.18,6),.3); add(fx,at(54.3),tone(70,55,1.3,2),.22)
    env=np.cumsum(np.insert(np.abs(voice),0,0))
    env=(env[np.minimum(np.arange(n)+1200,n)]-env[np.maximum(np.arange(n)-1200,0)])/2400
    music*=1-.65*np.clip(env/.05,0,1)          # music dips while Andrew talks
    m=np.tanh((voice+music*.45+fx*.7)*1.05); m[-SR//2:]*=np.linspace(1,0,SR//2)
    path=os.path.join(HERE,"build","mix.wav")
    with wave.open(path,"wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((m*30000).astype(np.int16).tobytes())
    return path

def main():
    subprocess.run(["gcc","-O3","-march=native","-ffast-math",os.path.join(HERE,"berries.c"),"-o",os.path.join(HERE,"berries_bin"),"-lm","-lpthread"],check=True)
    base,vid,words,clips=voices(); total=float(vid[-1])
    print(f"length {total:.1f} s")
    stills=[float(x) for x in sys.argv[2:] if x!="--test"] if len(sys.argv)>1 and sys.argv[1]=="stills" else None
    def over(fr,t):
        said=[(a,w) for a,_,w in words if a<=t]
        mv["CAPTION_Y"]=.87 if 48.2<=float(np.interp(t,vid,base))<51.2 else .75     # keep words off Grug's face
        if said and any(a-.05<=t<=b+.5 for a,b,_ in words): mv["caption"](fr,said[-1][1],t-said[-1][0])
        return fr
    if stills is not None:
        got=[]
        run([float(np.interp(t,vid,base)) for t in stills],lambda tb,f:got.append(cv2.resize(over(f,float(np.interp(tb,base,vid))),(360,640),interpolation=cv2.INTER_AREA)))
        rows=[np.hstack(got[i:i+4]+[np.zeros((640,360,3),np.uint8)]*(4-len(got[i:i+4]))) for i in range(0,len(got),4)]
        Image.fromarray(np.vstack(rows)).save("stills.png"); return
    mix=soundtrack(base,vid,clips,total)
    ff=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),"-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",mix,
        "-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p","-af","loudnorm=I=-14:TP=-1.5","-ar","48000","-c:a","aac","-b:a","192k",
        "-shortest","-movflags","+faststart","berries.mp4"],stdin=subprocess.PIPE)
    ts=[i/FPS for i in range(int(total*FPS))]; k=[0]
    def sink(tb,f):
        ff.stdin.write(over(f,ts[k[0]]).tobytes()); k[0]+=1
        if k[0]%240==0: print(k[0],"/",len(ts),flush=True)
    run([float(np.interp(t,vid,base)) for t in ts],sink)
    ff.stdin.close()
    if ff.wait(): sys.exit("ffmpeg failed")

if __name__=="__main__": main()
