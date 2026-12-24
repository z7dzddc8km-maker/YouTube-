/* Small ray tracer: rounded boxes and ellipsoids.
   stdin per frame: int n; float cam[16]; Obj[n].  stdout: rgb24. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { float x,y,z; } V;
/* m = local-to-world rotation (row major). rad<0 = ellipsoid */
typedef struct { float c[3],h[3],m[9],col[3],glow,rad,pat; } Obj;
#define MAXO 2500
#define TILE 32
#define SG 96
static Obj B[MAXO]; static float R[MAXO]; static int N;
static V v(float x,float y,float z){V a={x,y,z};return a;}
static V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}
static V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}
static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static V norm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-12f));}
static V toL(const Obj*b,V p){const float*m=b->m;return v(m[0]*p.x+m[3]*p.y+m[6]*p.z,m[1]*p.x+m[4]*p.y+m[7]*p.z,m[2]*p.x+m[5]*p.y+m[8]*p.z);}
static V toW(const Obj*b,V p){const float*m=b->m;return v(m[0]*p.x+m[1]*p.y+m[2]*p.z,m[3]*p.x+m[4]*p.y+m[5]*p.z,m[6]*p.x+m[7]*p.y+m[8]*p.z);}

static int hit(int i,V o,V d,float tmax,float*t,V*n){
  const Obj*b=&B[i]; V p=sub(o,v(b->c[0],b->c[1],b->c[2]));
  float tc=-dot(p,d); V q=add(p,mul(d,tc));
  if(dot(q,q)>R[i]*R[i]) return 0;
  V po=toL(b,p), dr=toL(b,d);
  if(b->rad<0){
    V a=v(po.x/b->h[0],po.y/b->h[1],po.z/b->h[2]), e=v(dr.x/b->h[0],dr.y/b->h[1],dr.z/b->h[2]);
    float A=dot(e,e), Bq=dot(a,e), C=dot(a,a)-1, D=Bq*Bq-A*C;
    if(D<0) return 0;
    float th=(-Bq-sqrtf(D))/A; if(th<0.01f||th>tmax) return 0;
    *t=th;
    if(n){V h=add(po,mul(dr,th)); *n=norm(toW(b,v(h.x/(b->h[0]*b->h[0]),h.y/(b->h[1]*b->h[1]),h.z/(b->h[2]*b->h[2]))));}
    return 1;
  }
  float P[3]={po.x,po.y,po.z}, D[3]={dr.x,dr.y,dr.z}, t0=-1e30f,t1=1e30f; int ax=0; float sg=0;
  for(int k=0;k<3;k++){
    float inv=1.0f/(fabsf(D[k])<1e-8f?1e-8f:D[k]);
    float a=(-b->h[k]-P[k])*inv, e=(b->h[k]-P[k])*inv, f=-1;
    if(a>e){float w=a;a=e;e=w;f=1;}
    if(a>t0){t0=a;ax=k;sg=f;}
    if(e<t1)t1=e;
    if(t0>t1) return 0;
  }
  if(t0<0.01f||t0>tmax) return 0;
  float r=b->rad;
  if(r>0){ /* march the rounded surface inside the slab */
    float th=t0;
    for(int it=0;;it++){
      V h=add(po,mul(dr,th));
      float qx=fabsf(h.x)-b->h[0]+r, qy=fabsf(h.y)-b->h[1]+r, qz=fabsf(h.z)-b->h[2]+r;
      float mx=qx>0?qx:0,my=qy>0?qy:0,mz=qz>0?qz:0;
      float inner=fmaxf(qx,fmaxf(qy,qz)), dist=sqrtf(mx*mx+my*my+mz*mz)+(inner<0?inner:0)-r;
      if(dist<0.002f){
        if(n){V l=v(copysignf(mx,h.x),copysignf(my,h.y),copysignf(mz,h.z));
          if(dot(l,l)<1e-10f){float a[3]={0,0,0};a[ax]=sg;l=v(a[0],a[1],a[2]);}
          *n=norm(toW(b,l));}
        break;
      }
      th+=dist; if(th>t1||th>tmax||it>24) return 0;
    }
    *t=th; return 1;
  }
  *t=t0;
  if(n){float a[3]={0,0,0};a[ax]=sg;*n=toW(b,v(a[0],a[1],a[2]));}
  return 1;
}

typedef struct { int*a; int n,cap; } List;
static void push(List*l,int i){if(l->n==l->cap){l->cap=l->cap?l->cap*2:16;l->a=realloc(l->a,l->cap*sizeof(int));}l->a[l->n++]=i;}

static int W,H;
static V O,F,Rt,U,L,LA,LB,top,low; static float th_,sun,fog,amb,night;
static List *tiles; static List sh[SG*SG], shbig, lamps;
static float sx0,sy0,scell;

