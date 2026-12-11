// Independent coverage verifier. Certifies union(P cubes, N cubes,
// colour orbits of residual) = full Boolean universe. No historical counts,
// no use of extract.cpp/cover.cpp, no contiguous-run optimisation.
// This is an extra coverage check; the logical certificate audits must also pass.
#include <algorithm>
#include <array>
#include <atomic>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <mutex>
#include <thread>
#include <vector>
using namespace std; using U=uint64_t;
constexpr unsigned LOW=23, HIGH=12, WM=(1u<<17)-1, LM=(1u<<23)-1;
constexpr U ALL=(U(1)<<35)-1;
struct Cube {unsigned f,h,word_base,word_free; U bits;};
int main(int argc,char**argv){
 assert(argc==7); unsigned lo=stoul(argv[4]),hi=stoul(argv[5]),workers=stoul(argv[6]);assert(lo<hi&&hi<=4096&&workers>0&&workers<=16);
 auto start=chrono::steady_clock::now();
 array<int,35> pack{};array<bool,35> seen{};ifstream order(argv[2]);assert(order);
 for(int i=0,j;i<35;i++){assert(bool(order>>j)&&j>=0&&j<35&&!seen[j]);seen[j]=true;pack[j]=i<23?22-i:i;}
 // Different low-coordinate order, same prefix coordinates. Independently
 // enumerate the four-multisets and all 24 permutations.
 vector<array<int,4>> ts;for(int a=0;a<4;a++)for(int b=a;b<4;b++)for(int c=b;c<4;c++)for(int d=c;d<4;d++)ts.push_back({a,b,c,d});assert(ts.size()==35);
 using LUT=array<array<U,128>,5>;vector<LUT> lut;array<int,4> p{0,1,2,3};do{LUT l{};for(int block=0;block<5;block++)for(unsigned k=1;k<128;k++){
  int t=7*block+__builtin_ctz(k);auto v=ts[t];for(auto& x:v)x=p[x];sort(v.begin(),v.end());int i=find(ts.begin(),ts.end(),v)-ts.begin();assert(i<35);l[block][k]=l[block][k&(k-1)]|(U(1)<<pack[i]);}lut.push_back(l);
 }while(next_permutation(p.begin(),p.end()));assert(lut.size()==24);
 auto apply=[](U x,const LUT& l){return l[0][x&127]|l[1][(x>>7)&127]|l[2][(x>>14)&127]|l[3][(x>>21)&127]|l[4][x>>28];};
 vector<vector<unsigned>> residues(hi-lo);ifstream pool(argv[3],ios::binary);assert(pool);U m,previous=0,count=0,images=0;
 while(pool.read(reinterpret_cast<char*>(&m),8)){assert(m<=ALL&&(!count||previous<m));previous=m;++count;for(auto&l:lut){U x=apply(m,l);unsigned pref=x>>LOW;if(pref>=lo&&pref<hi){residues[pref-lo].push_back(x&LM);++images;}}}assert(pool.eof()&&!pool.gcount());
 vector<Cube> cubes;ifstream input(argv[1]);assert(input);char kind;U f,h;
 while(input>>kind>>f>>h){assert((kind=='N'||kind=='P')&&!(f&h)&&!((f|h)&~ALL));f=apply(f,lut[0]);h=apply(h,lut[0]);unsigned fl=f&LM,hl=h&LM,free=LM^(fl|hl);U bits=0;unsigned low=free&63;
  for(unsigned s=low;;s=(s-1)&low){bits|=U(1)<<((fl&63)|s);if(!s)break;}
  cubes.push_back({unsigned(f>>LOW),unsigned(h>>LOW),fl>>6,free>>6,bits});
 }assert(input.eof()&&!cubes.empty());
 vector<vector<unsigned>> index(hi-lo);vector<size_t> sizes(hi-lo);auto enumerate=[&](const Cube& c,auto func){unsigned free=4095^(c.f|c.h);for(unsigned s=free;;s=(s-1)&free){unsigned x=c.f|s;if(x>=lo&&x<hi)func(x-lo);if(!s)break;}};
 for(auto& c:cubes)enumerate(c,[&](unsigned i){++sizes[i];});for(unsigned i=0;i<hi-lo;i++)index[i].reserve(sizes[i]);for(unsigned k=0;k<cubes.size();k++)enumerate(cubes[k],[&](unsigned i){index[i].push_back(k);});
 atomic<unsigned> next{lo},done{0};atomic<bool> bad{false};mutex print;
 auto run=[&]{vector<U> bits(1u<<17);for(unsigned i;(i=next.fetch_add(1))<hi;){fill(bits.begin(),bits.end(),0);for(unsigned x:residues[i-lo])bits[x>>6]|=U(1)<<(x&63);size_t pos=0;for(unsigned k:index[i-lo]){while(pos<bits.size()&&bits[pos]==~U(0))++pos;if(pos==bits.size())break;const auto&c=cubes[k];for(unsigned s=c.word_free;;s=(s-1)&c.word_free){bits[c.word_base|s]|=c.bits;if(!s)break;}}
   while(pos<bits.size()&&bits[pos]==~U(0))++pos;if(pos<bits.size()){bad=true;lock_guard<mutex>l(print);cerr<<"UNCOVERED shard="<<i<<" word="<<pos<<"\n";}else ++done;
 }};vector<thread>poolw;for(unsigned i=0;i<workers;i++)poolw.emplace_back(run);for(auto&t:poolw)t.join();
 if(bad||done!=hi-lo)return 1;cout<<"PASS independent universe cover prefixes "<<lo<<":"<<hi<<" cubes "<<cubes.size()<<" canonical input "<<count<<" residual images "<<images<<" sec "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
}
