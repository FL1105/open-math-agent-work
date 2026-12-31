// Segmented sieve to N; for each residue class mod q count primes, and accumulate log-measure
// of {x : pi(x;q,b) > pi(x;q,a)} for listed pairs. usage: race N q a1 b1 [a2 b2 ...]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
int main(int ac,char**av){ uint64_t N=strtoull(av[1],0,10); int q=atoi(av[2]); int np=(ac-3)/2; int A[64],B[64];
 for(int i=0;i<np;i++){A[i]=atoi(av[3+2*i]);B[i]=atoi(av[4+2*i]);}
 uint64_t r=(uint64_t)sqrtl((long double)N)+1; char*s=calloc(r+1,1); uint32_t*pr=malloc(sizeof(uint32_t)*(r/2+10)); int npr=0;
 for(uint64_t i=2;i<=r;i++) if(!s[i]){pr[npr++]=i; for(uint64_t j=i*i;j<=r;j+=i)s[j]=1;}
 long long cnt[4096]={0}; double meas[64]={0},tot=0; double lastx=1; long long ties[64]={0};
 // checkpoints at powers of 10
 const uint64_t SEG=1<<22; char*seg=malloc(SEG); uint64_t next=100;
 for(uint64_t lo=2;lo<=N;lo+=SEG){ uint64_t hi=lo+SEG-1; if(hi>N)hi=N; memset(seg,0,hi-lo+1);
  for(int k=0;k<npr;k++){uint64_t p=pr[k]; if(p*p>hi)break; uint64_t st=(lo+p-1)/p*p; if(st<p*p)st=p*p; for(uint64_t j=st;j<=hi;j+=p)seg[j-lo]=1;}
  for(uint64_t x=lo;x<=hi;x++){ if(seg[x-lo]) continue;
    // interval [lastx, x) has the counts before including prime x
    double w=log((double)x)-log(lastx);
    while(next<=x && next<=N){ double w2=log((double)next)-log(lastx); for(int i=0;i<np;i++) if(cnt[B[i]%q]>cnt[A[i]%q]) meas[i]+=w2; lastx=next; w=log((double)x)-log(lastx);
       printf("%llu",(unsigned long long)next); for(int i=0;i<np;i++)printf(" %.6f",meas[i]/log((double)next)); printf("\n"); fflush(stdout); next*=10; }
    for(int i=0;i<np;i++){ if(cnt[B[i]%q]>cnt[A[i]%q]) meas[i]+=w; }
    lastx=x; cnt[x%q]++; }
 }
 // final checkpoint at N itself (the loop above only reports at primes past a checkpoint)
 if(next<=N){ double w2=log((double)N)-log(lastx); for(int i=0;i<np;i++) if(cnt[B[i]%q]>cnt[A[i]%q]) meas[i]+=w2;
   printf("%llu",(unsigned long long)N); for(int i=0;i<np;i++)printf(" %.6f",meas[i]/log((double)N)); printf("\n"); }
 return 0;}