static int lit_by_sun(V p){
  int gx=(int)((dot(p,LA)-sx0)/scell), gy=(int)((dot(p,LB)-sy0)/scell); float t;
  if(gx>=0&&gy>=0&&gx<SG&&gy<SG){List*l=&sh[gy*SG+gx];
    for(int k=0;k<l->n;k++) if(hit(l->a[k],p,L,60,&t,0)) return 0;}
  for(int k=0;k<shbig.n;k++) if(hit(shbig.a[k],p,L,60,&t,0)) return 0;
  return 1;
}

static V shade(float fx,float fy){
  float py=(1-2*fy/H)*th_, px=(2*fx/W-1)*th_*W/H;
  V d=norm(add(F,add(mul(Rt,px),mul(U,py))));
  float best=200,t; int id=-1; V n=v(0,1,0),nn;
  List*l=&tiles[((int)fy/TILE)*((W+TILE-1)/TILE)+(int)fx/TILE];
  for(int k=0;k<l->n;k++){int i=l->a[k]; if(hit(i,O,d,best,&t,&nn)){best=t;id=i;n=nn;}}
  float k=d.y>0?sqrtf(d.y):0;
  if(id<0){
    V s=add(mul(low,1-k),mul(top,k));
    if(night>0&&d.y>0.02f){ /* stars */
      float u=atan2f(d.x,-d.z)*90, w=d.y*90, cu=floorf(u), cw=floorf(w);
      float hsh=sinf(cu*127.1f+cw*311.7f)*43758.5f; hsh-=floorf(hsh);
      float du=u-cu-0.5f, dw=w-cw-0.5f;
      if(hsh>0.93f&&du*du+dw*dw<0.05f) s=add(s,v(.8f,.85f,1));
    }
    return s;
  }
  Obj*b=&B[id]; V base=v(b->col[0],b->col[1],b->col[2]), P=add(O,mul(d,best));
  if(b->pat>0){
    if(b->pat<1.5f){ /* bricks */
      float u=fabsf(n.x)>0.5f?P.z:P.x, w=fabsf(n.y)>0.5f?P.z:P.y, row=floorf(w*3.6f);
      if(fmodf(fabsf(u*1.7f+row*0.5f),1.0f)<0.05f||fmodf(fabsf(w*3.6f),1.0f)<0.1f) base=add(mul(base,0.7f),v(.14f,.13f,.12f));
    } else if(b->pat<2.5f){ /* planks */
      if(fmodf(fabsf(P.x*3.2f),1.0f)<0.06f) base=mul(base,0.62f);
    } else { /* cloth grain */
      base=mul(base,0.96f+0.04f*sinf(P.y*90)*sinf(P.x*90+P.z*90));
    }
  }
  V col;
  if(b->glow>0) col=mul(base,b->glow);
  else{
    float diff=dot(n,L); if(diff<0)diff=0;
    V so=add(P,mul(n,0.015f));
    if(diff>0&&sun>0&&!lit_by_sun(so)) diff=0;
    float hemi=amb*(0.78f+0.22f*n.y);
    /* soft contact shade near the ground */
    if(P.y>0.02f&&P.y<0.5f&&n.y<0.5f) hemi*=0.75f+0.5f*P.y;
    V lit=v(hemi+sun*diff,hemi+sun*diff*0.95f,hemi*1.08f+sun*diff*0.86f);
    for(int k2=0;k2<lamps.n;k2++){Obj*q=&B[lamps.a[k2]];
      V to=sub(v(q->c[0],q->c[1],q->c[2]),P); float d2=dot(to,to); if(d2>40) continue;
      float a=dot(n,norm(to)); if(a>0){float s=a*1.5f/(1+d2*0.45f)*(1-d2/40);
        lit.x+=s*q->col[0]; lit.y+=s*q->col[1]; lit.z+=s*q->col[2];}}
    col=v(base.x*lit.x,base.y*lit.y,base.z*lit.z);
    float rim=1+dot(n,d); if(rim<0)rim=0; rim=rim*rim*rim*0.22f;   /* edge light */
    col=add(col,mul(add(mul(low,0.6f),v(.4f,.4f,.4f)),rim));
    float spec=dot(n,norm(sub(L,d))); if(spec>0&&diff>0){spec=powf(spec,40)*0.18f; col=add(col,v(spec,spec,spec));}
  }
  float m=1-expf(-fog*best); return add(mul(col,1-m),mul(low,m));
}

static void put(unsigned char*p,V c){
  float c3[3]={c.x,c.y,c.z}, g=c.x*.3f+c.y*.59f+c.z*.11f;
  for(int j=0;j<3;j++){float x=g+(c3[j]-g)*1.14f; if(x<0)x=0;
    if(x>0.85f) x=0.85f+0.15f*(1-expf(-(x-0.85f)*6)); p[j]=(unsigned char)(x*255+0.5f);}
}

