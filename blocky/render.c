#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <pthread.h>
static int W=1080,H=1920,mode=0;
#define S 2
#define RW (W*S)
#define RH (H*S)
#define SM 2560
typedef struct{float x,y,z;}V;
static V sub(V a,V b){return (V){a.x-b.x,a.y-b.y,a.z-b.z};}
static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static V cr(V a,V b){return (V){a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static V nm(V a){float l=sqrtf(dot(a,a))+1e-9f;return (V){a.x/l,a.y/l,a.z/l};}
static float *zb,*sm; static uint8_t *fb,*out;
static V cam,R,U,F,L,LR,LU; static float foc;
typedef struct{float m[12],r,g,b,e,fl;}Box;
static Box *bx; static int nb;
static const int FC[6][4]={{1,3,7,5},{0,4,6,2},{2,6,7,3},{0,1,5,4},{4,5,7,6},{0,2,3,1}};
typedef struct{float x,y,z,u,v;V w;}P;
static V vert(const float*m,int i){float a=(i&1)?.5f:-.5f,b=(i&2)?.5f:-.5f,c=(i&4)?.5f:-.5f;
 return (V){m[0]*a+m[1]*b+m[2]*c+m[3],m[4]*a+m[5]*b+m[6]*c+m[7],m[8]*a+m[9]*b+m[10]*c+m[11]};}
static float shadow(V w){
 float x=(dot(w,LR)/44.f+.5f)*SM, y=(dot(w,LU)/44.f+.5f)*SM, d=dot(w,L);
 int ix=(int)x,iy=(int)y; if(ix<1||iy<1||ix>=SM-2||iy>=SM-2)return 1;
 float s=0; for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++) s+= sm[(iy+j*2>0?iy+j*2:0)*SM+ix+i*2] > d+.09f ?0:1;
 return s/9;}
typedef struct{int y0,y1;}Job;
static void shmap(void){
 for(int i=0;i<SM*SM;i++)sm[i]=-1e9f;
 for(int k=0;k<nb;k++){Box*b=&bx[k]; if(!((int)b->fl&1))continue;
  float px[8],py[8],pz[8]; for(int i=0;i<8;i++){V w=vert(b->m,i);px[i]=(dot(w,LR)/44.f+.5f)*SM;py[i]=(dot(w,LU)/44.f+.5f)*SM;pz[i]=dot(w,L);}
  for(int f=0;f<6;f++)for(int t=0;t<2;t++){int a=FC[f][0],c=FC[f][t+1],d=FC[f][t+2];
   float ar=(px[c]-px[a])*(py[d]-py[a])-(py[c]-py[a])*(px[d]-px[a]); if(fabsf(ar)<1e-6f)continue;
   int x0=(int)fminf(px[a],fminf(px[c],px[d])),x1=(int)fmaxf(px[a],fmaxf(px[c],px[d]))+1;
   int y0=(int)fminf(py[a],fminf(py[c],py[d])),y1=(int)fmaxf(py[a],fmaxf(py[c],py[d]))+1;
   if(x0<0)x0=0;if(y0<0)y0=0;if(x1>SM-1)x1=SM-1;if(y1>SM-1)y1=SM-1;
   for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float X=x+.5f,Y=y+.5f;
    float w1=((X-px[a])*(py[d]-py[a])-(Y-py[a])*(px[d]-px[a]))/ar,w2=((px[c]-px[a])*(Y-py[a])-(py[c]-py[a])*(X-px[a]))/ar;
    if(w1<-1e-4f||w2<-1e-4f||w1+w2>1.0001f)continue;
    float z=pz[a]+w1*(pz[c]-pz[a])+w2*(pz[d]-pz[a]); if(z>sm[y*SM+x])sm[y*SM+x]=z;}}}}
