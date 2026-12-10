// Exact labelled-mask cube coverage in bounded, deterministic shards.
// A cube (F,H) is the interval F subset T subset complement H.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using U=uint64_t;
struct Cube{U f,h,word;uint32_t base,free;};
constexpr int LOW=23,HI=35-LOW,W=LOW-6;
constexpr uint32_t WM=(1u<<W)-1;
constexpr U FULL=(U(1)<<35)-1;
array<int,35> perm;
U pack(U x){U y=0;while(x){int i=__builtin_ctzll(x);x&=x-1;y|=U(1)<<perm[i];}return y;}
U pattern(U f,U h){U w=0;for(U i=0;i<64;i++)if((i&f)==f&&!(i&h))w|=U(1)<<i;return w;}
void mark(vector<U>& b,const Cube& c){
 // Enumerate submasks of unconstrained word coordinates, with contiguous full-word runs.
 if(c.word==~U(0)){
  uint32_t tail=c.free^(c.free+1); // low run of ones plus first zero
  uint32_t lo=tail>>1, hi=c.free^lo;
  for(uint32_t s=hi;;s=(s-1)&hi){uint32_t i=c.base|s;fill_n(b.begin()+i,lo+1,~U(0));if(!s)break;}
 }else{
  for(uint32_t s=c.free;;s=(s-1)&c.free){b[c.base|s]|=c.word;if(!s)break;}
 }
}
U count(const vector<U>& b){U s=0;for(U w:b)s+=__builtin_popcountll(w);return s;}
int main(int argc,char** argv){
 if(argc!=4){cerr<<"usage: cover START COUNT STEP (packed prefix, mod 4096)\n";return 2;}
 unsigned start=stoul(argv[1]),n=stoul(argv[2]),step=stoul(argv[3]);assert(start<(1u<<HI)&&n<=(1u<<HI));
 ifstream ord("coverage/order.txt");for(int i=0,j;i<35;i++){ord>>j;assert(j>=0&&j<35);perm[j]=i;}
 vector<Cube> neg,pos;ifstream in(getenv("CUBE_FILE")?getenv("CUBE_FILE"):"coverage/cubes.tsv");char kind;U f,h;
 while(in>>kind>>f>>h){assert(!(f&h)&&!( (f|h)&~FULL));f=pack(f);h=pack(h);Cube c{f>>LOW,h>>LOW,pattern(f&63,h&63),uint32_t(f>>6)&WM,WM^(uint32_t((f|h)>>6)&WM)};(kind=='N'?neg:pos).push_back(c);}
 assert(!neg.empty()&&!pos.empty());vector<U> bits(U(1)<<W),positive(bits.size());
 cout<<"prefix\tnegative\tpositive\topen\tsec\n";
 for(unsigned k=0;k<n;k++){
  auto t=chrono::steady_clock::now();unsigned pref=(start+k*step)&((1u<<HI)-1);fill(bits.begin(),bits.end(),0);fill(positive.begin(),positive.end(),0);
  for(auto &c:neg)if((pref&c.f)==c.f&&!(pref&c.h))mark(bits,c);
  for(auto &c:pos)if((pref&c.f)==c.f&&!(pref&c.h))mark(positive,c);
  U a=count(bits),b=count(positive);for(size_t i=0;i<bits.size();i++)assert(!(bits[i]&positive[i]));
  U open=(U(1)<<LOW)-a-b;
  cout<<pref<<'\t'<<a<<'\t'<<b<<'\t'<<open<<'\t'<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<endl;
 }
 return 0;
}
