// Exact small-base tests for marked palettes, NOT an AP/SAP decision procedure.
// Input: sorted canonical uint64 masks; bits are allowed lex-sorted tetrahedra.
// Output: per-mask palette flags (bit S at index S), per-kernel counts, summary.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <set>
#include <string>
#include <tuple>
#include <vector>
using namespace std; using U=uint64_t;
U bits[4][4][4][4]; vector<array<int,4>> types; vector<array<int,2>> pairs;
struct Perm{array<int,4> p; U lut[5][128]{}; int pre[16]{}; U img(U t)const {U r=0; for(int j=0;j<5;j++)r|=lut[j][(t>>(7*j))&127];return r;}};
vector<Perm> perms;
struct Pattern{int p,r,s;vector<U> F;}; vector<Pattern> patterns;
void init(){
 for(int a=0;a<4;a++)for(int b=a;b<4;b++){pairs.push_back({a,b});for(int c=b;c<4;c++)for(int d=c;d<4;d++)types.push_back({a,b,c,d});}
 assert(types.size()==35 && pairs.size()==10);
 for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int d=0;d<4;d++){array<int,4> v{a,b,c,d};sort(v.begin(),v.end());bits[a][b][c][d]=U(1)<<(find(types.begin(),types.end(),v)-types.begin());}
 array<int,4> p{0,1,2,3};do{Perm x;x.p=p;for(int s=0;s<16;s++)for(int j=0;j<4;j++)if(s>>p[j]&1)x.pre[s]|=1<<j;
 for(int i=0;i<35;i++){auto t=types[i];U im=bits[p[t[0]]][p[t[1]]][p[t[2]]][p[t[3]]];for(int j=0;j<128;j++)if(j>>(i%7)&1)x.lut[i/7][j]|=im;}
 perms.push_back(x);}while(next_permutation(p.begin(),p.end()));
 for(int p=0;p<10;p++)for(int r=p;r<10;r++)for(int s=r;s<10;s++){
  Pattern x{p,r,s,{}};set<U> f;auto a=pairs[p],b=pairs[r],c=pairs[s];
  for(int z=0;z<8;z++)for(int t=0;t<4;t++)f.insert(bits[a[z&1]][b[(z>>1)&1]][c[(z>>2)&1]][t]|bits[a[1-(z&1)]][b[1-((z>>1)&1)]][c[1-((z>>2)&1)]][t]);
  // Every original F has at most two types; drop redundant supersets of singleton F.
  U sing=0;for(U y:f)if(__builtin_popcountll(y)==1)sing|=y;
  for(U y:f)if(__builtin_popcountll(y)==1||!(sing&y))x.F.push_back(y);
  patterns.push_back(x);
 }
 assert(patterns.size()==220);
}
struct Entry {U K,T;uint32_t i;uint16_t sm;};
struct Result {U unit=0;array<U,35> pair{};bool impossible=false;bool accepts(U O)const{if(impossible||(O&unit))return false;for(U b=O;b;b&=b-1)if(pair[__builtin_ctzll(b)]&O)return false;return true;}};
int main(int argc,char**argv){
 if(argc!=5){cerr<<"usage: palette_kernel_census pool.bin size(2|3) limit(0=all) prefix\n";return 2;}init();int s=stoi(argv[2]),lim=stoi(argv[3]),S0=(1<<s)-1;assert(s==2||s==3);
 ifstream in(argv[1],ios::binary);assert(in);vector<U> all;U t,mono=0;for(int a=0;a<4;a++)mono|=bits[a][a][a][a];while(in.read((char*)&t,8))if(t&mono)all.push_back(t);assert(all.size()==637678);
 vector<U> A;if(lim>0&&lim<(int)all.size()){for(int i=0;i<lim;i++)A.push_back(all[(U(i)*all.size())/lim]);}else A=move(all);
 U H=0;for(int i=0;i<35;i++){int k=0;for(int c:types[i])k+=c<s;if(k>=2)H|=U(1)<<i;}
 array<U,10> support{};for(int p=0;p<10;p++)for(int a=0;a<s;a++)for(int b=0;b<s;b++)support[p]|=bits[pairs[p][0]][pairs[p][1]][a][b];
 vector<Entry> E;E.reserve(A.size()*6);vector<uint16_t> flags4(A.size()),flags5(A.size());U marked0=0,marked4=0;
 for(uint32_t i=0;i<A.size();i++){
  array<U,16> bK,bT;bK.fill(~U(0));bT.fill(~U(0));
  for(auto &p:perms){int k=p.pre[S0];U v=p.img(A[i]),h=v&H;if(make_pair(h,v)<make_pair(bK[k],bT[k])){bK[k]=h;bT[k]=v;}}
  vector<Entry> local;
  for(int k=0;k<16;k++)if(bK[k]!=~U(0)){
   marked0++;bool ok=true;for(U w:support)if(!(w&bK[k])){ok=false;break;}if(!ok)continue;
   marked4++;flags4[i]|=1<<k;
   auto it=find_if(local.begin(),local.end(),[&](Entry &e){return e.K==bK[k]&&e.T==bT[k];});
   if(it==local.end())local.push_back({bK[k],bT[k],i,uint16_t(1<<k)});else it->sm|=1<<k;
  }
  E.insert(E.end(),local.begin(),local.end());
 }
 auto cmp=[](const Entry &a,const Entry &b){return tie(a.K,a.T)<tie(b.K,b.T);};sort(E.begin(),E.end(),cmp);
 string pre=argv[4];ofstream groups(pre+".kernels.tsv");assert(groups);groups<<"K\tmarked_orbits_AP4\tmarked_orbits_AP5\tunion_AP5\tunion_passes_AP5\n";
 U groups4=0,groups5=0,groupsTop=0,inc5=0,marked5=0,killedKernel=0,maxGroup=0,maxGroup5=0,singleGroup5=0;vector<int> counts;
 for(size_t i=0;i<E.size();){size_t j=i+1;while(j<E.size()&&E[j].K==E[i].K)j++;groups4++;maxGroup=max(maxGroup,U(j-i));U K=E[i].K,Utop=0;for(size_t k=i;k<j;k++)Utop|=E[k].T;
  // For fixed K, the S-completability of a link-pair triangle depends only on K.
  array<array<uint32_t,3>,10> allowed{};int nz=s*s*s;
  for(int p=0;p<10;p++)for(int z=0;z<nz;z++){int a=z%s,b=(z/s)%s,c=z/(s*s);auto v=pairs[p];if(K&bits[v[0]][v[1]][a][b])allowed[p][0]|=1U<<z;if(K&bits[v[0]][v[1]][a][c])allowed[p][1]|=1U<<z;if(K&bits[v[0]][v[1]][b][c])allowed[p][2]|=1U<<z;}
  Result test;for(auto &p:patterns){if(allowed[p.p][0]&allowed[p.r][1]&allowed[p.s][2])continue;for(U f:p.F){if(f&~Utop)continue;U O=f&~H;if(!O){test.impossible=true;break;}if(__builtin_popcountll(O)==1)test.unit|=O;else{int a=__builtin_ctzll(O),b=__builtin_ctzll(O&(O-1));test.pair[a]|=U(1)<<b;test.pair[b]|=U(1)<<a;}}if(test.impossible)break;}
  U n=0,V=0;if(!test.impossible){for(size_t k=i;k<j;k++)if(test.accepts(E[k].T&~H)){n++;marked5+=__builtin_popcount(E[k].sm);flags5[E[k].i]|=E[k].sm;V|=E[k].T;}}
  else killedKernel++;
  if(n){groups5++;inc5+=n;maxGroup5=max(maxGroup5,n);singleGroup5+=n==1;groupsTop+=test.accepts(V&~H);}
  groups<<K<<'\t'<<j-i<<'\t'<<n<<'\t'<<V<<'\t'<<(n&&test.accepts(V&~H))<<'\n';
  i=j;
 }
 ofstream out(pre+".flags.tsv");assert(out);out<<"T\tAP4_palette_flags\tAP5_palette_flags\n";U c4=0,c5=0;for(size_t i=0;i<A.size();i++){out<<A[i]<<'\t'<<flags4[i]<<'\t'<<flags5[i]<<'\n';c4+=flags4[i]!=0;c5+=flags5[i]!=0;}
 cout<<"s="<<s<<" masks="<<A.size()<<" hit="<<__builtin_popcountll(H)<<" marked="<<marked0<<" AP4_marked="<<marked4<<" AP4_masks="<<c4<<" AP4_marked_orbits="<<E.size()<<" AP4_kernels="<<groups4<<" AP4_maxgroup="<<maxGroup<<" AP5_kernel_only_fail="<<killedKernel<<" AP5_marked="<<marked5<<" AP5_masks="<<c5<<" AP5_marked_orbits="<<inc5<<" AP5_kernels="<<groups5<<" AP5_maxgroup="<<maxGroup5<<" AP5_singletons="<<singleGroup5<<" AP5_union_pass="<<groupsTop<<endl;
 return 0;
}
