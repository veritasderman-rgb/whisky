// 3D proudění (nestlačitelné, MacCormack, překážky) + vykreslení kouře paprsky
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
typedef float F; typedef unsigned char U;
static int X,Y,Z; static long N; static F dx,ox,oy,oz;
static F *u,*v,*w,*d,*T,*p,*t1,*t2,*u0,*v0,*w0,*b; static U *s;
#define I(i,j,k) ((long)(k)*X*Y+(long)(j)*X+(i))
F* pole(int n){F*a[]={u,v,w,d,T,p};return a[n];} U* pevne(void){return s;}
void zaloz(int x,int y,int z,F h,F a,F b_,F c){X=x;Y=y;Z=z;dx=h;ox=a;oy=b_;oz=c;N=(long)x*y*z;F**P[]={&u,&v,&w,&d,&T,&p,&t1,&t2,&u0,&v0,&w0,&b};for(int i=0;i<12;i++){free(*P[i]);*P[i]=calloc(N,4);}free(s);s=calloc(N,1);}
// vše ve středech buněk (kolokovaná mřížka), tlak s maticí o kroku 1
static inline F vz(const F*q,F x,F y,F z){ if(x<0)x=0;if(y<0)y=0;if(z<0)z=0;if(x>X-1.001f)x=X-1.001f;if(y>Y-1.001f)y=Y-1.001f;if(z>Z-1.001f)z=Z-1.001f;int i=x,j=y,k=z;F a=x-i,b=y-j,c=z-k;const F*r=q+I(i,j,k);long A=X,B=(long)X*Y;
 return ((r[0]*(1-a)+r[1]*a)*(1-b)+(r[A]*(1-a)+r[A+1]*a)*b)*(1-c)+((r[B]*(1-a)+r[B+1]*a)*(1-b)+(r[A+B]*(1-a)+r[A+B+1]*a)*b)*c;}
static void adv(F*q,F dt,int mc){ F g=dt/dx;
#pragma omp parallel for
 for(int k=0;k<Z;k++)for(int j=0;j<Y;j++)for(int i=0;i<X;i++){long n=I(i,j,k);t1[n]=vz(q,i-g*u0[n],j-g*v0[n],k-g*w0[n]);}
 if(!mc){memcpy(q,t1,N*4);return;}
#pragma omp parallel for
 for(int k=0;k<Z;k++)for(int j=0;j<Y;j++)for(int i=0;i<X;i++){long n=I(i,j,k);F x=i-g*u0[n],y=j-g*v0[n],z=k-g*w0[n];F zp=vz(t1,i+g*u0[n],j+g*v0[n],k+g*w0[n]);F r=t1[n]+.5f*(q[n]-zp);
  if(x<0)x=0;if(y<0)y=0;if(z<0)z=0;if(x>X-1.001f)x=X-1.001f;if(y>Y-1.001f)y=Y-1.001f;if(z>Z-1.001f)z=Z-1.001f;const F*c=q+I((int)x,(int)y,(int)z);long A=X,B=(long)X*Y,O[8]={0,1,A,A+1,B,B+1,A+B,A+B+1};F lo=1e9,hi=-1e9;for(int m=0;m<8;m++){F e=c[O[m]];if(e<lo)lo=e;if(e>hi)hi=e;}t2[n]=r<lo?lo:r>hi?hi:r;}
 memcpy(q,t2,N*4);}
