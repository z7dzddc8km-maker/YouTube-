/* Tiny ray tracer for blocky scenes.
   stdin, per frame: int nboxes; float cam[16]; Box[nboxes]. stdout: rgb24. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
typedef struct { float x,y,z; } V;
typedef struct { float cx,cy,cz,hx,hy,hz,yaw,r,g,b,glow,pattern; } Box;
#define MAXB 2000
static Box B[MAXB]; static float S[MAXB],C[MAXB],RAD[MAXB]; static int N;
static V v(float x,float y,float z){V a={x,y,z};return a;}
static V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}
static V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}
static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static V norm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-12f));}
static int hit(int i,V o,V d,float tmax,float*t,V*n){
  Box*b=&B[i]; V p=sub(o,v(b->cx,b->cy,b->cz));
  float tc=-dot(p,d); V q=add(p,mul(d,tc));
  if(dot(q,q)>RAD[i]) return 0;
  float c=C[i],s=S[i];
  float po[3]={c*p.x-s*p.z,p.y,s*p.x+c*p.z}, dr[3]={c*d.x-s*d.z,d.y,s*d.x+c*d.z};
  float h[3]={b->hx,b->hy,b->hz}, t0=-1e30f,t1=1e30f; int ax=0; float sg=0;
  for(int k=0;k<3;k++){
    float inv=1.0f/(fabsf(dr[k])<1e-8f?1e-8f:dr[k]);
    float a=(-h[k]-po[k])*inv, e=(h[k]-po[k])*inv, f=-1;
    if(a>e){float w=a;a=e;e=w;f=1;}
    if(a>t0){t0=a;ax=k;sg=f;}
    if(e<t1)t1=e;
    if(t0>t1) return 0;
  }
  if(t0<0.01f||t0>tmax) return 0;
  *t=t0;
  if(n){float l[3]={0,0,0};l[ax]=sg; *n=v(c*l[0]+s*l[2],l[1],-s*l[0]+c*l[2]);}
  return 1;
}
int main(int argc,char**argv){
  int W=atoi(argv[1]),H=atoi(argv[2]);
  unsigned char*img=malloc(W*H*3);
  float cam[16];
  while(fread(&N,4,1,stdin)==1){
    if(N<0||N>MAXB||fread(cam,4,16,stdin)!=16||fread(B,sizeof(Box),N,stdin)!=(size_t)N) return 1;
    for(int i=0;i<N;i++){S[i]=sinf(B[i].yaw);C[i]=cosf(B[i].yaw);
      RAD[i]=B[i].hx*B[i].hx+B[i].hy*B[i].hy+B[i].hz*B[i].hz+0.001f;}
    /* cam: pos3 target3 fov skytop3 skylow3 sunlight fog ambient */
    V o=v(cam[0],cam[1],cam[2]), f=norm(sub(v(cam[3],cam[4],cam[5]),o));
    V r=norm(v(-f.z,0,f.x)), u=v(r.y*f.z-r.z*f.y,r.z*f.x-r.x*f.z,r.x*f.y-r.y*f.x);
    float th=tanf(cam[6]*0.5f), sun=cam[13], fog=cam[14], amb=cam[15];
    V top=v(cam[7],cam[8],cam[9]), low=v(cam[10],cam[11],cam[12]);
    V L=norm(v(0.45f,0.8f,0.55f));
    #pragma omp parallel for schedule(dynamic,4)
    for(int y=0;y<H;y++) for(int x=0;x<W;x++){
      float py=(1-2*(y+0.5f)/H)*th, px=(2*(x+0.5f)/W-1)*th*W/H;
      V d=norm(add(f,add(mul(r,px),mul(u,py))));
      float best=200,t; int id=-1; V n=v(0,1,0),nn;
      for(int i=0;i<N;i++) if(hit(i,o,d,best,&t,&nn)){best=t;id=i;n=nn;}
      float k=d.y>0?sqrtf(d.y):0;
      V sky=add(mul(low,1-k),mul(top,k)), col=sky;
      if(id>=0){
        Box*b=&B[id]; V base=v(b->r,b->g,b->b), P=add(o,mul(d,best));
        if(b->pattern>0){ /* 1 planks/bricks, 2 knitted stripes */
          if(b->pattern<1.5f){ float row=floorf(P.y*5+P.z*1.6f);
            if(fmodf(fabsf(P.x*2+row*0.5f),1.0f)<0.04f||fmodf(fabsf(P.y*5+P.z*1.6f),1.0f)<0.08f) base=mul(base,0.78f);}
          else base=mul(base,0.9f+0.1f*sinf(P.y*55));
        }
        if(b->glow>0) col=mul(base,b->glow);
        else{
          float diff=dot(n,L); if(diff<0)diff=0;
          V so=add(P,mul(n,0.02f));
          if(diff>0&&sun>0) for(int i=0;i<N;i++) if(B[i].glow<=0&&hit(i,so,L,60,&t,0)){diff=0;break;}
          float hemi=amb*(0.75f+0.25f*n.y);
          V lit=v(hemi+sun*diff,hemi+sun*diff*0.95f,hemi*1.08f+sun*diff*0.85f);
          for(int i=0;i<N;i++) if(B[i].glow>1.2f){ /* lamps cast light */
            V to=sub(v(B[i].cx,B[i].cy,B[i].cz),P); float d2=dot(to,to);
            float a=dot(n,norm(to)); if(a>0){float s=a*2.2f/(1+d2*0.35f);
              lit.x+=s*B[i].r; lit.y+=s*B[i].g; lit.z+=s*B[i].b;}}
          col=v(base.x*lit.x,base.y*lit.y,base.z*lit.z);
        }
        float m=1-expf(-fog*best); col=add(mul(col,1-m),mul(low,m));
      }
      unsigned char*p=img+(y*W+x)*3; float c3[3]={col.x,col.y,col.z};
      for(int j=0;j<3;j++){float c=c3[j]<0?0:c3[j]; c=c>0.8f?0.8f+0.2f*(1-expf(-(c-0.8f)*5)):c; p[j]=(unsigned char)(c*255);}
    }
    fwrite(img,1,W*H*3,stdout); fflush(stdout);
  }
  return 0;
}
