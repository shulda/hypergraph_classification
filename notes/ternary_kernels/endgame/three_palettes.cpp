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
 vector<int> v;for(int b=1;b<16;b++)for(int a:L[b][b])for(int c:L[b][b])if(a<=c){bool maximal=true;for(int i=1;i<16;i*=2)if(!(b&i)&&ok[a][b|i][b|i]&&ok[c][b|i][b|i]){maximal=false;break;}if(maximal)v.push_back(a|(b<<4)|(c<<8));}
 auto check=[&](A x,int y){int rel[6][6],d[6]{};bool off=false;for(int a=0;a<6;a++)for(int b=a;b<6;b++){int A=get(x,a/2,b/2),B=get2(y,a%2,b%2);rel[a][b]=rel[b][a]=R[A][B];off|=A!=B||__builtin_popcount(A)>1;if(a==b)for(int c=0;c<4;c++)if(rel[a][a]>>(5*c)&1)d[a]|=1<<c;}if(!off)return true;int z[6];auto rec=[&](auto&&self,int k)->bool{if(k==6)return true;int D=d[k];for(int i=0;i<k;i++)D&=(rel[i][k]>>(4*z[i]))&15;for(;D;D&=D-1){z[k]=__builtin_ctz(D);if(self(self,k+1))return true;}return false;};return rec(rec,0);};
 size_t count=0;for(int a=1;a<16&&!found;a++)for(int b=a;b<16&&!found;b++)for(int c=b;c<16&&!found;c++)if(ok[a][b][c])for(int l:L[a][b]){if(found)break;for(int r:L[a][c]){if(found)break;for(int s:L[b][c]){A x{l,r,s,a,b,c};bool maximal=true;for(int i=1;i<16;i*=2){if(!(a&i)&&ok[a|i][b][c]&&ok[l][a|i][a|i]&&ok[r][a|i][a|i])maximal=false;if(!(b&i)&&ok[a][b|i][c]&&ok[l][b|i][b|i]&&ok[s][b|i][b|i])maximal=false;if(!(c&i)&&ok[a][b][c|i]&&ok[r][c|i][c|i]&&ok[s][c|i][c|i])maximal=false;}if(!maximal)continue;count++;for(int y:v){np++;if(!check(x,y)){out<<m<<'\t'<<t;for(int z:x)out<<'\t'<<z;out<<'\t'<<y<<endl;removed++;found=true;break;}}if(found)break;}}}nt+=count;maxv=max(maxv,count);}}
cout<<"processed "<<done<<" removed "<<removed<<" templates "<<nt<<" pairs "<<np<<" max_templates "<<maxv<<" elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
