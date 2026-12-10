// Independent coverage implementation: original lexicographic bits (no packing),
// enumerate free word-index submasks and explicit low-six patterns. Count also bounded ages.
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
#include <chrono>
#include <array>
#include <cstdlib>
using namespace std;
using U=uint64_t;
struct C{U f,h,word;uint32_t base,free;int pos;};
constexpr int LOW=23,W=17;constexpr U ALL=(U(1)<<35)-1;constexpr unsigned LM=(1u<<LOW)-1;
U count(U w){return __builtin_popcountll(w);}
int main(int argc,char** argv){
 if(argc!=4){cerr<<"usage: check_cover START COUNT STEP\n";return 2;}
 unsigned start=stoul(argv[1]),n=stoul(argv[2]),step=stoul(argv[3]);assert(start<4096&&n<=4096);
 ifstream in(getenv("CUBE_FILE")?getenv("CUBE_FILE"):"coverage/cubes_final.tsv");vector<C> cs;char kind;U f,h;
 while(in>>kind>>f>>h){assert((kind=='P'||kind=='N')&&!(f&h)&&!((f|h)&~ALL));unsigned ff=f&LM,hh=h&LM;unsigned free=LM^(ff|hh),a=free&63;U pat=0;
  for(unsigned s=a;;s=(s-1)&a){pat|=U(1)<<((ff&63)|s);if(s==0)break;}
  cs.push_back({f>>LOW,h>>LOW,pat,ff>>6,free>>6,kind=='P'});
 }
 assert(!cs.empty());array<vector<U>,2>B;for(auto& x:B)x.resize(1u<<W);
 // Recompute the four monochromatic coordinates independently from lex multiset order.
 U mono=0;int t=0;for(int a=0;a<4;a++)for(int b=a;b<4;b++)for(int c=b;c<4;c++)for(int d=c;d<4;d++,t++)if(a==d)mono|=U(1)<<t;assert(t==35&&count(mono)==4);
 U monoPat=0;for(unsigned i=0;i<64;i++)if(!(i&(mono&63)))monoPat|=U(1)<<i;
 cout<<"prefix\tnegative\tpositive\topen\tbounded_open\tsec\n";
 for(unsigned k=0;k<n;k++){
  auto st=chrono::steady_clock::now();unsigned pref=(start+k*step)&4095;for(auto& x:B)fill(x.begin(),x.end(),0);
  for(auto& c:cs)if((pref&c.f)==c.f&&!(pref&c.h)){auto& b=B[c.pos];unsigned s=c.free;while(true){b[c.base|s]|=c.word;if(!s)break;s=(s-1)&c.free;}}
  U a=0,b=0,o=0,bo=0;bool boundPref=!(pref&(mono>>LOW));
  for(unsigned i=0;i<(1u<<W);i++){U x=B[0][i],y=B[1][i];assert(!(x&y));a+=count(x);b+=count(y);U z=~(x|y);o+=count(z);if(boundPref&&!(i&((mono&LM)>>6)))bo+=count(z&monoPat);}
  assert(a+b+o==(1u<<LOW));cout<<pref<<'\t'<<a<<'\t'<<b<<'\t'<<o<<'\t'<<bo<<'\t'<<chrono::duration<double>(chrono::steady_clock::now()-st).count()<<endl;
 }
}
