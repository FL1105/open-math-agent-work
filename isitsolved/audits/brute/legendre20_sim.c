/* Independent simulator for artifacts/legendre_20/machine.txt.
   Reads the table (rows "wDs wDs", "---" = undefined), runs from state 0 on a blank tape,
   and at each "test event" (entering state 1 on a 1, not from state 9) measures the block
   length m = run of 1s ending at the head. Prints the tested numbers' range and checks that
   they run through consecutive integers; reports a halt if one happens. Usage: sim FILE STEPS */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int W[64][2],Dd[64][2],S[64][2],def[64][2];
int main(int c,char**v){ FILE*f=fopen(v[1],"r"); char a[16],b[16]; int n=0;
  while(fscanf(f,"%15s %15s",a,b)==2){ char*cs[2]={a,b}; for(int k=0;k<2;k++){ if(!strcmp(cs[k],"---")){def[n][k]=0;continue;}
      def[n][k]=1; W[n][k]=cs[k][0]-'0'; Dd[n][k]=cs[k][1]=='R'?1:-1; S[n][k]=atoi(cs[k]+2);} n++; }
  long long steps=atoll(v[2]); long L=1L<<26; unsigned char*t=calloc(L,1); long h=L/2; int q=0, prev=-1;
  long long ev=0; long lastm=-1, firstm=-1; int nonconsec=0; long seen_max=0;
  for(long long s=0;s<steps;s++){ int x=t[h];
    if(q==1 && x==1 && prev!=9){ long m=0,i=h; while(t[i]==1){m++;i--;}
      if(firstm<0) firstm=m; else if(m!=lastm && m!=lastm+1) nonconsec++; if(m==lastm) printf("repeat %ld\n",m);
      lastm=m; ev++; }
    if(!def[q][x]){ printf("HALT at step %lld in state %d reading %d\n",s,q,x); return 0; }
    t[h]=W[q][x]; h+=Dd[q][x]; prev=q; q=S[q][x]; if(h<1||h>=L-1){printf("tape overflow at step %lld\n",s);return 1;} }
  printf("states=%d steps=%lld no halt; test events=%lld; first m=%ld last m=%ld; non-consecutive jumps=%d\n",n,steps,ev,firstm,lastm,nonconsec);
  return 0; }