static inline F st(const F*q,long n,long m,F zn){return s[m]?-zn*q[n]:q[m];}
void krok(F dt,F vztlak,F ztrata,F vir,int it){
 long A=X,B=(long)X*Y; memcpy(u0,u,N*4);memcpy(v0,v,N*4);memcpy(w0,w,N*4);
 adv(d,dt,1);adv(T,dt,1);adv(u,dt,1);adv(v,dt,1);adv(w,dt,1); F e=exp(-ztrata*dt),eT=exp(-1.1f*dt);
 if(vir>0){ // zachování vírů
#pragma omp parallel for
 for(int k=1;k<Z-1;k++)for(int j=1;j<Y-1;j++)for(int i=1;i<X-1;i++){long n=I(i,j,k);F a=w[n+A]-w[n-A]-v[n+B]+v[n-B],b_=u[n+B]-u[n-B]-w[n+1]+w[n-1],c=v[n+1]-v[n-1]-u[n+A]+u[n-A];u0[n]=a;v0[n]=b_;w0[n]=c;t1[n]=sqrtf(a*a+b_*b_+c*c);}
#pragma omp parallel for
 for(int k=2;k<Z-2;k++)for(int j=2;j<Y-2;j++)for(int i=2;i<X-2;i++){long n=I(i,j,k);if(d[n]<.002f)continue;F a=t1[n+1]-t1[n-1],b_=t1[n+A]-t1[n-A],c=t1[n+B]-t1[n-B],l=1/(sqrtf(a*a+b_*b_+c*c)+1e-5f);a*=l;b_*=l;c*=l;F q=vir*dt/dx*.5f*dx;u[n]+=q*(b_*w0[n]-c*v0[n]);v[n]+=q*(c*u0[n]-a*w0[n]);w[n]+=q*(a*v0[n]-b_*u0[n]);}}
#pragma omp parallel for
 for(long n=0;n<N;n++){d[n]*=e;T[n]*=eT;w[n]+=dt*vztlak*T[n];if(s[n]){u[n]=v[n]=w[n]=0;d[n]=0;T[n]=0;}}
 // divergence a tlak
#pragma omp parallel for
 for(int k=1;k<Z-1;k++)for(int j=1;j<Y-1;j++)for(int i=1;i<X-1;i++){long n=I(i,j,k);b[n]=s[n]?0:-.5f*(st(u,n,n+1,1)-st(u,n,n-1,1)+st(v,n,n+A,1)-st(v,n,n-A,1)+st(w,n,n+B,1)-st(w,n,n-B,1));}
 F om=1.75f;
 for(int q=0;q<it;q++)for(int c=0;c<2;c++){
#pragma omp parallel for
  for(int k=1;k<Z-1;k++)for(int j=1;j<Y-1;j++)for(int i=1+((k+j+c)&1);i<X-1;i+=2){long n=I(i,j,k);if(s[n])continue;F S=0;int m=0;
   if(!s[n+1]){S+=p[n+1];m++;}if(!s[n-1]){S+=p[n-1];m++;}if(!s[n+A]){S+=p[n+A];m++;}if(!s[n-A]){S+=p[n-A];m++;}if(!s[n+B]){S+=p[n+B];m++;}if(!s[n-B]){S+=p[n-B];m++;}
   if(m)p[n]+=om*((S+b[n])/m-p[n]);}}
#pragma omp parallel for
 for(int k=1;k<Z-1;k++)for(int j=1;j<Y-1;j++)for(int i=1;i<X-1;i++){long n=I(i,j,k);if(s[n])continue;
#define P(m) (s[m]?p[n]:p[m])
  u[n]-=.5f*(P(n+1)-P(n-1));v[n]-=.5f*(P(n+A)-P(n-A));w[n]-=.5f*(P(n+B)-P(n-B));}
}
// ---- vykreslení: L = pole světla (RGB), připravuje svetlo()
static F *L=0;
static F zv; 
void svetlo_nuluj(F r,F g,F b_){L=realloc(L,N*12);
#pragma omp parallel for
 for(long n=0;n<N;n++){L[3*n]=r;L[3*n+1]=g;L[3*n+2]=b_;}}
// typ 0: rovnoběžné světlo ze směru (a,b,c), typ 1: bod v (a,b,c); hust = pohlcení
void svetlo(int typ,F a,F b_,F c,F r,F g,F bb,F hust,F pol){
#pragma omp parallel for schedule(dynamic,2)
 for(int k=0;k<Z;k++)for(int j=0;j<Y;j++)for(int i=0;i<X;i++){long n=I(i,j,k);if(d[n]<.0015f)continue;F x=(a-ox)/dx-i,y=(b_-oy)/dx-j,z=(c-oz)/dx-k,l;if(!typ){x=a;y=b_;z=c;}l=sqrtf(x*x+y*y+z*z)+1e-4f;x/=l;y/=l;z/=l;F kr=3,S=0,m=typ&&l<54?l:54;F t=1.5f;for(;t<m;t+=kr){F q=vz(d,i+x*t,j+y*t,k+z*t);S+=q*kr;}
  F e=exp(-S*dx*hust),f=typ?1/(1+(l*dx)*(l*dx)/(pol*pol)):1;f=typ?f*f:1;e=.82f*e+.18f*exp(-S*dx*hust*.25f);L[3*n]+=r*e*f;L[3*n+1]+=g*e*f;L[3*n+2]+=bb*e*f;}}
