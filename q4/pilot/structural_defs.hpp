#define main previous_main
#include "pilot.cpp"
#undef main
// For each monochromatic base t, maximal link palettes S with all t+SSS allowed.
// AP obstruction if S x U has an off-diagonal pair but no common loop.
bool ramsey(Model& M, Mask m, bool strong) {
 int q=M.q, full=(1<<q)-1, loops[5][5]{};
 for(int a=0;a<q;a++)for(int b=0;b<q;b++)for(int c=0;c<q;c++)if(M.has(m,M.id[a][b][c][c]))loops[a][b]|=1<<c;
 for(int t=0;t<q;t++)if(M.has(m,M.id[t][t][t][t])){
  vector<int> ps;
  for(int s=1;s<=full;s++){bool ok=true;for(int a=0;a<q&&ok;a++)if(s>>a&1)for(int b=a;b<q&&ok;b++)if(s>>b&1)for(int c=b;c<q;c++)if((s>>c&1)&&!M.has(m,M.id[t][a][b][c])){ok=false;break;}if(ok)ps.push_back(s);}
  vector<int> maxs;for(int s:ps){bool maximal=true;for(int r:ps)if(s!=r&&(s&r)==s){maximal=false;break;}if(maximal)maxs.push_back(s);}
  for(int s:maxs)for(int r:maxs){if(!strong&&s==r&&__builtin_popcount(s)==1)continue;int v=full;for(int a=0;a<q;a++)if(s>>a&1)for(int b=0;b<q;b++)if(r>>b&1)v&=loops[a][b];if(!v)return false;}
 }
 return true;
}
struct Anchor {
 int q,n,full; int adj[25][25][5]{}, unary[25][5]{}; int nodes=0; bool timeout=false;
 Anchor(Model& M,Mask m):q(M.q),n(q*q),full((1<<q)-1){
  int rows[25][5]{}, tm[5][5][5]{};
  for(int p=0;p<n;p++)for(int a=0;a<q;a++)for(int b=0;b<q;b++)if(M.has(m,M.id[p/q][p%q][a][b]))rows[p][a]|=1<<b;
  for(int a=0;a<q;a++)for(int b=0;b<q;b++)for(int c=0;c<q;c++)for(int t=0;t<q;t++)if(M.has(m,M.id[a][b][c][t]))tm[a][b][c]|=1<<t;
  for(int p=0;p<n;p++)for(int r=p;r<n;r++){
   int z[5];for(int a=0;a<q;a++)z[a]=full;
   for(int s=0;s<n;s++)if(tm[p/q][r/q][s/q]&tm[p%q][r%q][s%q])for(int a=0;a<q;a++)z[a]&=rows[s][a];
   for(int a=0;a<q;a++)adj[p][r][a]=adj[r][p][a]=z[a];
  }
  for(int c=0;c<q;c++)for(int p=0;p<n;p++){unary[p][c]=rows[p][c];for(int a=0;a<q;a++)if(!(adj[p][p][a]>>a&1))unary[p][c]&=~(1<<a);}
 }
 bool solve(array<int,25> d){
  if(++nodes>1000){timeout=true;return false;}
  bool changed=true;while(changed){changed=false;for(int p=0;p<n;p++){if(!d[p])return false;for(int r=0;r<n;r++)if(p!=r){int bits=d[p],newd=0;while(bits){int a=__builtin_ctz(bits);bits&=bits-1;if(adj[p][r][a]&d[r])newd|=1<<a;}if(!newd)return false;if(newd!=d[p]){d[p]=newd;changed=true;}}}}
  int p=-1, k=100;for(int i=0;i<n;i++){int a=__builtin_popcount(d[i]);if(a>1&&a<k){k=a;p=i;}}
  if(p<0)return true;int bits=d[p];while(bits){int a=__builtin_ctz(bits);bits&=bits-1;auto e=d;e[p]=1<<a;if(solve(e))return true;if(timeout)return false;}return false;
 }
 int test(){for(int c=0;c<q;c++){array<int,25>d{};for(int p=0;p<n;p++)d[p]=unary[p][c];if(solve(d))return 1;if(timeout)return -1;}return 0;}
};
