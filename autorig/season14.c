#include <math.h>
#include <stdint.h>
void draw(unsigned char *dst,unsigned char *tex,float *v,float *uv,int *tr,int N,float opacity,int size,int H,int add,int pma,float R,float G,float B){float tint[]={R,G,B};
for(int i=0;i<N;i+=3){
 int a=tr[i]*2,b=tr[i+1]*2,c=tr[i+2]*2;
 float x=v[a],y=v[a+1],u=v[b]-x,w=v[b+1]-y,r=v[c]-x,s=v[c+1]-y,d=u*s-w*r;
 if(fabs(d)<.001)continue;
 for(int j=fmax(0,floor(y+fmin(0,fmin(w,s))));j<fmin(770,ceil(y+fmax(0,fmax(w,s))));j++)
 for(int k=fmax(0,floor(x+fmin(0,fmin(u,r))));k<fmin(896,ceil(x+fmax(0,fmax(u,r))));k++){
 float h=((k+.5-x)*s-(j+.5-y)*r)/d,t=((j+.5-y)*u-(k+.5-x)*w)/d,g=1-h-t;
 // Half-open shared edges prevent double blending.
 if(h<0||t<0||g<0)continue;
 if((h==0 && a>c)||(t==0 && b>a)||(g==0 && c>b))continue;
 float X=(uv[a]*g+uv[b]*h+uv[c]*t)*size-.5f,Y=(uv[a+1]*g+uv[b+1]*h+uv[c+1]*t)*H-.5f;
 if(X<0||X>=(size-1)||Y<0||Y>=(H-1))continue;
 int ix=(int)X,iy=(int)Y;
 float fx=X-ix,fy=Y-iy;
 unsigned char *q=dst+3*(j*896+k),*p=tex+4*(iy*size+ix);
 float alpha=0,col[3]={0};
 for(int jj=0;jj<2;jj++)for(int ii=0;ii<2;ii++){
 unsigned char *src=p+4*(jj*size+ii);
 float z=(ii?fx:1-fx)*(jj?fy:1-fy)*opacity;
 alpha+=z*src[3]/255.f;if(!pma)z*=src[3]/255.f;
 for(int l=0;l<3;l++)col[l]+=z*src[l];
 }
 for(int l=0;l<3;l++)q[l]=fmin(255,q[l]*(1-(add?0:alpha))+tint[l]*col[l]+.5f);
 }
}}
