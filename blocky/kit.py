"""The channel's blocky 3D assets: characters, props, animals and the valley set."""
import math, random
import numpy as np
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
    B=M((o.get('x',GX),o.get('dip',0),o.get('z',GZ)),(0,o.get('turn',0),0),GS*o.get('size',1))
    dave=o.get('who')=='dave'
    SKIN_,HAIR_=SKIN,HAIR
    FUR_=(58,120,214) if dave else FUR
    for sx in (-.22,.22):
        leg=B@M((sx,.54,0),(math.copysign(1,sx)*o.get('stride',0),0,0))
        box(L,leg,(0,-.27,0),(.27,.54,.3),(52,56,92) if dave else SKIN_);box(L,leg,(0,-.48,.08),(.33,.13,.46),(70,44,34) if dave else SKIN_)
    U=B@M((0,bob,0))
    box(L,U,(0,.93,0),(.82,.82,.48),FUR_);box(L,U,(-.2,1.35,0),(.3,.16,.5),FUR_);box(L,U,(.2,1.33,0),(.34,.1,.49),FUR_ if dave else SKIN)
    for k,sx in enumerate((-.34,-.12,.12,.34)): box(L,U,(sx,.47-(k%2)*.06,0),(.2,.18,.5),(52,56,92) if dave else FUR)
    for p in ([] if dave else [(-.24,1.1),(.2,.92),(-.1,.72),(.28,.63),(.02,1.0)]): box(L,U,(p[0],p[1],.25),(.14,.12,.02),(90,52,24))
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
    if dave:
        pass
    else: box(L,Hd,(0,.1,.32),(.74,.3,.12),HAIR);
    if not dave: box(L,Hd,(0,-.08,.3),(.5,.2,.12),HAIR);box(L,Hd,(-.36,.25,.2),(.14,.4,.3),HAIR);box(L,Hd,(.36,.25,.2),(.14,.4,.3),HAIR)
    if o.get('open'): box(L,Hd,(0,.16,.39),(.22,.14,.02),(96,28,24))
    else:
        box(L,Hd,(0,.155,.39),(.2,.04,.02),(112,34,26))
        for k in (-1,1): box(L,Hd,(k*.13,.185,.39),(.11,.04,.02),(112,34,26),r=(0,0,k*.6))
    if not dave: box(L,Hd,(-.0,.245,.39),(.4,.07,.05),HAIR)
    # arms (screen-left holds club/fish)
    A=U@M((-.5,1.23,0),o.get('larm') or ((.95,0,-.16) if o.get('noitem') else (0,0,-.72)))
    box(L,A,(0,-.29,0),(.24,.62,.27),SKIN);box(L,A,(0,-.66,0),(.28,.24,.3),SKIN)
    hand=A@M((0,-.66,.06),(0,0,.72+math.pi-.42))
    o['item']=(hand@M((0,.12,.08))@np.array([0,-.55,0,1]))[:3]
    if not o.get('noitem'): (fish if o.get('fish') else club)(L,hand@M((0,.12,.08)))
    ax=o.get('ax',0)
    A2=U@M((.5,1.23,0),o.get('rarm') or (-.55,0,.75+ax*.35))
    box(L,A2,(0,-.3,0),(.24,.64,.27),SKIN);box(L,A2,(0,-.68,0),(.27,.23,.3),SKIN)
    hp=A2[:3,:]@np.array([0,-.72,0,1])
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

