/* Brute force: max state complexity of L(A).(L(B) cap L(C)) over all complete 2-state DFAs A,B,C
   on a 2-letter alphabet (start state fixed to 0 by relabelling). Subset construction on
   (i, S subset of Q_B x Q_C), then Moore minimisation of the reachable part. */
#include <stdio.h>
#include <string.h>
#define K 2
typedef struct { int d[2][K]; int F; } D2; /* d[state][letter], F bitmask of final states */
static D2 all[64]; static int nall=0;
int main(void){
  for(int t=0;t<16;t++) for(int F=0;F<4;F++){ D2 x; for(int q=0;q<2;q++)for(int a=0;a<K;a++) x.d[q][a]=(t>>(q*K+a))&1; x.F=F; all[nall++]=x; }
  int best=0; long long cnt=0; int hist[64]={0};
  for(int ia=0;ia<nall;ia++) for(int ib=0;ib<nall;ib++) for(int ic=0;ic<nall;ic++){
    D2 *A=&all[ia],*B=&all[ib],*C=&all[ic];
    /* product pairs index x = j*2+k, 4 pairs; S is a 4-bit mask; state id = i*16+S */
    int x0=0, FBC=0;
    for(int j=0;j<2;j++)for(int k=0;k<2;k++) if(((B->F>>j)&1)&&((C->F>>k)&1)) FBC|=1<<(j*2+k);
    int step[4][K]; for(int j=0;j<2;j++)for(int k=0;k<2;k++)for(int a=0;a<K;a++) step[j*2+k][a]=B->d[j][a]*2+C->d[k][a];
    int s0 = 0*16 + (((A->F>>0)&1)? (1<<x0):0);
    int seen[32]; memset(seen,-1,sizeof seen); int q[32], n=0; seen[s0]=n; q[n++]=s0;
    int tr[32][K];
    for(int h=0;h<n;h++){ int st=q[h], i=st/16, S=st%16;
      for(int a=0;a<K;a++){ int i2=A->d[i][a]; int S2=0; for(int x=0;x<4;x++) if(S>>x&1) S2|=1<<step[x][a];
        if((A->F>>i2)&1) S2|=1<<x0; int s2=i2*16+S2; if(seen[s2]<0){seen[s2]=n;q[n++]=s2;} tr[h][a]=seen[s2]; } }
    /* Moore minimisation */
    int cls[32], nc; for(int h=0;h<n;h++) cls[h]=((q[h]%16)&FBC)?1:0;
    for(;;){ int sig[32][K+1]; int ncls[32]; nc=0; int rep[32][K+1];
      for(int h=0;h<n;h++){ sig[h][0]=cls[h]; for(int a=0;a<K;a++) sig[h][a+1]=cls[tr[h][a]];
        int f=-1; for(int c=0;c<nc;c++){ if(!memcmp(rep[c],sig[h],sizeof(int)*(K+1))){f=c;break;} }
        if(f<0){ memcpy(rep[nc],sig[h],sizeof(int)*(K+1)); f=nc++; } ncls[h]=f; }
      int old=0; for(int h=0;h<n;h++) if(cls[h]>old) old=cls[h];
      int changed=0; for(int h=0;h<n;h++) if(ncls[h]!=cls[h]) changed=1;
      memcpy(cls,ncls,sizeof(int)*n); if(!changed) break; }
    if(nc>best) best=nc; hist[nc]++; cnt++;
  }
  printf("triples=%lld max sc=%d (U(2,2,2)=24)\n",cnt,best);
  for(int i=0;i<64;i++) if(hist[i]) printf("  sc=%d: %d\n",i,hist[i]);
  return 0; }