static void tri(P a,P b,P c,const Box*bb,float nl,V n,float su,float sv,int y0b,int y1b){
 float ar=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x); if(fabsf(ar)<1e-6f)return;
 int x0=(int)floorf(fminf(a.x,fminf(b.x,c.x))),x1=(int)ceilf(fmaxf(a.x,fmaxf(b.x,c.x)));
 int y0=(int)floorf(fminf(a.y,fminf(b.y,c.y))),y1=(int)ceilf(fmaxf(a.y,fmaxf(b.y,c.y)));
 if(x0<0)x0=0;if(x1>RW-1)x1=RW-1;if(y0<y0b)y0=y0b;if(y1>y1b-1)y1=y1b-1;
 float ia=1/ar; float amb=.52f+.16f*n.y;
 for(int y=y0;y<=y1;y++){float Y=y+.5f;for(int x=x0;x<=x1;x++){float X=x+.5f;
  float w1=((X-a.x)*(c.y-a.y)-(Y-a.y)*(c.x-a.x))*ia,w2=((b.x-a.x)*(Y-a.y)-(b.y-a.y)*(X-a.x))*ia,w0=1-w1-w2;
  if(w0<-1e-5f||w1<-1e-5f||w2<-1e-5f)continue;
  float iz=w0*a.z+w1*b.z+w2*c.z; int idx=y*RW+x; if(iz<=zb[idx])continue; zb[idx]=iz; float z=1/iz;
  float u=(w0*a.u*a.z+w1*b.u*b.z+w2*c.u*c.z)*z, v=(w0*a.v*a.z+w1*b.v*b.z+w2*c.v*c.z)*z;
  float col[3]={bb->r,bb->g,bb->b};
  if(bb->e<.5f){
   float sh=1; if(nl>0){V wp={(w0*a.w.x*a.z+w1*b.w.x*b.z+w2*c.w.x*c.z)*z,(w0*a.w.y*a.z+w1*b.w.y*b.z+w2*c.w.y*c.z)*z,(w0*a.w.z*a.z+w1*b.w.z*b.z+w2*c.w.z*c.z)*z};
    sh=shadow(wp);}
   float d=nl>0?nl*sh:0;
   float eu=fminf(u,1-u)*su, ev=fminf(v,1-v)*sv, e=fminf(eu,ev);
   float edge= e<.035f ? (((su>.1f)&&(sv>.1f))?.88f:1.f):1.f;
   col[0]*=(amb*.98f+d*.74f)*edge; col[1]*=(amb*.90f+d*.57f)*edge; col[2]*=(amb*.90f+d*.34f)*edge;
  }
  if(mode==1&&bb->e<.5f){col[0]*=.42f;col[1]*=.46f;col[2]*=.78f;}
  float fog=(z-22)/75; if(fog<0)fog=0; if(fog>.62f)fog=.62f; if((int)bb->fl&2)fog=0;
  col[0]+=((mode==1?55:232)-col[0])*fog; col[1]+=((mode==1?44:150)-col[1])*fog; col[2]+=((mode==1?92:108)-col[2])*fog;
  for(int i=0;i<3;i++)fb[idx*3+i]=col[i]>255?255:(uint8_t)col[i];
 }}}
