#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <map>
#include <random>
#include <vector>
using namespace std;
using Mask=__uint128_t;
struct Diagram { int p,r,s, l,h; bool diag; };
struct Model {
 int q,N; int id[5][5][5][5]{}; vector<array<int,4>> types; vector<array<int,3>> triples; vector<Diagram> ds; vector<vector<int>> perms;
 int tri(int a,int b,int c) { array<int,3> t{a,b,c}; sort(t.begin(),t.end()); return find(triples.begin(),triples.end(),t)-triples.begin(); }
 Model(int Q):q(Q) {
 for(int a=0;a<q;a++)for(int b=a;b<q;b++)for(int c=b;c<q;c++) {triples.push_back({a,b,c});for(int d=c;d<q;d++)types.push_back({a,b,c,d});}
 N=types.size();
 for(int a=0;a<q;a++)for(int b=0;b<q;b++)for(int c=0;c<q;c++)for(int d=0;d<q;d++) {array<int,4> t{a,b,c,d};sort(t.begin(),t.end());id[a][b][c][d]=find(types.begin(),types.end(),t)-types.begin();}
 for(int p=0;p<q*q;p++)for(int r=p;r<q*q;r++)for(int s=r;s<q*q;s++) {
  array<int,3> tr{(p%q)*q+p/q,(r%q)*q+r/q,(s%q)*q+s/q};sort(tr.begin(),tr.end()); if(tr<array<int,3>{p,r,s})continue;
  ds.push_back({p,r,s,tri(p/q,r/q,s/q),tri(p%q,r%q,s%q),p/q==p%q&&r/q==r%q&&s/q==s%q});
 }
 vector<int> p(q); for(int i=0;i<q;i++)p[i]=i;do {vector<int> v;for(auto t:types)v.push_back(id[p[t[0]]][p[t[1]]][p[t[2]]][p[t[3]]]);perms.push_back(v);}while(next_permutation(p.begin(),p.end()));
 }
 bool has(Mask m,int i) {return (m>>i)&1;}
 bool canonical(Mask m){for(auto &p:perms){Mask t=0;for(int i=0;i<N;i++)if(has(m,i))t|=Mask(1)<<p[i];if(t<m)return false;}return true;}
 array<bool,7> test(Mask m) {
  bool mono=false, free=false,ap4=true,sap4=true,ap5=true,sap5=true;
  for(int a=0;a<q;a++){mono|=has(m,id[a][a][a][a]);bool f=true;for(int b=0;b<q;b++)for(int c=b;c<q;c++)f&=has(m,id[a][a][b][c]);free|=f;}
  int rows[25][5]{};int tm[35]{};
  for(int p=0;p<q*q;p++){bool nz=false;for(int a=0;a<q;a++)for(int b=0;b<q;b++)if(has(m,id[p/q][p%q][a][b])){rows[p][a]|=1<<b;nz=true;}if(!nz){sap4=false;if(p/q!=p%q)ap4=false;}}
  ap5=ap4;sap5=sap4;
  if(!ap4||free)return {mono,free,ap4,sap4,ap5,sap5,free};
  for(int i=0;i<(int)triples.size();i++){auto t=triples[i];for(int c=0;c<q;c++)if(has(m,id[t[0]][t[1]][t[2]][c]))tm[i]|=1<<c;}
  for(auto d:ds){if(d.diag&&!sap5)continue;if(!(tm[d.l]&tm[d.h]))continue;
    bool ok=false;for(int a=0;a<q&&!ok;a++){int bits=rows[d.p][a];while(bits){int b=__builtin_ctz(bits);bits&=bits-1;if(rows[d.r][a]&rows[d.s][b]){ok=true;break;}}}
    if(!ok){sap5=false;if(!d.diag){ap5=false;break;}}
  }
  return {mono,free,ap4,sap4,ap5,sap5,free};
 }
};
int main(){mt19937_64 rng(20261210);for(int q=2;q<=5;q++){auto t=chrono::steady_clock::now();Model M(q);uint64_t total=0,mono=0,fr=0,ap4=0,sap4=0,ap5=0,sap5=0,nonfree=0,nonfreeap=0, nonfreesap=0, finiteap=0, ap_not_sap=0;int samples=q<=3?(1<<M.N):20000;Mask full=(Mask(1)<<M.N)-1;for(int i=0;i<samples;i++){Mask m=q<=3?Mask(i):((Mask(rng())<<64)|rng())&full;if(q<=3&&!M.canonical(m))continue;auto r=M.test(m);total++;mono+=r[0];fr+=r[1];ap4+=r[2];sap4+=r[3];ap5+=r[4];sap5+=r[5];nonfree+=r[0]&&!r[1];nonfreeap+=r[0]&&!r[1]&&r[4];nonfreesap+=r[0]&&!r[1]&&r[5];finiteap+=!r[0]&&r[4];ap_not_sap+=r[0]&&r[4]&&!r[5];}
 cout<<"q="<<q<<" N="<<M.N<<" diagrams="<<M.ds.size()<<" total="<<total<<" mono="<<mono<<" free="<<fr<<" AP4="<<ap4<<" SAP4="<<sap4<<" AP5="<<ap5<<" SAP5="<<sap5<<" mono_nonfree="<<nonfree<<" mono_nonfree_AP5="<<nonfreeap<<" mono_nonfree_SAP5="<<nonfreesap<<" no_mono_AP5="<<finiteap<<" mono_AP5_not_SAP5="<<ap_not_sap<<" sec="<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<endl;
 } return 0; }
