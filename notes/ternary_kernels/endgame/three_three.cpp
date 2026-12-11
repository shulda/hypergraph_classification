#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <vector>
using namespace std;using U=uint64_t;
U F[4][16][16][16],mono;int id[4][4][4][4];int R[16][16];bool ok[16][16][16];
using A=array<int,6>; // l0,l1,l2,c01,c02,c12
int get(A x,int i,int j){if(i>j)swap(i,j);return x[i==j?i:i+j+2];}
int get2(int x,int i,int j){return (x>>(4*(i==j?2*i:1)))&15;}
U bit(int a,int b,int c,int d){return U(1)<<id[a][b][c][d];}
int main(int argc,char**argv){assert(argc==5);int cap=stoi(argv[3]);double limit=stod(argv[4]);vector<array<int,4>> T;for(int a=0;a<4;a++)for(int b=a;b<4;b++)for(int c=b;c<4;c++)for(int d=c;d<4;d++)T.push_back({a,b,c,d});for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int d=0;d<4;d++){array<int,4> v{a,b,c,d};sort(v.begin(),v.end());id[a][b][c][d]=find(T.begin(),T.end(),v)-T.begin();}
for(int t=0;t<4;t++){mono|=bit(t,t,t,t);for(int A=1;A<16;A++)for(int B=1;B<16;B++)for(int C=1;C<16;C++){U f=0;for(int a=0;a<4;a++)if(A>>a&1)for(int b=0;b<4;b++)if(B>>b&1)for(int c=0;c<4;c++)if(C>>c&1)f|=bit(t,a,b,c);F[t][A][B][C]=f;}}
ifstream in(argv[1],ios::binary);assert(in);vector<U>pool;U m;while(in.read((char*)&m,8))if(m&mono)pool.push_back(m);mt19937 rng(20261211);if(cap>0)shuffle(pool.begin(),pool.end(),rng);ofstream out(argv[2]);assert(out);auto start=chrono::steady_clock::now();size_t done=0,removed=0,nt=0,np=0,maxv=0;for(U m:pool){if(cap&&done>=size_t(cap))break;if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>limit)break;done++;int RR[4][4]{};for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int d=0;d<4;d++)if(m&bit(a,b,c,d))RR[a][b]|=1<<(4*c+d);for(int A=1;A<16;A++)for(int B=1;B<16;B++){int r=65535;for(int a=0;a<4;a++)if(A>>a&1)for(int b=0;b<4;b++)if(B>>b&1)r&=RR[a][b];R[A][B]=r;}
bool found=false;for(int t=0;t<4&&!found;t++)if(m&bit(t,t,t,t)){for(int a=1;a<16;a++)for(int b=1;b<16;b++)for(int c=1;c<16;c++)ok[a][b][c]=!(F[t][a][b][c]&~m);
 vector<int> L[16][16];for(int a=1;a<16;a++)for(int b=1;b<16;b++)for(int c=1;c<16;c++){if(!(ok[c][c][c]&&ok[c][a][a]&&ok[c][b][b]))continue;bool maximal=true;for(int i=1;i<16;i*=2)if(!(c&i)&&ok[c|i][c|i][c|i]&&ok[c|i][a][a]&&ok[c|i][b][b]){maximal=false;break;}if(maximal)L[a][b].push_back(c);}
 vector<A> v;for(int a=1;a<16;a++)for(int b=a;b<16;b++)for(int c=b;c<16;c++)if(ok[a][b][c])for(int l:L[a][b])for(int r:L[a][c])for(int s:L[b][c]){A x{l,r,s,a,b,c};bool maximal=true;for(int i=1;i<16;i*=2){if(!(a&i)&&ok[a|i][b][c]&&ok[l][a|i][a|i]&&ok[r][a|i][a|i])maximal=false;if(!(b&i)&&ok[a][b|i][c]&&ok[l][b|i][b|i]&&ok[s][b|i][b|i])maximal=false;if(!(c&i)&&ok[a][b][c|i]&&ok[r][c|i][c|i]&&ok[s][c|i][c|i])maximal=false;}if(!maximal)continue;
 array<int,3> p{0,1,2};bool canonical=true;do{A y{get(x,p[0],p[0]),get(x,p[1],p[1]),get(x,p[2],p[2]),get(x,p[0],p[1]),get(x,p[0],p[2]),get(x,p[1],p[2])};if(make_pair(array<int,3>{y[3],y[4],y[5]},y)<make_pair(array<int,3>{x[3],x[4],x[5]},x))canonical=false;}while(next_permutation(p.begin(),p.end()));if(canonical)v.push_back(x);}
 nt+=v.size();maxv=max(maxv,v.size());
 auto check=[&](A x,A y){int rel[9][9],d[9]{};bool off=false;for(int a=0;a<9;a++)for(int b=a;b<9;b++){int A=get(x,a/3,b/3),B=get(y,a%3,b%3);rel[a][b]=rel[b][a]=R[A][B];off|=A!=B||__builtin_popcount(A)>1;if(a==b)for(int c=0;c<4;c++)if(rel[a][a]>>(5*c)&1)d[a]|=1<<c;}if(!off)return true;int z[9];auto rec=[&](auto&&self,int k)->bool{if(k==9)return true;int D=d[k];for(int i=0;i<k;i++)D&=(rel[i][k]>>(4*z[i]))&15;for(;D;D&=D-1){z[k]=__builtin_ctz(D);if(self(self,k+1))return true;}return false;};return rec(rec,0);};
 for(size_t i=0;i<v.size()&&!found;i++)for(size_t j=i;j<v.size();j++){np++;if(!check(v[i],v[j])){out<<m<<'\t'<<t;for(int z:v[i])out<<'\t'<<z;for(int z:v[j])out<<'\t'<<z;out<<endl;removed++;found=true;break;}}
}}
cout<<"processed "<<done<<" removed "<<removed<<" templates "<<nt<<" pairs "<<np<<" max_templates "<<maxv<<" elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
