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
U F[4][4096],mono;int id[4][4][4][4];int P[16][16];
int get(int x,int i,int j){return (x>>(4*(i==j?2*i:1)))&15;}
U bit(int a,int b,int c,int d){return U(1)<<id[a][b][c][d];}
int main(int argc,char**argv){assert(argc==5);int cap=stoi(argv[3]);double limit=stod(argv[4]);vector<array<int,4>> T;for(int a=0;a<4;a++)for(int b=a;b<4;b++)for(int c=b;c<4;c++)for(int d=c;d<4;d++)T.push_back({a,b,c,d});for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int d=0;d<4;d++){array<int,4> v{a,b,c,d};sort(v.begin(),v.end());id[a][b][c][d]=find(T.begin(),T.end(),v)-T.begin();}
for(int t=0;t<4;t++){mono|=bit(t,t,t,t);for(int x=0;x<4096;x++){U f=bit(t,t,t,t);for(int i=0;i<2;i++){int A=get(x,i,i),B=get(x,0,1);for(int a=0;a<4;a++)if(A>>a&1)for(int b=0;b<4;b++)for(int c=0;c<4;c++){if((A>>b&1)&&(A>>c&1))f|=bit(t,a,b,c);if((B>>b&1)&&(B>>c&1))f|=bit(t,a,b,c);}}F[t][x]=f;}}
ifstream in(argv[1],ios::binary);assert(in);vector<U>pool;U m;while(in.read((char*)&m,8))if(m&mono)pool.push_back(m);mt19937 rng(20261211);if(cap>0)shuffle(pool.begin(),pool.end(),rng);ofstream out(argv[2]);assert(out);auto start=chrono::steady_clock::now();size_t done=0,removed=0,nt=0,np=0,maxv=0;for(U m:pool){if(cap&&done>=size_t(cap))break;if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>limit)break;done++;int R[4][4]{};for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int d=0;d<4;d++)if(m&bit(a,b,c,d))R[a][b]|=1<<(4*c+d);for(int A=1;A<16;A++)for(int B=1;B<16;B++){int r=65535;for(int a=0;a<4;a++)if(A>>a&1)for(int b=0;b<4;b++)if(B>>b&1)r&=R[a][b];P[A][B]=r;}
bool found=false;for(int t=0;t<4&&!found;t++)if(m&bit(t,t,t,t)){vector<int> v;for(int a=1;a<16;a++)for(int b=1;b<16;b++)for(int c=a;c<16;c++){int x=a|(b<<4)|(c<<8);if(F[t][x]&~m)continue;bool maximal=true;for(int i=0;i<12;i++)if(!(x>>i&1)&&!(F[t][x|(1<<i)]&~m)){maximal=false;break;}if(maximal)v.push_back(x);}nt+=v.size();maxv=max(maxv,v.size());for(size_t i=0;i<v.size()&&!found;i++)for(size_t j=i;j<v.size();j++){int x=v[i],y=v[j];np++;int rel[4][4],d[4]{};bool off=false;for(int a=0;a<4;a++)for(int b=a;b<4;b++){int A=get(x,a/2,b/2),B=get(y,a%2,b%2);rel[a][b]=rel[b][a]=P[A][B];off|=A!=B||__builtin_popcount(A)>1;if(a==b)for(int c=0;c<4;c++)if(rel[a][a]>>(5*c)&1)d[a]|=1<<c;}if(!off)continue;
int z[4];auto rec=[&](auto&&self,int k)->bool{if(k==4)return true;int D=d[k];for(int i=0;i<k;i++)D&=(rel[i][k]>>(4*z[i]))&15;for(;D;D&=D-1){z[k]=__builtin_ctz(D);if(self(self,k+1))return true;}return false;};if(!rec(rec,0)){out<<m<<'\t'<<t<<'\t'<<x<<'\t'<<y<<endl;removed++;found=true;break;}}}}
cout<<"processed "<<done<<" removed "<<removed<<" templates "<<nt<<" pairs "<<np<<" max_templates "<<maxv<<" elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
