// Factorized universal finite AP rules, base sizes 2..4, modulo S_n x S_4.
// A pattern d of unordered link pair labels is a potential AP obstruction iff
// some F (legal factor requirement) is contained in T and no completion M is.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <vector>
using namespace std;using U=uint64_t;using D=array<int,6>;
struct FRec{U f;unsigned orientation,base;};
bool order(U a,U b){int x=__builtin_popcountll(a),y=__builtin_popcountll(b);return x!=y?x<y:a<b;}
vector<U> minimal(vector<U> a){sort(a.begin(),a.end(),order);a.erase(unique(a.begin(),a.end()),a.end());vector<U> out;for(U f:a)if(none_of(out.begin(),out.end(),[&](U x){return (x&f)==x;}))out.push_back(f);return out;}
int main(int argc,char**argv){assert(argc==3);int limit=stoi(argv[2]);ofstream out(argv[1]);assert(out);auto start=chrono::steady_clock::now();vector<array<int,4>> T;int id[4][4][4][4];for(int a=0;a<4;a++)for(int b=a;b<4;b++)for(int c=b;c<4;c++)for(int d=c;d<4;d++)T.push_back({a,b,c,d});for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int d=0;d<4;d++){array<int,4> v{a,b,c,d};sort(v.begin(),v.end());id[a][b][c][d]=find(T.begin(),T.end(),v)-T.begin();}auto bit=[&](int a,int b,int c,int d){return U(1)<<id[a][b][c][d];};
 vector<array<int,2>> pairs;int pairid[4][4];for(int a=0;a<4;a++)for(int b=a;b<4;b++){pairid[a][b]=pairid[b][a]=pairs.size();pairs.push_back({a,b});}vector<array<int,10>> cps;array<int,4> cp{0,1,2,3};do{array<int,10> p{};for(int i=0;i<10;i++)p[i]=pairid[cp[pairs[i][0]]][cp[pairs[i][1]]];cps.push_back(p);}while(next_permutation(cp.begin(),cp.end()));
 unsigned total=0,nontrivial=0;for(int n=2;n<=4;n++){int ne=0,nt=0,E[4][4]{};vector<array<int,3>>tr;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)E[i][j]=E[j][i]=ne++;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)for(int k=j+1;k<n;k++){tr.push_back({E[i][j],E[i][k],E[j][k]});nt++;}vector<D> vps;vector<int> vp(n);for(int i=0;i<n;i++)vp[i]=i;do{D p{};int k=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)p[k++]=E[vp[i]][vp[j]];vps.push_back(p);}while(next_permutation(vp.begin(),vp.end()));
  unsigned N=1;for(int i=0;i<ne;i++)N*=10;unsigned orbit=0,active=0,maxF=0,maxM=0;U numF=0,numM=0;for(unsigned r=0;r<N;r++){D d{};unsigned x=r;bool off=false;for(int i=ne-1;i>=0;i--){d[i]=x%10;x/=10;off|=pairs[d[i]][0]!=pairs[d[i]][1];}if(!off)continue;
   // First quotient by vertex permutations, then by the simultaneous colour action.
   bool ok=true;for(auto p:vps){for(int i=0;i<ne;i++){if(d[p[i]]<d[i]){ok=false;break;}if(d[p[i]]>d[i])break;}if(!ok)break;}if(!ok)continue;
   for(auto p:cps){for(auto v:vps){for(int i=0;i<ne;i++){if(p[d[v[i]]]<d[i]){ok=false;break;}if(p[d[v[i]]]>d[i])break;}if(!ok)break;}if(!ok)break;}if(!ok)continue;
   orbit++;total++;
   vector<U> Ms;for(unsigned z=0;z<(1u<<(2*n));z++){U m=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){auto[a,b]=pairs[d[E[i][j]]];m|=bit(a,b,(z>>(2*i))&3,(z>>(2*j))&3);}Ms.push_back(m);}Ms=minimal(move(Ms));
   int a0[6]{},b0[6]{},offs[6]{},k=0;for(int i=0;i<ne;i++){a0[i]=pairs[d[i]][0];b0[i]=pairs[d[i]][1];if(a0[i]!=b0[i])offs[k++]=i;}assert(k>0);vector<FRec> candidates;
   for(unsigned o=0;o<(1u<<(k-1));o++){int a[6],b[6];copy(a0,a0+6,a);copy(b0,b0+6,b);for(int j=1;j<k;j++)if(o>>(j-1)&1)swap(a[offs[j]],b[offs[j]]);U costs[4][4]{};for(int i=0;i<nt;i++){auto[x,y,z]=tr[i];for(int c=0;c<4;c++)costs[i][c]=bit(c,a[x],a[y],a[z])|bit(c,b[x],b[y],b[z]);}
    for(unsigned t=0;t<(1u<<(2*nt));t++){U f=0;for(int i=0;i<nt;i++)f|=costs[i][(t>>(2*i))&3];if(n==4)f|=bit(t&3,(t>>2)&3,(t>>4)&3,(t>>6)&3);candidates.push_back({f,o,t});}
   }
   sort(candidates.begin(),candidates.end(),[](auto a,auto b){return a.f!=b.f?order(a.f,b.f):a.orientation!=b.orientation?a.orientation<b.orientation:a.base<b.base;});vector<FRec> Fs;for(auto rec:candidates){U f=rec.f;if(!Fs.empty()&&Fs.back().f==f)continue;if(any_of(Fs.begin(),Fs.end(),[&](auto x){return (f&x.f)==x.f;}))continue;if(any_of(Ms.begin(),Ms.end(),[&](U x){return (x&f)==x;}))continue;Fs.push_back(rec);}
   if(!Fs.empty()){active++;nontrivial++;numF+=Fs.size();numM+=Ms.size();maxF=max(maxF,unsigned(Fs.size()));maxM=max(maxM,unsigned(Ms.size()));out<<n;for(int i=0;i<ne;i++)out<<' '<<d[i];out<<' '<<Fs.size()<<' '<<Ms.size();for(auto f:Fs)out<<' '<<f.f<<' '<<f.orientation<<' '<<f.base;for(U m:Ms)out<<' '<<m;out<<'\n';}
   if(limit&&total>=unsigned(limit)){out.flush();cerr<<"CAP patterns "<<total<<" active "<<nontrivial<<" current n "<<n<<" current F "<<numF<<" M "<<numM<<" maxF "<<maxF<<" maxM "<<maxM<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<'\n';return 0;}
  }cerr<<"n "<<n<<" patterns "<<orbit<<" active "<<active<<" F "<<numF<<" M "<<numM<<" maxF "<<maxF<<" maxM "<<maxM<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<'\n';
 }out.flush();assert(out);cerr<<"COMPLETE patterns "<<total<<" active "<<nontrivial<<'\n';
}
