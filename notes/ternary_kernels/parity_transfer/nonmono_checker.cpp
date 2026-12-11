// Four parts, two independent cuts, base colour depends on the cut flags of a triple.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <set>
#include <vector>
using namespace std;using U=uint64_t;
int ids[4][4][4][4];U table[16][16][4][4];U baseF[256];vector<array<int,4>> T;
U bit(int a,int b,int c,int d){return U(1)<<ids[a][b][c][d];}
int flag(int i,int j,int k){int a=i%2,b=j%2,c=k%2;int x=a^(i/2),y=b^(j/2),z=c^(k/2);return (a!=b||a!=c)+2*(x!=y||x!=z);}
int at(int g,int h){return (g>>(2*h))&3;}
vector<U> minimal(vector<U> v){sort(v.begin(),v.end(),[](U a,U b){int x=__builtin_popcountll(a),y=__builtin_popcountll(b);return x!=y?x<y:a<b;});v.erase(unique(v.begin(),v.end()),v.end());vector<U>r;for(U x:v){bool good=true;for(U y:r)if((x&y)==y){good=false;break;}if(good)r.push_back(x);}return r;}
int main(int argc,char**argv){assert(argc==5);double lim=stod(argv[3]);int maxpat=stoi(argv[4]);auto start=chrono::steady_clock::now();auto sec=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count();};
 for(int a=0;a<4;a++)for(int b=a;b<4;b++)for(int c=b;c<4;c++)for(int d=c;d<4;d++)T.push_back({a,b,c,d});for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int d=0;d<4;d++){array<int,4> v{a,b,c,d};sort(v.begin(),v.end());ids[a][b][c][d]=find(T.begin(),T.end(),v)-T.begin();}
 for(int A=1;A<16;A++)for(int B=1;B<16;B++)for(int u=0;u<4;u++)for(int v=0;v<4;v++){U w=0;for(int a=0;a<4;a++)if(A>>a&1)for(int b=0;b<4;b++)if(B>>b&1)w|=bit(a,b,u,v);table[A][B][u][v]=w;}
 for(int g=0;g<256;g++)for(int i=0;i<4;i++)for(int j=i;j<4;j++)for(int k=j;k<4;k++)for(int l=k;l<4;l++)baseF[g]|=bit(at(g,flag(i,j,k)),at(g,flag(i,j,l)),at(g,flag(i,k,l)),at(g,flag(j,k,l)));
 ifstream in(argv[1],ios::binary|ios::ate);assert(in&&in.tellg()%8==0);size_t N=in.tellg()/8;in.seekg(0);vector<U>P(N);in.read(reinterpret_cast<char*>(P.data()),8*N);assert(in);U mono=bit(0,0,0,0)|bit(1,1,1,1)|bit(2,2,2,2)|bit(3,3,3,3);vector<U>pool;for(U m:P)if(m&mono)pool.push_back(m);ofstream out(argv[2]);assert(out);
 int pats=0,nontrivial=0;uint64_t ft=0,mt=0,rem=0;bool complete=true;for(int s=0;s<4;s++)for(int r=0;r<4;r++)for(int A=1;A<16;A++)for(int B=1;B<16;B++){
 if(make_pair(s,A)>make_pair(r,B)|| (s==r&&A==B&&(A==(1<<s))))continue;
 if(sec()>lim||pats>=maxpat){complete=false;goto done;}pats++;
 int W[4][4][2];for(int i=0;i<4;i++)for(int j=i;j<4;j++){W[i][j][0]=i%2!=j%2?A:1<<s;W[i][j][1]=((i%2)^(i/2))!=((j%2)^(j/2))?B:1<<r;}
 vector<U> Ms;for(int z=0;z<256;z++){U m=0;for(int i=0;i<4;i++)for(int j=i;j<4;j++)m|=table[W[i][j][0]][W[i][j][1]][at(z,i)][at(z,j)];Ms.push_back(m);}Ms=minimal(Ms);mt+=Ms.size();
 U L[4][4]{};for(int h=0;h<4;h++)for(int t=0;t<4;t++){U F=0;if(h&1){for(int a=0;a<4;a++)if(A>>a&1)for(int b=a;b<4;b++)if(A>>b&1)F|=bit(t,s,a,b);}else F|=bit(t,s,s,s);if(h&2){for(int a=0;a<4;a++)if(B>>a&1)for(int b=a;b<4;b++)if(B>>b&1)F|=bit(t,r,a,b);}else F|=bit(t,r,r,r);L[h][t]=F;}
 vector<pair<U,int>> F;for(int g=0;g<256;g++){U f=baseF[g];for(int h=0;h<4;h++)f|=L[h][at(g,h)];bool useful=true;for(U m:Ms)if((f&m)==m){useful=false;break;}if(useful)F.emplace_back(f,g);}
 sort(F.begin(),F.end(),[](auto a,auto b){int x=__builtin_popcountll(a.first),y=__builtin_popcountll(b.first);return x!=y?x<y:a<b;});vector<pair<U,int>> fs;for(auto [f,g]:F){bool good=true;for(auto [a,b]:fs)if((f&a)==a){good=false;break;}if(good)fs.emplace_back(f,g);}if(fs.empty())continue;nontrivial++;ft+=fs.size();
 size_t next=0;for(U m:pool){int g=-1;for(auto [f,h]:fs)if((m&f)==f){g=h;break;}if(g<0){pool[next++]=m;continue;}bool possible=false;for(U a:Ms)if((m&a)==a){possible=true;break;}if(possible)pool[next++]=m;else {out<<m<<'\t'<<s<<'\t'<<r<<'\t'<<A<<'\t'<<B<<'\t'<<g<<'\n';rem++;}}pool.resize(next);out.flush();if(pats%100==0)cerr<<"patterns "<<pats<<" removed "<<rem<<" alive "<<pool.size()<<" sec "<<sec()<<'\n';
 }
 done:cout<<"patterns "<<pats<<" nontrivial "<<nontrivial<<" F terms "<<ft<<" M terms "<<mt<<" removed "<<rem<<" open_unbounded "<<pool.size()<<" completed "<<complete<<" sec "<<sec()<<endl;return 0;}
