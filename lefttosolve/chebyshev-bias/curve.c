// For about 60 bins per decade print (x, min, max) of (pi(t;q,b)-pi(t;q,a)) log t / sqrt t over the bin. usage: curve N q a b
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
int main(int ac,char**av){uint64_t N=strtoull(av[1],0,10);int q=atoi(av[2]),a=atoi(av[3]),b=atoi(av[4]);
 uint64_t r=(uint64_t)sqrtl((long double)N)+1;char*s=calloc(r+1,1);uint32_t*pr=malloc(4*(r/2+10));int np=0;
 for(uint64_t i=2;i<=r;i++)if(!s[i]){pr[np++]=i;for(uint64_t j=i*i;j<=r;j+=i)s[j]=1;}
 long long d=0;double nx=10,mn=1e9,mx=-1e9;const uint64_t SEG=1<<22;char*g=malloc(SEG);
 for(uint64_t lo=2;lo<=N;lo+=SEG){uint64_t hi=lo+SEG-1;if(hi>N)hi=N;memset(g,0,hi-lo+1);
  for(int k=0;k<np;k++){uint64_t p=pr[k];if(p*p>hi)break;uint64_t st=(lo+p-1)/p*p;if(st<p*p)st=p*p;for(uint64_t j=st;j<=hi;j+=p)g[j-lo]=1;}
  for(uint64_t x=lo;x<=hi;x++){ while(x>=nx){printf("%.0f %.5f %.5f\n",nx,mn,mx);nx*=pow(10,1/60.);mn=1e9;mx=-1e9;}
   if(!g[x-lo]){double v=d*log((double)x)/sqrt((double)x);if(v<mn)mn=v;if(v>mx)mx=v;if((int)(x%q)==b%q)d++;else if((int)(x%q)==a%q)d--;v=d*log((double)x)/sqrt((double)x);if(v<mn)mn=v;if(v>mx)mx=v;}}}}