// kamera (.35,-13,2.35), f=2873; hloubka = obraz vzdálenosti y, za kterou se nekreslí; ym0..ym1 = vrstva v ose y
void kresli(F*out,int W,int H,F x0,F y0,F m,F hust,const F*hl,F ym0,F ym1){
#pragma omp parallel for schedule(dynamic,8)
 for(int r=0;r<H;r++)for(int c=0;c<W;c++){F*o=out+4*(r*W+c);F px=x0+(c+.5f)*m,py=y0+(r+.5f)*m;F ax=(px-1024)/2873,V=-(py-576)/2873;F dy_=.99897f+V*.0453f,az=(V*.99897f-.0453f)/dy_;ax/=dy_;F a=ym0>oy?ym0:oy,e=oy+Y*dx;if(ym1<e)e=ym1;F hh=hl?hl[r*W+c]:1e9;if(hh<e)e=hh;F Tr=1,R=0,G=0,B_=0;F len=sqrtf(1+ax*ax+az*az);unsigned hh_=(r*73856093u)^(c*19349663u);hh_=(hh_^(hh_>>13))*1274126177u;F q0=((hh_^(hh_>>16))&1023)/1024.f;
  for(F y=a+dx*.8f*q0;y<e;y+=dx*.8f){F t=y+13;F x=(.35f+ax*t-ox)/dx,z=(2.35f+az*t-oz)/dx,yy=(y-oy)/dx;if(x<1||z<0||x>X-2||z>Z-2)continue;F D=vz(d,x,yy,z);if(D<.002f)continue;F sg=D*hust*dx*.8f*len,A_=1-exp(-sg);
   int i=x,j=yy,k=z;F fx=x-i,fy=yy-j,fz=z-k;F S[3]={0,0,0},sw=1e-6f;for(int q=0;q<8;q++){long n=I(i+(q&1),j+((q>>1)&1),k+(q>>2));if(d[n]<.0015f)continue;F wg=((q&1)?fx:1-fx)*((q&2)?fy:1-fy)*((q&4)?fz:1-fz);sw+=wg;for(int g=0;g<3;g++)S[g]+=wg*L[3*n+g];}
   R+=Tr*A_*S[0]/sw;G+=Tr*A_*S[1]/sw;B_+=Tr*A_*S[2]/sw;Tr*=1-A_;if(Tr<.004f)break;}
  o[0]=R;o[1]=G;o[2]=B_;o[3]=1-Tr;}}

// přičte vírový prstenec: střed (a,b,c), osa (ax,ay,az), poloměr R, jádro r, cirkulace G; dýmu dá prstenec tloušťky q
void prstenec(F a,F b_,F c,F ax,F ay,F az,F R,F r,F G,F q,F D){
 int M=96; F e1x=-ay,e1y=ax,e1z=0,l=sqrtf(e1x*e1x+e1y*e1y);e1x/=l;e1y/=l;F e2x=ay*e1z-az*e1y,e2y=az*e1x-ax*e1z,e2z=ax*e1y-ay*e1x;F Q[96][6];
 for(int m=0;m<M;m++){F t=2*M_PI*m/M,co=cosf(t),si=sinf(t),R_=R*(1+.015f*cosf(3*t+a)+.01f*sinf(5*t));Q[m][0]=a+R_*(co*e1x+si*e2x);Q[m][1]=b_+R_*(co*e1y+si*e2y);Q[m][2]=c+R_*(co*e1z+si*e2z);F h=R*2*M_PI/M;Q[m][3]=h*(-si*e1x+co*e2x);Q[m][4]=h*(-si*e1y+co*e2y);Q[m][5]=h*(-si*e1z+co*e2z);}
#pragma omp parallel for
 for(int k=0;k<Z;k++)for(int j=0;j<Y;j++)for(int i=0;i<X;i++){long n=I(i,j,k);if(s[n])continue;F x=ox+i*dx,y=oy+j*dx,z=oz+k*dx,A=0,B=0,C=0,mi=1e9;F dd=(x-a)*(x-a)+(y-b_)*(y-b_)+(z-c)*(z-c);if(dd>9*R*R)continue;F ut=1-dd/(9*R*R);
  for(int m=0;m<M;m++){F X_=x-Q[m][0],Y_=y-Q[m][1],Z_=z-Q[m][2],d2=X_*X_+Y_*Y_+Z_*Z_;if(d2<mi)mi=d2;F w3=1/powf(d2+r*r,1.5f);A+=(Q[m][4]*Z_-Q[m][5]*Y_)*w3;B+=(Q[m][5]*X_-Q[m][3]*Z_)*w3;C+=(Q[m][3]*Y_-Q[m][4]*X_)*w3;}
  F g=G/(4*M_PI)*ut;u[n]+=g*A;v[n]+=g*B;w[n]+=g*C;F o=D*expf(-powf(mi/(q*q),1.5f));if(o>d[n])d[n]=o;}
}
