// Burnside fixed-mask cube coverage, with bounded-open count.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;using U=uint64_t;
struct C{char k;U f,h;};
int main(int argc,char**argv){assert(argc==2);vector<C> cs;ifstream in(argv[1]);C c;while(in>>c.k>>c.f>>c.h){assert((c.k=='N'||c.k=='P')&&!(c.f&c.h)&&!((c.f|c.h)>>35));cs.push_back(c);}assert(!cs.empty());
 vector<array<int,4>> T;for(int a=0;a<4;a++)for(int b=a;b<4;b++)for(int d=b;d<4;d++)for(int e=d;e<4;e++)T.push_back({a,b,d,e});assert(T.size()==35);
 cout<<"permutation\tmultiplicity\tdimension\tnegative\tpositive\topen\tbounded_open\n";
 vector<pair<array<int,4>,int>> ps={{{1,0,2,3},6},{{1,0,3,2},3},{{1,2,0,3},8},{{1,2,3,0},6}};
 for(auto [p,mul]:ps){array<int,35> map{},cy{};cy.fill(-1);for(int i=0;i<35;i++){auto t=T[i];for(int& x:t)x=p[x];sort(t.begin(),t.end());map[i]=find(T.begin(),T.end(),t)-T.begin();assert(map[i]<35);}int n=0;for(int i=0;i<35;i++)if(cy[i]<0){for(int j=i;cy[j]<0;j=map[j])cy[j]=n;n++;}assert(n>=6&&n<=22);unsigned full=(1u<<n)-1;
  auto proj=[&](U x){unsigned y=0;while(x){int i=__builtin_ctzll(x);x&=x-1;y|=1u<<cy[i];}return y;};
  unsigned mono=proj((U(1)<<0)|(U(1)<<20)|(U(1)<<30)|(U(1)<<34));
  vector<U> b[2];for(auto& x:b)x.resize(1u<<(n-6));
  for(auto [k,F,H]:cs){unsigned f=proj(F),h=proj(H);if(f&h)continue;unsigned free=full^(f|h);unsigned a=free&63;U w=0;for(unsigned s=a;;s=(s-1)&a){w|=U(1)<<((f&63)|s);if(!s)break;}a=free>>6;auto& v=b[k=='P'];for(unsigned s=a;;s=(s-1)&a){v[(f>>6)|s]|=w;if(!s)break;}}
  U N=0,K=0,bo=0,pat=0;for(unsigned i=0;i<64;i++)if(!(i&(mono&63)))pat|=U(1)<<i;
  for(size_t j=0;j<b[0].size();j++){assert(!(b[0][j]&b[1][j]));N+=__builtin_popcountll(b[0][j]);K+=__builtin_popcountll(b[1][j]);if(!(j&(mono>>6)))bo+=__builtin_popcountll(~(b[0][j]|b[1][j])&pat);}
  for(int x:p)cout<<x;cout<<'\t'<<mul<<'\t'<<n<<'\t'<<N<<'\t'<<K<<'\t'<<((1u<<n)-N-K)<<'\t'<<bo<<endl;
 }
}
