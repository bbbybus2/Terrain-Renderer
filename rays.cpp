#include <cmath>
#include <algorithm>
using namespace std;
extern "C" void lighting(int w,int h,const float *z,float *out){
 // Estimate diffuse skylight and sun visibility from the local horizon.
 const int M=16,N=15;
 int off[M][N];
 float len[M][N];
 for(int j=0;j<M;j++){
  double a=2*M_PI*j/M;
  for(int i=0;i<N;i++){
   float r=2.3*pow(1.48,i);
   int x=round(cos(a)*r),y=round(sin(a)*r);
   off[j][i]=y*w+x;
   len[j][i]=1.f/hypot(x,y);
  }
 }
 #pragma omp parallel for schedule(dynamic,32)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
   int p=y*w+x;
   if(z[p]<0.02) continue;
   float occ=0,shadow=0;
   for(int j=0;j<M;j++){
    float m=0;
    for(int i=0;i<N;i++){
     int k=p+off[j][i];
     if(k>=0 && k<w*h) m=max(m,(z[k]-z[p])*len[j][i]);
    }
    occ+=m*m/(m*m+0.28f);
    if(j>=9 && j<=11)shadow+=clamp((m-.235f)*3.0f,0.f,1.f)*(j==10?0.6f:0.2f);
   }
   out[p]=occ/M;
   out[p+w*h]=shadow;
 }
}
extern "C" void project(int w,int n,int h,const float* z,const unsigned char *mask,float s,float ce,float base,float *row,float *depth){
 #pragma omp parallel for
 for(int x=0;x<w;x++){
  bool last=false;
  float py=0;
  for(int k=0;k<n;k++){
   int j=k*w+x;
   bool inside=mask[j];
   float a=k*s-z[j]*ce;
   if(inside){
    float b=last?py:k*s+base;
    if(a<=b && !last){
     for(int r=max(0,(int)ceil(a));r<min(h,(int)ceil(b));r++){
      row[r*w+x]=k;depth[r*w+x]=k*s-r;
     }
    }else if(a>py && last){
     for(int r=max(0,(int)ceil(py));r<min(h,(int)ceil(a));r++){
      row[r*w+x]=k-1+(r-py)/(a-py);depth[r*w+x]=1e5;
     }
    }
   }else if(last){
    for(int r=max(0,(int)ceil(py));r<min(h,(int)ceil((k-1)*s+base));r++){
     row[r*w+x]=k-1;depth[r*w+x]=(k-1)*s-r;
    }
   }
   last=inside;py=a;
  }
 }
}