static void *draw(void*arg){Job*j=arg;
 for(int y=j->y0;y<j->y1;y++){float t=(float)y/RH; float k=t/.42f; if(k>1)k=1;
  for(int x=0;x<RW;x++){int i=y*RW+x; zb[i]=0;
   float r=170+(255-170)*k,g=98+(184-98)*k,bl=106+(98-106)*k;
   float dx=(x-RW*.84f)/RW,dy=(y-RH*.075f)/RW; float d=sqrtf(dx*dx+dy*dy);
   float gl=.85f*expf(-d*4.2f); if(d<.085f)gl=1;
   r+=(255-r)*gl; g+=(236-g)*gl; bl+=(110-bl)*gl;
   if(mode==1){float mx=(x-RW*.8f)/RW,my=(y-RH*.09f)/RW; float m=sqrtf(mx*mx+my*my); float mg=.6f*expf(-m*9); if(m<.06f)mg=1;
     r=18+50*k; g=18+38*k; bl=48+60*k; r+=(240-r)*mg; g+=(240-g)*mg; bl+=(255-bl)*mg;
     unsigned s=(unsigned)(x/6)*73856093u^(unsigned)(y/6)*19349663u; if((s%997)==0&&t<.3f){r=g=bl=230;}}
   fb[i*3]=r;fb[i*3+1]=g;fb[i*3+2]=bl;}}
 for(int k=0;k<nb;k++){Box*b=&bx[k]; V w[8]; for(int i=0;i<8;i++)w[i]=vert(b->m,i);
  V cen={b->m[3],b->m[7],b->m[11]};
  float sx=sqrtf(b->m[0]*b->m[0]+b->m[4]*b->m[4]+b->m[8]*b->m[8]);
  float sy=sqrtf(b->m[1]*b->m[1]+b->m[5]*b->m[5]+b->m[9]*b->m[9]);
  float sz=sqrtf(b->m[2]*b->m[2]+b->m[6]*b->m[6]+b->m[10]*b->m[10]);
  for(int f=0;f<6;f++){const int*q=FC[f];
   V fc={(w[q[0]].x+w[q[2]].x)/2,(w[q[0]].y+w[q[2]].y)/2,(w[q[0]].z+w[q[2]].z)/2};
   V n=nm(sub(fc,cen)); if(dot(n,sub(cam,fc))<=0)continue;
   float su=f<2?sy:(f<4?sz:sx), sv=f<2?sz:(f<4?sx:sy);
   P in[4],cl[8]; int nc=0;
   static const float uv[4][2]={{0,0},{1,0},{1,1},{0,1}};
   for(int i=0;i<4;i++){V d=sub(w[q[i]],cam); in[i]=(P){dot(d,R),dot(d,U),dot(d,F),uv[i][0],uv[i][1],w[q[i]]};}
   for(int i=0;i<4;i++){P a=in[i],c=in[(i+1)%4]; int ia=a.z>.2f,ic=c.z>.2f; if(ia)cl[nc++]=a;
    if(ia!=ic){float t=(.2f-a.z)/(c.z-a.z); P p={a.x+(c.x-a.x)*t,a.y+(c.y-a.y)*t,.2f,a.u+(c.u-a.u)*t,a.v+(c.v-a.v)*t,
      {a.w.x+(c.w.x-a.w.x)*t,a.w.y+(c.w.y-a.w.y)*t,a.w.z+(c.w.z-a.w.z)*t}}; cl[nc++]=p;}}
   if(nc<3)continue;
   for(int i=0;i<nc;i++){float iz=1/cl[i].z; cl[i].x=RW*.5f+cl[i].x*foc*iz; cl[i].y=RH*.5f-cl[i].y*foc*iz; cl[i].z=iz;}
   float nl=dot(n,L);
   for(int i=1;i<nc-1;i++)tri(cl[0],cl[i],cl[i+1],b,nl,n,su,sv,j->y0,j->y1);
  }}
 for(int y=j->y0/S;y<j->y1/S;y++)for(int x=0;x<W;x++)for(int c=0;c<3;c++){int s=0;
   for(int a=0;a<S;a++)for(int d=0;d<S;d++)s+=fb[((y*S+a)*RW+x*S+d)*3+c]; out[(y*W+x)*3+c]=(s+S*S/2)/(S*S);}
 return 0;}
int main(int argc,char**argv){
 if(argc>2){W=atoi(argv[1]);H=atoi(argv[2]);}
 zb=malloc(sizeof(float)*RW*RH); fb=malloc((size_t)RW*RH*3); out=malloc(W*H*3); sm=malloc(sizeof(float)*SM*SM); bx=malloc(sizeof(Box)*20000);
 L=nm((V){.45f,.8f,.55f}); LR=nm(cr((V){0,1,0},L)); LU=cr(L,LR);
 float h[9];
 while(fread(h,4,9,stdin)==9){mode=(int)h[7]; nb=(int)h[8]; if(fread(bx,sizeof(Box),nb,stdin)!=(size_t)nb)break;
  cam=(V){h[0],h[1],h[2]}; F=nm(sub((V){h[3],h[4],h[5]},cam)); R=nm(cr(F,(V){0,1,0})); U=cr(R,F);
  foc=RH*.5f/tanf(h[6]*3.14159265f/360);
  shmap(); pthread_t th[8]; Job jb[8];
  /* bands */
  for(int i=0;i<8;i++){jb[i]=(Job){i*RH/8,(i+1)*RH/8};}
  for(int p=0;p<8;p+=2){pthread_create(&th[p],0,draw,&jb[p]);pthread_create(&th[p+1],0,draw,&jb[p+1]);pthread_join(th[p],0);pthread_join(th[p+1],0);}
  fwrite(out,1,W*H*3,stdout); fflush(stdout);}
 return 0;}