int main(int argc,char**argv){
  W=atoi(argv[1]);H=atoi(argv[2]);
  int TX=(W+TILE-1)/TILE, TY=(H+TILE-1)/TILE;
  tiles=calloc(TX*TY,sizeof(List));
  unsigned char*img=malloc(W*H*3), *img2=malloc(W*H*3);
  float cam[16];
  while(fread(&N,4,1,stdin)==1){
    if(N<0||N>MAXO||fread(cam,4,16,stdin)!=16||fread(B,sizeof(Obj),N,stdin)!=(size_t)N) return 1;
    O=v(cam[0],cam[1],cam[2]); F=norm(sub(v(cam[3],cam[4],cam[5]),O));
    Rt=norm(v(-F.z,0,F.x)); U=cross(Rt,F);
    th_=tanf(cam[6]*0.5f); sun=cam[13]; fog=cam[14]; amb=cam[15];
    top=v(cam[7],cam[8],cam[9]); low=v(cam[10],cam[11],cam[12]);
    night=top.x+top.y+top.z<0.7f;
    L=norm(v(0.45f,0.8f,0.6f)); LA=norm(cross(v(0,1,0),L)); LB=cross(L,LA);
    for(int i=0;i<TX*TY;i++)tiles[i].n=0;
    for(int i=0;i<SG*SG;i++)sh[i].n=0;
    shbig.n=lamps.n=0; sx0=sy0=-24; scell=48.0f/SG;
    for(int i=0;i<N;i++){
      Obj*b=&B[i];
      R[i]=b->rad<0?fmaxf(b->h[0],fmaxf(b->h[1],b->h[2])):sqrtf(b->h[0]*b->h[0]+b->h[1]*b->h[1]+b->h[2]*b->h[2]);
      R[i]+=0.005f;
      V rel=sub(v(b->c[0],b->c[1],b->c[2]),O);
      float z=dot(rel,F), x=dot(rel,Rt), y=dot(rel,U);
      int x0=0,x1=TX-1,y0=0,y1=TY-1;
      if(z<-R[i]) x1=-1;
      else if(z>R[i]*1.5f){
        float zz=z-R[i], s=H/(2*th_), cx=W/2.0f+x/z*s, cy=H/2.0f-y/z*s;
        float pr=R[i]/zz*s*(1+(fabsf(x)+fabsf(y))/z)+2;
        x0=(int)floorf((cx-pr)/TILE); x1=(int)floorf((cx+pr)/TILE); y0=(int)floorf((cy-pr)/TILE); y1=(int)floorf((cy+pr)/TILE);
        if(x0<0)x0=0; if(y0<0)y0=0; if(x1>TX-1)x1=TX-1; if(y1>TY-1)y1=TY-1;
      }
      for(int ty=y0;ty<=y1;ty++) for(int tx=x0;tx<=x1;tx++) push(&tiles[ty*TX+tx],i);
      if(b->glow>1.2f && lamps.n<14) push(&lamps,i);
      if(b->glow<=0){
        float a=dot(v(b->c[0],b->c[1],b->c[2]),LA), c=dot(v(b->c[0],b->c[1],b->c[2]),LB);
        if(R[i]>4) push(&shbig,i);
        else{
          int gx0=(int)floorf((a-R[i]-sx0)/scell),gx1=(int)floorf((a+R[i]-sx0)/scell),gy0=(int)floorf((c-R[i]-sy0)/scell),gy1=(int)floorf((c+R[i]-sy0)/scell);
          if(gx0<0||gy0<0||gx1>=SG||gy1>=SG) push(&shbig,i);
          else for(int gy=gy0;gy<=gy1;gy++) for(int gx=gx0;gx<=gx1;gx++) push(&sh[gy*SG+gx],i);
        }
      }
    }
    #pragma omp parallel for schedule(dynamic,2)
    for(int y=0;y<H;y++) for(int x=0;x<W;x++) put(img+(y*W+x)*3,shade(x+0.5f,y+0.5f));
    memcpy(img2,img,W*H*3);
    /* smooth jagged edges: extra samples only where neighbours differ */
    #pragma omp parallel for schedule(dynamic,2)
    for(int y=1;y<H-1;y++) for(int x=1;x<W-1;x++){
      unsigned char*p=img+(y*W+x)*3; int e=0;
      int nb[4]={-3,3,-3*W,3*W};
      for(int k=0;k<4;k++){unsigned char*q=p+nb[k];
        if(abs(p[0]-q[0])+abs(p[1]-q[1])+abs(p[2]-q[2])>36){e=1;break;}}
      if(!e) continue;
      static const float off[4][2]={{.375f,.125f},{.875f,.375f},{.125f,.625f},{.625f,.875f}};
      int s[3]={0,0,0};
      for(int k=0;k<4;k++){unsigned char c[3];put(c,shade(x+off[k][0],y+off[k][1]));for(int j=0;j<3;j++)s[j]+=c[j];}
      for(int j=0;j<3;j++) img2[(y*W+x)*3+j]=(s[j]+2)/4;
    }
    fwrite(img2,1,W*H*3,stdout); fflush(stdout);
  }
  return 0;
}
