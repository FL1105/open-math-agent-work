// Z_m-starters: vertices Z_m x {0,1} + inf, m=(n-1)/2 odd. One copy of F whose m translates partition E(K_n).
#include <bits/stdc++.h>
using namespace std; int m,n; vector<int> cyc; mt19937 R(1); long long nodes,lim;
vector<int> L; vector<char> used,D; // D: diff classes
int cls(int a,int b){ if(a>b)swap(a,b); if(b==2*m) return 3*m+a/m; int i=a/m,j=b/m,x=a%m,y=b%m;
 if(i==j){int d=(x-y+m)%m; d=min(d,m-d); return i*m+d;} return 2*m+(y-x+m)%m;}
bool rec(int c,int p,int st){ // place position p of cycle c; st=start index
 if(c==(int)cyc.size())return true; if(++nodes>lim)return false;
 vector<int> o; for(int v=0;v<n;v++) if(!used[v])o.push_back(v);
 if(c==0&&p==0) o={2*m}; // inf in first cycle of the order
 else shuffle(o.begin(),o.end(),R);
 for(int v:o){ int k=-1,k2=-1; if(p){k=cls(L.back(),v); if(D[k])continue; D[k]=1;}
  if(p==cyc[c]-1){k2=cls(v,L[st]); if(D[k2]){D[k]=0;continue;} D[k2]=1;}
  used[v]=1;L.push_back(v);
  bool r= p==cyc[c]-1? rec(c+1,0,L.size()):rec(c,p+1,st);
  if(r)return true; L.pop_back();used[v]=0; if(k>=0)D[k]=0; if(k2>=0)D[k2]=0; if(nodes>lim)return false;}
 return false;}
bool check(){ set<pair<int,int>> S; for(int t=0;t<m;t++){int s=0;for(int c:cyc){for(int i=0;i<c;i++){int a=L[s+i],b=L[s+(i+1)%c];
 auto f=[&](int v){return v==2*m?v:(v/m)*m+(v%m+t)%m;};a=f(a);b=f(b);if(a>b)swap(a,b);if(!S.insert({a,b}).second)return false;}s+=c;}}
 return (int)S.size()==n*(n-1)/2;}
// usage: starter <seconds> <cycle lengths...>   prints one JSON line
int main(int ac,char**av){ double T=atof(av[1]); vector<int> p; for(int i=2;i<ac;i++)p.push_back(atoi(av[i]));
 sort(p.begin(),p.end()); n=accumulate(p.begin(),p.end(),0); m=(n-1)/2;
 if(n%4!=3){puts("need n = 3 mod 4");return 1;}
 bool f=false,exh=false; auto t0=clock(); vector<int> ds(p); ds.erase(unique(ds.begin(),ds.end()),ds.end());
 size_t it=0; vector<char> dead(ds.size(),0); // dead[i]: exhausted with infinity in a cycle of length ds[i]
 while(!f && (clock()-t0)/(double)CLOCKS_PER_SEC<T){ int i=it++%ds.size(); if(dead[i])continue;
  vector<int> r(p); r.erase(find(r.begin(),r.end(),ds[i])); reverse(r.begin(),r.end()); r.insert(r.begin(),ds[i]); cyc=r;
  L.clear();used.assign(n,0);D.assign(3*m+2,0);nodes=0;lim=20000LL<<min<size_t>(it/ds.size(),14); f=rec(0,0,0);
  if(!f&&nodes<=lim){dead[i]=1; if(all_of(dead.begin(),dead.end(),[](char c){return c;})){exh=true;break;}}}
 if(f&&!check()){puts("BUG");return 2;}
 auto pr=[](const vector<int>&v){string s="[";for(size_t i=0;i<v.size();i++)s+=(i?",":"")+to_string(v[i]);return s+"]";};
 printf("{\"n\":%d,\"type\":%s,\"status\":\"%s\",\"cycles\":%s,\"base\":%s}\n",n,pr(p).c_str(),f?"found":exh?"none":"timeout",f?pr(cyc).c_str():"[]",f?pr(L).c_str():"[]");}
