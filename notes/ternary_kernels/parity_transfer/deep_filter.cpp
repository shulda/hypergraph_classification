#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;using U=uint64_t;
int ids[4][4][4][4];vector<array<int,4>> types,perms;
U bit(int a,int b,int c,int d){return U(1)<<ids[a][b][c][d];}
struct Dia{int n;U m;vector<int>a,b,t;};
U factors(const Dia &d){int n=d.n,E[12][12],B[12][12][12],ne=0,nt=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)E[i][j]=ne++;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)for(int k=j+1;k<n;k++)B[i][j][k]=nt++;U f=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)for(int k=j+1;k<n;k++){int t=d.t[B[i][j][k]],x=E[i][j],y=E[i][k],z=E[j][k];f|=bit(t,d.a[x],d.a[y],d.a[z])|bit(t,d.b[x],d.b[y],d.b[z]);for(int l=k+1;l<n;l++)f|=bit(t,d.t[B[i][j][l]],d.t[B[i][k][l]],d.t[B[j][k][l]]);}return f;}
struct CSP{int n;int R[12][12][4];uint64_t nodes=0;
 CSP(const Dia& d,U m):n(d.n){int k=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){int a=d.a[k],b=d.b[k++];for(int c=0;c<4;c++){int row=0;for(int e=0;e<4;e++)if(m&bit(a,b,c,e))row|=1<<e;R[i][j][c]=R[j][i][c]=row;}}}
 bool dfs(array<int,12> D,int left){nodes++;if(!left)return true;int i=-1,cnt=5;for(int j=0;j<n;j++)if(left>>j&1){int k=__builtin_popcount(D[j]);if(!k)return false;if(k<cnt){i=j;cnt=k;}}left^=1<<i;for(int b=D[i];b;b&=b-1){int c=__builtin_ctz(b);auto dd=D;bool good=true;for(int j=0;j<n;j++)if(left>>j&1){dd[j]&=R[i][j][c];if(!dd[j]){good=false;break;}}if(good&&dfs(dd,left))return true;}return false;}
 bool sat(){array<int,12>D;D.fill(15);return dfs(D,(1<<n)-1);}};
int main(int argc,char**argv){assert(argc==4);for(int a=0;a<4;a++)for(int b=a;b<4;b++)for(int c=b;c<4;c++)for(int d=c;d<4;d++)types.push_back({a,b,c,d});for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int d=0;d<4;d++){array<int,4> v{a,b,c,d};sort(v.begin(),v.end());ids[a][b][c][d]=find(types.begin(),types.end(),v)-types.begin();}array<int,4> p{0,1,2,3};do{perms.push_back(p);}while(next_permutation(p.begin(),p.end()));
 ifstream in(argv[1],ios::binary|ios::ate);assert(in&&in.tellg()%8==0);size_t N=in.tellg()/8;in.seekg(0);vector<U>P(N);in.read(reinterpret_cast<char*>(P.data()),8*N);assert(in);vector<uint32_t> reason(N);ifstream s(argv[2]);int id,n;U m;int count=0;uint64_t tests=0,nodes=0,removed=0;ofstream out(argv[3]);assert(out);
 while(s>>id>>m>>n){assert(id==count++&&n>=2&&n<=12);Dia d{n,m,vector<int>(n*(n-1)/2),vector<int>(n*(n-1)/2),vector<int>(n*(n-1)*(n-2)/6)};for(auto*v:{&d.a,&d.b,&d.t})for(auto& x:*v)assert(bool(s>>x)&&x>=0&&x<4);assert(d.a!=d.b);assert((factors(d)&m)==factors(d));assert(!CSP(d,m).sat());uint64_t before=removed;for(int pi=0;pi<24;pi++){Dia e=d;for(auto*v:{&e.a,&e.b,&e.t})for(int&x:*v)x=perms[pi][x];U F=factors(e);for(size_t k=0;k<N;k++)if(!reason[k]&&(P[k]&F)==F){CSP c(e,P[k]);tests++;bool ok=c.sat();nodes+=c.nodes;if(!ok){reason[k]=1+24*id+pi;removed++;out<<P[k]<<'\t'<<id<<'\t'<<pi<<'\n';}}}out.flush();cerr<<"source "<<id<<" n "<<n<<" removed "<<removed-before<<" total tests "<<tests<<" nodes "<<nodes<<'\n';}
 cout<<"sources "<<count<<" tests "<<tests<<" nodes "<<nodes<<" removed "<<removed<<'\n';}
