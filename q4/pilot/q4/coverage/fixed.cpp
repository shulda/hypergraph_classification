// Independent straightforward enumeration of projected cube submasks.
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
int main(int argc,char**argv){for(int i=1;i<argc;i++){
 ifstream in(argv[i]);int n,mul;in>>n>>mul;assert(n>=6&&n<=22);unsigned full=(1u<<n)-1;
 vector<uint64_t>b[2];for(auto& x:b)x.resize(1u<<(n-6));char k;unsigned f,h;
 while(in>>k>>f>>h){assert(!(f&h));auto& x=b[k=='P'];unsigned free=full^(f|h);unsigned a=free&63;uint64_t w=0;
  for(unsigned s=a;;s=(s-1)&a){w|=uint64_t(1)<<((f&63)|s);if(!s)break;}
  a=free>>6;for(unsigned s=a;;s=(s-1)&a){x[(f>>6)|s]|=w;if(!s)break;}
 }
 uint64_t N=0,K=0;for(size_t j=0;j<b[0].size();j++){assert(!(b[0][j]&b[1][j]));N+=__builtin_popcountll(b[0][j]);K+=__builtin_popcountll(b[1][j]);}
 cout<<argv[i]<<'\t'<<mul<<'\t'<<N<<'\t'<<K<<'\t'<<((1u<<n)-N-K)<<'\n';
}}
