// Exact-rule filter over canonical residual masks. The rule ID, not a guessed
// hitting set, certifies each removal. Chunks have disjoint masks.
#include <algorithm>
#include <atomic>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <mutex>
#include <numeric>
#include <thread>
#include <vector>
using namespace std;using U=uint64_t;
struct Rule{U f;vector<U> terms; vector<int> fb; vector<vector<int>> tb;};
vector<int> bits(U x){vector<int> v;while(x){v.push_back(__builtin_ctzll(x));x&=x-1;}return v;}
int main(int argc,char**argv){if(argc!=7&&argc!=8){cerr<<"usage: filter_rules POOL RULES FIRST_RULE STOP_RULE WORKERS REASONS [PREVIOUS_REASONS]\n";return 2;}unsigned first=stoul(argv[3]),stop=stoul(argv[4]),nw=stoul(argv[5]);assert(nw>0&&nw<=32&&first<stop);
 ifstream in(argv[1],ios::binary|ios::ate);assert(in&&in.tellg()%8==0);size_t N=in.tellg()/8;in.seekg(0);vector<U> pool(N);in.read(reinterpret_cast<char*>(pool.data()),8*N);assert(in);assert(is_sorted(pool.begin(),pool.end())&&adjacent_find(pool.begin(),pool.end())==pool.end());
 vector<Rule> rs;ifstream rr(argv[2]);unsigned src,p,k;U F;while(rr>>src>>p>>F>>k){assert(p<24&&!(F>>35)&&k);Rule r{F,vector<U>(k),bits(F),{}};for(U& t:r.terms){assert(bool(rr>>t)&&t&&!(t&F)&&!(t>>35));r.tb.push_back(bits(t));}rs.push_back(move(r));}assert(stop<=rs.size());
 vector<uint32_t> reason(N);if(argc==8){ifstream prev(argv[7],ios::binary|ios::ate);assert(prev&&prev.tellg()==streamoff(4*N));prev.seekg(0);prev.read(reinterpret_cast<char*>(reason.data()),4*N);assert(prev);for(auto x:reason)assert(x<=first);}mutex log;auto start=chrono::steady_clock::now();atomic<U> total{0},bounded{0};
 auto worker=[&](unsigned w){size_t lo=N*w/nw,hi=N*(w+1)/nw,n=hi-lo,W=(n+63)/64;vector<U> alive(W,~U(0));if(n%64)alive.back()=(U(1)<<(n%64))-1;for(size_t i=0;i<n;i++)if(reason[lo+i])alive[i/64]&=~(U(1)<<(i%64));
 array<vector<U>,35> col;for(auto&c:col)c.resize(W);for(size_t i=0;i<n;i++)for(U x=pool[lo+i];x;x&=x-1)col[__builtin_ctzll(x)][i/64]|=U(1)<<(i%64);
 array<U,35> freq{};for(int b=0;b<35;b++)for(U x:col[b])freq[b]+=__builtin_popcountll(x);
 vector<U> supporting(W);U oldF=~U(0),removed=0,br=0;U mono=(U(1)<<0)|(U(1)<<20)|(U(1)<<30)|(U(1)<<34);
 for(unsigned j=first;j<stop;j++){auto&r=rs[j];if(r.f!=oldF){auto fb=r.fb;sort(fb.begin(),fb.end(),[&](int a,int b){return freq[a]<freq[b];});for(size_t i=0;i<W;i++){U z=alive[i];for(int b:fb){z&=col[b][i];if(!z)break;}supporting[i]=z;}oldF=r.f;}
  // Same F group: remove already classified bits from the saved support. Exact
  // term test intersects the columns of a term with the current bad candidates.
  for(size_t i=0;i<W;i++){U z=supporting[i]&alive[i];if(!z)continue;
   // For small support, scalar masks are faster than many bitset column probes.
   if(__builtin_popcountll(z)<=2){U a=z;while(a){int b=__builtin_ctzll(a);U m=pool[lo+64*i+b];for(U t:r.terms)if((m&t)==t){z^=U(1)<<b;break;}a&=a-1;}}
   else for(auto& t:r.tb){U v=z;for(int b:t){v&=col[b][i];if(!v)break;}z&=~v;if(!z)break;}
   if(!z)continue;alive[i]^=z;for(U x=z;x;x&=x-1){size_t a=64*i+__builtin_ctzll(x);assert(a<n&&!reason[lo+a]);reason[lo+a]=j+1;removed++;br+=!(pool[lo+a]&mono);}
  }
  if((j+1-first)%2048==0){lock_guard<mutex>l(log);cerr<<"worker "<<w<<" rules "<<j+1-first<<" removed "<<removed<<" elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<'\n';}
 }
 total+=removed;bounded+=br;lock_guard<mutex>l(log);cerr<<"worker "<<w<<" DONE removed "<<removed<<" bounded "<<br<<'\n';};
 vector<thread> ts;for(unsigned i=0;i<nw;i++)ts.emplace_back(worker,i);for(auto&t:ts)t.join();string tmp=string(argv[6])+".tmp";ofstream out(tmp,ios::binary);assert(out);out.write(reinterpret_cast<const char*>(reason.data()),4*N);out.close();assert(out);assert(!rename(tmp.c_str(),argv[6]));cout<<"pool "<<N<<" rules "<<stop-first<<" removed "<<total<<" bounded_removed "<<bounded<<" remaining "<<count(reason.begin(),reason.end(),0)<<" elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<'\n';
}
