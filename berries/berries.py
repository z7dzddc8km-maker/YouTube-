import numpy as np, subprocess, sys, math, cv2, random, wave, asyncio, os
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,T=1080,1920,24,59.8
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
sys.path.insert(0,os.path.join(ROOT,"blocky"))
from kit import *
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
        r.stdin.write(np.array([*cam[0],*cam[1],cam[2],0,len(B)],np.float32).tobytes()+B.astype(np.float32).tobytes()); r.stdin.flush()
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
    subprocess.run(["gcc","-O3","-march=native","-ffast-math",os.path.join(ROOT,"blocky","render.c"),"-o",os.path.join(HERE,"berries_bin"),"-lm","-lpthread"],check=True)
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
