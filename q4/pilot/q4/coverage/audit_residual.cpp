// Independent per-shard coverage audit: after validating all cubes, require every
// canonical residual mask to occur in the claimed open list. Extra open masks
// are fine (later cubes may have excluded them). No AP searching here.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <unordered_set>
#include <vector>
using namespace std;using U=uint64_t;
int main(int argc,char**argv){
 if(argc!=4){cerr<<"usage: audit_residual CORPUS PREFIX OPEN_LIST\n";return 2;}
 unsigned pref=stoul(argv[2]);assert(pref<4096);constexpr U L=(1u<<23)-1;constexpr int W=17;
 array<int,35> packpos{},unpackpos{};array<bool,35> seen{};ifstream inord("coverage/order.txt");
 for(int i=0,j;i<35;i++){assert(bool(inord>>j)&&j>=0&&j<35&&!seen[j]);seen[j]=true;packpos[j]=i;unpackpos[i]=j;}
 auto pack=[&](U x){U y=0;for(int j=0;j<35;j++)if(x>>j&1)y|=U(1)<<packpos[j];return y;};
 auto unpack=[&](U x){U y=0;for(int j=0;j<35;j++)if(x>>j&1)y|=U(1)<<unpackpos[j];return y;};
 vector<U>B(1u<<W);ifstream in(argv[1]);char k;U f,h;
 while(in>>k>>f>>h){assert((k=='N'||k=='P')&&!(f&h)&&!((f|h)>>35));f=pack(f);h=pack(h);if((pref&(f>>23))!=(f>>23)||(pref&(h>>23)))continue;
  U free=L^((f|h)&L);unsigned low=free&63;U pat=0;for(unsigned s=low;;s=(s-1)&low){pat|=U(1)<<((f&63)|s);if(!s)break;}
  unsigned w=free>>6,base=(f&L)>>6;for(unsigned s=w;;s=(s-1)&w){B[base|s]|=pat;if(!s)break;}
 }
 vector<array<int,4>> types;for(int a=0;a<4;a++)for(int b=a;b<4;b++)for(int c=b;c<4;c++)for(int d=c;d<4;d++)types.push_back({a,b,c,d});assert(types.size()==35);
 array<int,4> p{0,1,2,3};vector<array<int,35>> perms;do{array<int,35>v;for(int j=0;j<35;j++){auto t=types[j];for(auto& x:t)x=p[x];sort(t.begin(),t.end());v[j]=find(types.begin(),types.end(),t)-types.begin();assert(v[j]<35);}perms.push_back(v);}while(next_permutation(p.begin(),p.end()));
 auto canonical=[&](U m){for(auto &p:perms){U s=0;for(U x=m;x;x&=x-1)s|=U(1)<<p[__builtin_ctzll(x)];if(s<m)return false;}return true;};
 unordered_set<U> open;ifstream op(argv[3]);U m;while(op>>m){assert(m<(U(1)<<35)&&pack(m)>>23==pref&&canonical(m));assert(open.insert(m).second);}
 U left=0;for(U i=0;i<B.size();i++)for(U w=~B[i];w;w&=w-1){U m=unpack((U(pref)<<23)|(i<<6)|__builtin_ctzll(w));if(!canonical(m))continue;left++;if(!open.count(m)){cerr<<"UNCOVERED "<<m<<"\n";return 1;}}
 cout<<pref<<"\t"<<left<<"\t"<<open.size()<<"\tPASS\n";
}
