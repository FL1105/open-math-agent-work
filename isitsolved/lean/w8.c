#include <stdio.h>
#include <stdint.h>
int R,N; long long nodes=0; int col[128]; long long lvl[128];
int ok(int m){ for(int d=1;d<=m;d++){ if(2*d<=m && !col[m]&&!col[m-d]&&!col[m-2*d]) return 0;
  if((R-1)*d<=m){int a=1;for(int i=0;i<R;i++) if(!col[m-i*d]){a=0;break;} if(a) return 0;} } return 1;}
int maxd=0;
void dfs(int k){ for(int c=0;c<2;c++){ col[k]=c; if(ok(k)){ nodes++; lvl[k]++; if(k+1>maxd)maxd=k+1; dfs(k+1);} } }
int main(int argc,char**argv){ sscanf(argv[1],"%d",&R); dfs(0); printf("r=%d W=%d nodes=%lld\n",R,maxd+1,nodes); return 0;}
