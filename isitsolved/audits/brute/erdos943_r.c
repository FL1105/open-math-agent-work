/* r(n) = #{(a,b): a+b=n, a and b powerful in the Formal Conjectures sense (0 and 1 included)}.
   Prints the record values of r(n) for n <= N. Usage: r943 N */
#include <stdio.h>
#include <stdlib.h>
int main(int c,char**v){ long N=atol(v[1]); char*pw=calloc(N+1,1); pw[0]=1;
  /* powerful numbers = a^2 b^3 */
  for(long a=1;a*a<=N;a++) for(long b=1;a*a*b*b*b<=N;b++) pw[a*a*b*b*b]=1;
  long *P=malloc(sizeof(long)*(N+1)); long k=0; for(long i=0;i<=N;i++) if(pw[i]) P[k++]=i;
  int *r=calloc(N+1,sizeof(int));
  for(long i=0;i<k;i++) for(long j=0;j<k && P[i]+P[j]<=N;j++) r[P[i]+P[j]]++;
  int best=-1; for(long n=1;n<=N;n++) if(r[n]>best){best=r[n]; printf("n=%ld r=%d\n",n,r[n]);}
  printf("powerful numbers <= N: %ld\n",k); return 0; }
