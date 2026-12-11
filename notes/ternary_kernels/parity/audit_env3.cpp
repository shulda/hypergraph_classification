// Independent direct audit of palette AP4/AP5 flags and AP6 envelope coverage.
// Does not use any of the census or envelope implementation.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <tuple>
#include <vector>
using namespace std;using U=uint64_t;
U bit[4][4][4][4];vector<array<int,4>> types;vector<array<int,4>> perms;
struct Tri{int a,b,c;array<U,4> req;};vector<Tri> tri;
int E[6][2]={{0,1},{0,2},{0,3},{1,2},{1,3},{2,3}}, B[4][3]={{0,1,3},{0,2,4},{1,2,5},{3,4,5}};
U zp[16]{};U H,mono;
void init(){for(int a=0;a<4;a++)for(int b=a;b<4;b++)for(int c=b;c<4;c++)for(int d=c;d<4;d++)types.push_back({a,b,c,d});for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int d=0;d<4;d++){array<int,4> t{a,b,c,d};sort(t.begin(),t.end());bit[a][b][c][d]=U(1)<<(find(types.begin(),types.end(),t)-types.begin());}
 H=0;mono=0;for(int a=0;a<4;a++)mono|=bit[a][a][a][a];for(int i=0;i<35;i++)if(count_if(types[i].begin(),types[i].end(),[](int c){return c<3;})>=2)H|=U(1)<<i;
 array<int,4> p{0,1,2,3};do{perms.push_back(p);}while(next_permutation(p.begin(),p.end()));
 // Ordered link labels 0..15, permutations of the three base vertices act as S3 on its edges.
 for(int a=0;a<16;a++)for(int b=a;b<16;b++)for(int c=b;c<16;c++){Tri t{a,b,c,{}};for(int d=0;d<4;d++)t.req[d]=bit[a/4][b/4][c/4][d]|bit[a%4][b%4][c%4][d];tri.push_back(t);}assert(tri.size()==816);
 for(int z=0;z<64;z++){int a=z&3,b=z>>2&3,c=z>>4&3;int supp=(1<<a)|(1<<b)|(1<<c);for(int S=1;S<16;S++)if(!(supp&~S))zp[S]|=U(1)<<z;}
}
struct Flags{unsigned a4,b4,a5,b5;};
Flags direct(U t){U r[16][3]{};for(int p=0;p<16;p++)for(int z=0;z<64;z++){int a=z&3,b=z>>2&3,c=z>>4&3;if(t&bit[p/4][p%4][a][b])r[p][0]|=U(1)<<z;if(t&bit[p/4][p%4][a][c])r[p][1]|=U(1)<<z;if(t&bit[p/4][p%4][b][c])r[p][2]|=U(1)<<z;}
 unsigned f=0;for(int S=1;S<16;S++)if(__builtin_popcount(S)==2||__builtin_popcount(S)==3)f|=1<<S;
 for(int p=0;p<16;p++)for(unsigned ss=f;ss;ss&=ss-1){int S=__builtin_ctz(ss);if(!(r[p][0]&zp[S]))f&=~(1<<S);}
 unsigned two=0,three=0;for(int S=1;S<16;S++)if(__builtin_popcount(S)==2)two|=1<<S;else if(__builtin_popcount(S)==3)three|=1<<S;unsigned old=f;
 for(auto &x:tri){if(!f)break;bool legal=false;for(U F:x.req)if(!(F&~t)){legal=true;break;}if(!legal)continue;U u=r[x.a][0]&r[x.b][1]&r[x.c][2];for(unsigned ss=f;ss;ss&=ss-1){int S=__builtin_ctz(ss);if(!(u&zp[S]))f&=~(1<<S);}}
 return {old&two,old&three,f&two,f&three};
}
U image(U t,const array<int,4>&p){U ans=0;for(U b=t;b;b&=b-1){auto x=types[__builtin_ctzll(b)];ans|=bit[p[x[0]]][p[x[1]]][p[x[2]]][p[x[3]]];}return ans;}
pair<U,U> normalize(U t,int S){pair<U,U> ans{~U(0),~U(0)};for(auto p:perms){int k=0;for(int a=0;a<4;a++)if(S>>a&1)k|=1<<p[a];if(k!=7)continue;U v=image(t,p);ans=min(ans,make_pair(v&H,v));}assert(ans.first!=~U(0));return ans;}
U factor(int n,const string&a,const string&b,const string&t){assert(n==3||n==4);U f=0;if(n==3){for(auto x:{a,b})f|=bit[x[0]-'0'][x[1]-'0'][x[2]-'0'][t[0]-'0'];}else{f=bit[t[0]-'0'][t[1]-'0'][t[2]-'0'][t[3]-'0'];for(int k=0;k<4;k++)for(auto x:{a,b})f|=bit[x[B[k][0]]-'0'][x[B[k][1]]-'0'][x[B[k][2]]-'0'][t[k]-'0'];}return f;}
// Check S={0,1}-completability of a literal diagram (independent enumeration).
bool complete(int n,U T,const string&a,const string&b){int nz=1;for(int i=0;i<n;i++)nz*=3;for(int z=0;z<nz;z++){int v[4],w=z;for(int i=0;i<n;i++){v[i]=w%3;w/=3;}bool ok=true;int k=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++,k++)if(!(T&bit[a[k]-'0'][b[k]-'0'][v[i]][v[j]]))ok=false;if(ok)return true;}return false;}
// Independent AP6 on each surviving upper envelope: all 10^6 labelled unordered pair patterns.
// No vertex canonicalization, no factor antichains, no reuse of the search's bad-pattern lists.
bool audit_leaf(U Utop){int pow3[4]={1,3,9,27};auto flags=direct(Utop);assert(flags.b5&(1<<7));vector<array<int,2>> pp;for(int a=0;a<4;a++)for(int b=a;b<4;b++)pp.push_back({a,b});__uint128_t ok[10][6]{};int tm[4][4][4]{};for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int t=0;t<4;t++)if(Utop&bit[a][b][c][t])tm[a][b][c]|=1<<t;
 for(int p=0;p<10;p++)for(int e=0;e<6;e++)for(int z=0;z<81;z++)if(Utop&bit[pp[p][0]][pp[p][1]][(z/pow3[E[e][0]])%3][(z/pow3[E[e][1]])%3])ok[p][e]|=__uint128_t(1)<<z;
 for(int code=0;code<1000000;code++){int d[6],x=code;for(int e=0;e<6;e++){d[e]=x%10;x/=10;}__uint128_t a=ok[d[0]][0],b=ok[d[1]][1],c=ok[d[2]][2],e=ok[d[3]][3],f=ok[d[4]][4],g=ok[d[5]][5];if(a&b&c&e&f&g)continue;if(!(a&b&e)||!(a&c&f)||!(b&c&g)||!(e&f&g))continue;
  // Orient independently, including simultaneous link-swaps (redundant but safe).
  int oo[6],n=0;for(int j=0;j<6;j++)if(pp[d[j]][0]!=pp[d[j]][1])oo[n++]=j;
  for(int z=0;z<(1<<n);z++){int A[6],D[6];for(int j=0;j<6;j++){A[j]=pp[d[j]][0];D[j]=pp[d[j]][1];}for(int j=0;j<n;j++)if(z>>j&1)swap(A[oo[j]],D[oo[j]]);int s[4];bool feasible=true;for(int k=0;k<4;k++){auto b=B[k];s[k]=tm[A[b[0]]][A[b[1]]][A[b[2]]]&tm[D[b[0]]][D[b[1]]][D[b[2]]];if(!s[k]){feasible=false;break;}}if(!feasible)continue;
   // Direct enumerate base colourings by mixed-radix value, not search's tetra support routine.
   for(int t=0;t<256;t++){int v[4];bool legal=true;for(int j=0;j<4;j++){v[j]=t>>(2*j)&3;if(!(s[j]>>v[j]&1)){legal=false;break;}}if(legal&&(Utop&bit[v[0]][v[1]][v[2]][v[3]]))return false;}
  }
 }return true;
}
int main(int argc,char**argv){assert(argc==3);init();string pre=argv[1],l;ifstream in(argv[2]),f6(pre+".flags.tsv"),fs(pre+".fails.tsv"),ls(pre+".leaves.tsv");assert(in&&f6&&fs&&ls);getline(in,l);getline(f6,l);getline(fs,l);getline(ls,l);map<U,vector<U>> bad,good;U K,T,F,count;int n;string a,b,t;int nf=0,ng=0;
while(fs>>K>>T>>F>>n>>a>>b>>t>>count){assert(a.size()==size_t(n*(n-1)/2)&&b.size()==a.size()&&t.size()==size_t(n==3?1:4));assert(K==(T&H)&&!(F&~T));assert(factor(n,a,b,t)==F);assert(!complete(n,K,a,b));bad[K].push_back(F);nf++;}
cout<<"PASS "<<nf<<" negative palette witnesses"<<endl;
while(ls>>K>>T>>count){assert((T&H)==K);assert(audit_leaf(T));good[K].push_back(T);ng++;}
cout<<"PASS "<<ng<<" exhaustive leaves"<<endl;
unsigned f4,f5,f6v,old,proc;U mt;int num=0,pass=0;
while(in>>T>>f4>>f5){assert(f6>>mt>>old>>proc>>f6v&&T==mt&&f5==old&&proc==f5&&!(f6v&~f5));auto v=direct(T);assert(v.b4==f4&&v.b5==f5);for(unsigned p=f5;p;p&=p-1){int S=__builtin_ctz(p);auto [k,u]=normalize(T,S);bool fail=false,ok=false;for(U f:bad[k])if(!(f&~u)){fail=true;break;}for(U g:good[k])if(!(u&~g)){ok=true;break;}assert(fail!=ok);assert(ok==bool(f6v>>S&1));}num++;pass+=f6v!=0;}assert(!(f6>>mt));cout<<"PASS "<<num<<" masks, "<<pass<<" passing palette AP6"<<endl;}
