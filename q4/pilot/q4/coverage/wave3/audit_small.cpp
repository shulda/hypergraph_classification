// Independent audit of every factorized small AP rule, including completeness of
// the F and M families. Uses literal triple tables and tetrahedron enumeration.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <numeric>
#include <set>
#include <unordered_set>
#include <vector>
using namespace std;using U=uint64_t;
struct FR{U f;unsigned orientation,base;};
struct Pat{int n;vector<int>d;vector<FR>F;vector<U>M;};
struct Tables{vector<array<int,4>>T;vector<array<int,2>>P;int ix[4][4][4][4]{},pi[4][4]{};vector<array<int,4>> colour;vector<array<int,35>> bitperm;Tables(){for(int a=0;a<4;a++)for(int b=a;b<4;b++){pi[a][b]=pi[b][a]=P.size();P.push_back({a,b});for(int c=b;c<4;c++)for(int d=c;d<4;d++)T.push_back({a,b,c,d});}for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int d=0;d<4;d++){array<int,4>t{a,b,c,d};sort(t.begin(),t.end());ix[a][b][c][d]=find(T.begin(),T.end(),t)-T.begin();}array<int,4>p{0,1,2,3};do{colour.push_back(p);array<int,35>q{};for(int i=0;i<35;i++){auto[a,b,c,d]=T[i];q[i]=ix[p[a]][p[b]][p[c]][p[d]];}bitperm.push_back(q);}while(next_permutation(p.begin(),p.end()));}U bit(int a,int b,int c,int d){return U(1)<<ix[a][b][c][d];}};
vector<Pat>read_rules(const char*path){ifstream in(path);assert(in);vector<Pat>v;int n;while(in>>n){assert(n>=2&&n<=4);Pat p{n,vector<int>(n*(n-1)/2),{}, {}};for(auto&x:p.d)assert(bool(in>>x)&&x>=0&&x<10);size_t f,m;assert(bool(in>>f>>m)&&f&&m);p.F.resize(f);p.M.resize(m);for(auto&x:p.F)assert(bool(in>>x.f>>x.orientation>>x.base)&&!(x.f>>35));for(auto&x:p.M)assert(bool(in>>x)&&x&&!(x>>35));v.push_back(move(p));}assert(in.eof());return v;}
// Check the compiled antichains against direct enumeration. A candidate F that
// contains an M may be discarded, since every mask containing it can complete.
void audit(Tables&tt,const Pat&p){int n=p.n,ne=p.d.size();vector<array<int,2>>E;vector<array<int,3>>B;int eid[4][4]{};for(int a=0;a<n;a++)for(int b=a+1;b<n;b++){eid[a][b]=eid[b][a]=E.size();E.push_back({a,b});for(int c=b+1;c<n;c++)B.push_back({a,b,c});}assert(int(E.size())==ne);vector<int>a(ne),b(ne),t(B.size());vector<int>off;for(int i=0;i<ne;i++){a[i]=tt.P[p.d[i]][0];b[i]=tt.P[p.d[i]][1];if(a[i]!=b[i])off.push_back(i);}assert(!off.empty());
 auto requirements=[&](unsigned o,unsigned v){int x[5][5][5]{},y[5][5][5]{};assert(o<(1u<<(off.size()-1))&&v<(1u<<(2*B.size())));vector<int>A=a,C=b;for(size_t i=1;i<off.size();i++)if(o>>(i-1)&1)swap(A[off[i]],C[off[i]]);assert(A!=C);for(size_t i=0;i<B.size();i++){auto[u,w,z]=B[i];x[u][w][z]=y[u][w][z]=(v>>(2*i))&3;}for(int i=0;i<ne;i++){auto[u,w]=E[i];x[u][w][n]=A[i];y[u][w][n]=C[i];}U f=0;for(int i=0;i<=n;i++)for(int j=i+1;j<=n;j++)for(int k=j+1;k<=n;k++)for(int l=k+1;l<=n;l++){f|=tt.bit(x[i][j][k],x[i][j][l],x[i][k][l],x[j][k][l]);f|=tt.bit(y[i][j][k],y[i][j][l],y[i][k][l],y[j][k][l]);}return f;};
 // Enumerate assignments in recursive lex order, rather than compiler's radix order.
 unordered_set<U>actualM;vector<int>z(n);function<void(int)>rec=[&](int i){if(i<n){for(int c=0;c<4;c++){z[i]=c;rec(i+1);}return;}U m=0;for(int j=0;j<ne;j++){auto[u,v]=E[j];m|=tt.bit(a[j],b[j],z[u],z[v]);}actualM.insert(m);};rec(0);unordered_set<U>M(p.M.begin(),p.M.end());assert(M.size()==p.M.size());for(U m:M)assert(actualM.count(m));for(U m:actualM){bool good=false;for(U s:M)if((s&m)==s){good=true;break;}assert(good);}
 unordered_set<U>F;for(auto&r:p.F){assert(requirements(r.orientation,r.base)==r.f);assert(F.insert(r.f).second);for(U m:M)assert((m&r.f)!=m);}unordered_set<U>covered=F;covered.insert(M.begin(),M.end());unordered_set<U>tested;
 for(unsigned o=0;o<(1u<<(off.size()-1));o++)for(unsigned v=0;v<(1u<<(2*B.size()));v++){U f=requirements(o,v);if(!tested.insert(f).second)continue;bool good=covered.count(f);if(!good){for(U s=f;;s=(s-1)&f){if(covered.count(s)){good=true;break;}if(!s)break;}}assert(good);}
 // Distinct representative check in a different order: apply vertex action then colour action.
 vector<int>v(n);iota(v.begin(),v.end(),0);do{for(auto cp:tt.colour){vector<int>d;for(auto [i,j]:E){auto[a,b]=tt.P[p.d[eid[v[i]][v[j]]]];d.push_back(tt.pi[cp[a]][cp[b]]);}assert(!(d<p.d));}}while(next_permutation(v.begin(),v.end()));
}
int main(int argc,char**argv){assert(argc==4);auto ps=read_rules(argv[1]);unsigned lo=stoul(argv[2]),hi=stoul(argv[3]);assert(lo<hi&&hi<=ps.size());Tables tt;set<pair<int,vector<int>>>keys;array<int,5>count{};for(auto&p:ps){assert(keys.emplace(p.n,p.d).second);count[p.n]++;}assert(count[2]==1&&count[3]==17&&count[4]==2108);auto start=chrono::steady_clock::now();for(unsigned i=lo;i<hi;i++)audit(tt,ps[i]);cout<<"PASS patterns "<<lo<<' '<<hi<<" F/M witness legality and exhaustiveness, canonical representatives; sec "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<'\n';return 0;}
