/* Brute force: largest minimal DFA of (L(A) cap L(B)) . L(C) over all complete DFAs with
   m, n, p states on a K-letter alphabet (start states fixed to 0 by relabelling).
   Subset construction on (a, b, S subset of Q_C); Moore minimisation of the reachable part.
   Usage: ./bf m n p K */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { int d[8][4]; int F; } D;
static int M,N,P,K;
static D *gen(int q,int *cnt){ long tot=1; for(int i=0;i<q*K;i++) tot*=q; int nf=1<<q; D *v=malloc(sizeof(D)*tot*nf); int c=0;
  for(long t=0;t<tot;t++) for(int F=0;F<nf;F++){ long x=t; D e; for(int s=0;s<q;s++)for(int a=0;a<K;a++){ e.d[s][a]=x%q; x/=q; } e.F=F; v[c++]=e; }
  *cnt=c; return v; }
#define MAXS 4096
static int tr[MAXS][4], cls[MAXS], ncl[MAXS], idx[1<<16];
int main(int c,char**v){ M=atoi(v[1]);N=atoi(v[2]);P=atoi(v[3]);K=atoi(v[4]);
  int na,nb,nc; D*As=gen(M,&na),*Bs=gen(N,&nb),*Cs=gen(P,&nc);
  int U=(M*N-1)*(1<<P)+(1<<(P-1)); int best=0; long hit=0, total=0; int hist[MAXS]={0};
  for(int ia=0;ia<na;ia++)for(int ib=0;ib<nb;ib++)for(int ic=0;ic<nc;ic++){ D*A=&As[ia],*B=&Bs[ib],*C=&Cs[ic];
    /* state code = (a*N+b)<<P | S */
    memset(idx,-1,sizeof(int)*(M*N<<P)); int q[MAXS], n=0;
    int acc0=((A->F>>0)&1)&&((B->F>>0)&1); int s0=(0<<P)|(acc0?1:0); idx[s0]=n; q[n++]=s0;
    for(int h=0;h<n;h++){ int st=q[h], ab=st>>P, S=st&((1<<P)-1), a=ab/N, b=ab%N;
      for(int l=0;l<K;l++){ int a2=A->d[a][l], b2=B->d[b][l], S2=0; for(int x=0;x<P;x++) if(S>>x&1) S2|=1<<C->d[x][l];
        if(((A->F>>a2)&1)&&((B->F>>b2)&1)) S2|=1; int s2=((a2*N+b2)<<P)|S2; if(idx[s2]<0){idx[s2]=n;q[n++]=s2;} tr[h][l]=idx[s2]; } }
    for(int h=0;h<n;h++) cls[h]=((q[h]&((1<<P)-1))&C->F)?1:0;
    int nclass;
    for(;;){ /* refine by (cls, cls of successors) using a hash map via sorting keys */
      static long key[MAXS]; static int ord[MAXS];
      for(int h=0;h<n;h++){ long k=cls[h]; for(int l=0;l<K;l++) k=k*MAXS+cls[tr[h][l]]; key[h]=k; ord[h]=h; }
      /* simple O(n^2)-free: sort indices by key */
      for(int i=1;i<n;i++){ int t=ord[i]; int j=i-1; while(j>=0&&key[ord[j]]>key[t]){ord[j+1]=ord[j];j--;} ord[j+1]=t; }
      nclass=0; for(int i=0;i<n;i++){ if(i>0&&key[ord[i]]!=key[ord[i-1]]) nclass++; ncl[ord[i]]=nclass; } nclass++;
      int changed=0; int oldn=0; for(int h=0;h<n;h++) if(cls[h]+1>oldn) oldn=cls[h]+1;
      if(nclass!=oldn) changed=1;
      memcpy(cls,ncl,sizeof(int)*n); if(!changed) break; }
    if(nclass>best) best=nclass; if(nclass>=U) hit++; total++; }
  printf("(m,n,p)=(%d,%d,%d) K=%d triples=%ld max sc=%d U=%d triples reaching U=%ld\n",M,N,P,K,total,best,U,hit);
  return 0; }
