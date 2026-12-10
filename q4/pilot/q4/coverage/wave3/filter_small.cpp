// Factorized AP4--AP6 filter. Reason ID = 24 * pattern index + colour permutation + 1.
// A positive reason points to an explicit factor requirement (reconstructible)
// and an exhaustive completion antichain, not to an UNSAT solver output.
#include <algorithm>
#include <array>
#include <atomic>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <mutex>
#include <set>
#include <random>
#include <thread>
#include <vector>
using namespace std;using U=uint64_t;
struct Pat{int n;vector<int>d;vector<U> F,M;};
vector<int> bits(U x){vector<int>v;while(x){v.push_back(__builtin_ctzll(x));x&=x-1;}return v;}
vector<array<int,35>> perms(){vector<array<int,4>> T;for(int a=0;a<4;a++)for(int b=a;b<4;b++)for(int c=b;c<4;c++)for(int d=c;d<4;d++)T.push_back({a,b,c,d});vector<array<int,35>>ps;array<int,4>p{0,1,2,3};do{array<int,35>q{};for(int i=0;i<35;i++){auto t=T[i];for(int&x:t)x=p[x];sort(t.begin(),t.end());q[i]=find(T.begin(),T.end(),t)-T.begin();}ps.push_back(q);}while(next_permutation(p.begin(),p.end()));return ps;}
U image(U x,const array<int,35>&p){U y=0;for(;x;x&=x-1)y|=U(1)<<p[__builtin_ctzll(x)];return y;}
template<class T>vector<T>read(const char*path){ifstream f(path,ios::binary|ios::ate);assert(f&&f.tellg()%sizeof(T)==0);vector<T>v(f.tellg()/sizeof(T));f.seekg(0);f.read(reinterpret_cast<char*>(v.data()),sizeof(T)*v.size());assert(f);return v;}
int main(int argc,char**argv){if(argc!=7&&argc!=8){cerr<<"usage: filter_small POOL SMALL_RULES FIRST STOP WORKERS REASONS [PREVIOUS_REASONS]\n";return 2;}auto xs=read<U>(argv[1]);size_t N=xs.size();vector<Pat>ps;ifstream in(argv[2]);int n;while(in>>n){assert(n>=2&&n<=4);Pat p{n,vector<int>(n*(n-1)/2),{}, {}};for(auto&x:p.d)assert(bool(in>>x)&&x>=0&&x<10);size_t f,m;assert(bool(in>>f>>m)&&f&&m);p.F.resize(f);p.M.resize(m);for(auto&x:p.F){unsigned o,t;assert(bool(in>>x>>o>>t));}for(auto&x:p.M)assert(bool(in>>x)&&x);ps.push_back(move(p));}assert(in.eof());unsigned first=stoul(argv[3]),stop=stoul(argv[4]),nw=stoul(argv[5]);assert(first<stop&&stop<=ps.size()&&nw>0);vector<uint32_t>reason(N);if(argc==8){reason=read<uint32_t>(argv[7]);assert(reason.size()==N);for(auto x:reason)assert(x<=24*first);}auto cp=perms();vector<array<int,2>> pairs;int pairid[4][4];for(int a=0;a<4;a++)for(int b=a;b<4;b++){pairid[a][b]=pairid[b][a]=pairs.size();pairs.push_back({a,b});}vector<array<int,4>> cp4;array<int,4> pp{0,1,2,3};do{cp4.push_back(pp);}while(next_permutation(pp.begin(),pp.end()));vector<vector<int>> images(ps.size());for(size_t k=0;k<ps.size();k++){auto&p=ps[k];int e[4][4]{},j=0;for(int a=0;a<p.n;a++)for(int b=a+1;b<p.n;b++)e[a][b]=e[b][a]=j++;vector<vector<int>>vp;vector<int>v(p.n);iota(v.begin(),v.end(),0);do{vector<int>r;for(int a=0;a<p.n;a++)for(int b=a+1;b<p.n;b++)r.push_back(e[v[a]][v[b]]);vp.push_back(r);}while(next_permutation(v.begin(),v.end()));set<vector<int>>seen;for(int q=0;q<24;q++){vector<int>d;for(int i:p.d)d.push_back(pairid[cp4[q][pairs[i][0]]][cp4[q][pairs[i][1]]]);vector<int>key=d;for(auto&r:vp){vector<int>t;for(int i:r)t.push_back(d[i]);key=min(key,t);}if(seen.insert(key).second)images[k].push_back(q);}}atomic<U>total{0},bounded{0};auto start=chrono::steady_clock::now();mutex log;
 auto run=[&](unsigned w){size_t lo=N*w/nw,hi=N*(w+1)/nw,n=hi-lo,W=(n+63)/64;vector<U>alive(W,~U(0));if(n%64)alive.back()=(U(1)<<(n%64))-1;for(size_t i=0;i<n;i++)if(reason[lo+i])alive[i/64]&=~(U(1)<<(i%64));array<vector<U>,35>col;for(auto&c:col)c.resize(W);for(size_t i=0;i<n;i++)for(U x=xs[lo+i];x;x&=x-1)col[__builtin_ctzll(x)][i/64]|=U(1)<<(i%64);
 U removed=0,br=0;U mono=(U(1)<<0)|(U(1)<<20)|(U(1)<<30)|(U(1)<<34);
 for(unsigned k=first;k<stop;k++){auto&p=ps[k];for(int q:images[k]){vector<U>Fs,Ms;vector<vector<int>> mb;for(U f:p.F)Fs.push_back(image(f,cp[q]));for(U m:p.M)Ms.push_back(image(m,cp[q]));
 // Greedy term ordering on a deterministic sample of this chunk. The sample
 // only changes evaluation order; every term is still tested.
 array<U,64>sample{};for(size_t i=0;i<64;i++)sample[i]=xs[lo+(i*2654435761ULL+k*977ULL+q*17ULL)%n];vector<U>cov;for(U t:Ms){U c=0;for(int i=0;i<64;i++)if((sample[i]&t)==t)c|=U(1)<<i;cov.push_back(c);}vector<U>ordered;vector<bool>used(Ms.size());U left=~U(0);for(int step=0;step<24&&left;step++){int best=-1,score=0;for(size_t i=0;i<Ms.size();i++)if(!used[i]){int s=__builtin_popcountll(cov[i]&left);if(s>score){best=i;score=s;}}if(best<0)break;used[best]=true;ordered.push_back(Ms[best]);left&=~cov[best];}for(size_t i=0;i<Ms.size();i++)if(!used[i])ordered.push_back(Ms[i]);Ms=move(ordered);for(U t:Ms)mb.push_back(bits(t));
  for(size_t i=0;i<W;i++){U z=alive[i];if(!z)continue;for(size_t ti=0;ti<mb.size();ti++){if(__builtin_popcountll(z)<=2){U tmp=z;for(;tmp;tmp&=tmp-1){int b=__builtin_ctzll(tmp);U m=xs[lo+64*i+b];for(size_t j=ti;j<Ms.size();j++)if((m&Ms[j])==Ms[j]){z^=U(1)<<b;break;}}break;}auto&t=mb[ti];U a=z;for(int b:t){a&=col[b][i];if(!a)break;}z&=~a;if(!z)break;}
   for(;z;z&=z-1){int b=__builtin_ctzll(z);size_t j=64*i+b;U m=xs[lo+j];if(none_of(Fs.begin(),Fs.end(),[&](U f){return (m&f)==f;}))continue;assert(j<n&&!reason[lo+j]);reason[lo+j]=24*k+q+1;alive[i]^=U(1)<<b;removed++;br+=!(m&mono);}
  }
 }if((k+1-first)%32==0){lock_guard<mutex>l(log);cerr<<"worker "<<w<<" patterns "<<k+1-first<<" removed "<<removed<<" elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<'\n';}}
 total+=removed;bounded+=br;};vector<thread>ts;for(unsigned i=0;i<nw;i++)ts.emplace_back(run,i);for(auto&t:ts)t.join();string tmp=string(argv[6])+".tmp";ofstream out(tmp,ios::binary);assert(out);out.write(reinterpret_cast<const char*>(reason.data()),4*N);out.close();assert(out&&!rename(tmp.c_str(),argv[6]));cout<<"pool "<<N<<" patterns "<<first<<':'<<stop<<" removed "<<total<<" bounded_removed "<<bounded<<" remaining "<<count(reason.begin(),reason.end(),0)<<" elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<'\n';}
