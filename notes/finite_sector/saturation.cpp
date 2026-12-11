#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std; using U=uint64_t;
int bitid[4][4][4][4];int support[4][16][16];
int pc(int x){return __builtin_popcount((unsigned)x);}
int e(int i,int j){if(i>j)swap(i,j);return j*(j-1)/2+i;}
int tr(int i,int j,int k){return k*(k-1)*(k-2)/6+j*(j-1)/2+i;}
void init(){int l=0;for(int a=0;a<4;a++)for(int b=a;b<4;b++)for(int c=b;c<4;c++)for(int d=c;d<4;d++){array<int,4> t{a,b,c,d};do{bitid[t[0]][t[1]][t[2]][t[3]]=l;}while(next_permutation(t.begin(),t.end()));l++;}assert(l==35);}
bool allowed(U m,int a,int b,int c,int d){return (m>>bitid[a][b][c][d])&1;}
void table(U m){for(int t=0;t<4;t++)for(int b=1;b<16;b++)for(int c=1;c<16;c++){int s=0;for(int x=0;x<4;x++)for(int y=0;y<4;y++)if((b>>x&1)&&(c>>y&1))for(int z=0;z<4;z++)if(allowed(m,t,x,y,z))s|=1<<z;support[t][b][c]=s;}}
struct Solver{int n,ne;vector<array<int,4>> cs;vector<vector<int>> inc;mt19937 &rng;int nodes=0,cap;bool stopped=false;Solver(int n,const vector<int>& A,mt19937&r,int cap):n(n),ne(n*(n-1)/2),inc(ne),rng(r),cap(cap){for(int k=2;k<n;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++){int s=cs.size();cs.push_back({e(i,j),e(i,k),e(j,k),A[tr(i,j,k)]});for(int z=0;z<3;z++)inc[cs.back()[z]].push_back(s);}}
bool prop(vector<int>&d){bool change=true;while(change){change=false;for(auto c:cs){for(int k=0;k<3;k++){int &x=d[c[k]], y=d[c[(k+1)%3]],z=d[c[(k+2)%3]];int v=x&support[c[3]][y][z];if(!v)return false;if(v!=x){x=v;change=true;}}}}return true;}
// 1 sat, 0 unsat, -1 node limit. d returned as singleton domains if sat.
int dfs(vector<int>&d){if(++nodes>cap){stopped=true;return -1;}if(!prop(d))return 0;int x=-1,k=5;for(int i=0;i<ne;i++){int p=pc(d[i]);if(p>1&&p<k){x=i;k=p;}}if(x<0)return 1;array<int,4> a{0,1,2,3};shuffle(a.begin(),a.end(),rng);for(int c:a)if(d[x]>>c&1){auto b=d;b[x]=1<<c;int r=dfs(b);if(r==1){d=move(b);return 1;}if(r<0)return -1;}return 0;}
int run(vector<int>&d){nodes=0;stopped=false;return dfs(d);}
};
int main(int argc,char**argv){assert(argc==8);init();ifstream in(argv[1],ios::binary);assert(in);vector<U>M;U m;while(in.read((char*)&m,8))M.push_back(m);mt19937 rng(stoul(argv[7]));shuffle(M.begin(),M.end(),rng);int count=stoi(argv[3]),chains=stoi(argv[4]),maxn=stoi(argv[5]);double lim=stod(argv[6]);ofstream out(argv[2]);int hit=0,done=0,unk=0;long long calls=0,nodes=0;auto start=chrono::steady_clock::now();auto sec=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count();};for(U m:M){if(done>=count||sec()>lim)break;table(m);array<int,4>L{};for(int a=0;a<4;a++)for(int t=0;t<4;t++){int l=t==a;for(int u=0;u<4;u++)for(int v=0;v<4;v++)l+=allowed(m,t,a,u,v);L[a]=max(L[a],l);}bool found=false;for(int it=0;it<chains&&!found&&sec()<lim;it++){vector<int>A{int(rng()%4)};for(int n=3;n<=maxn&&!found&&sec()<lim;n++){Solver s(n,A,rng,50000);int ne=s.ne;vector<array<int,4>> C(ne);for(int k=2;k<n;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++){int a=A[tr(i,j,k)];C[e(i,j)][a]++;C[e(i,k)][a]++;C[e(j,k)][a]++;}
vector<pair<int,int>> tests;for(int p=0;p<ne;p++)for(int c=0;c<4;c++)if(C[p][c]<L[c])tests.emplace_back(p,c);shuffle(tests.begin(),tests.end(),rng);vector<int> domains(ne,15);bool p0=s.prop(domains);if(!p0){assert(!tests.empty());auto [p,c]=tests[0];out<<m<<'\t'<<n<<'\t'<<p<<'\t'<<c<<'\t';for(int a:A)out<<a;out<<'\n';out.flush();hit++;found=true;break;}if(n>=5){for(auto [p,c]:tests)if(!(domains[p]>>c&1)){out<<m<<'\t'<<n<<'\t'<<p<<'\t'<<c<<'\t';for(int a:A)out<<a;out<<'\n';out.flush();hit++;found=true;break;}if(found)break;int nt=min(8,(int)tests.size());for(int j=0;j<nt&&!found&&sec()<lim;j++){auto[p,c]=tests[j];vector<int>d=domains;d[p]=1<<c;int r=s.run(d);calls++;nodes+=s.nodes;if(!r){out<<m<<'\t'<<n<<'\t'<<p<<'\t'<<c<<'\t';for(int a:A)out<<a;out<<'\n';out.flush();hit++;found=true;}else if(r<0)unk++;}}if(found||n==maxn)break;auto d=domains;int r=s.run(d);calls++;nodes+=s.nodes;if(r<0){unk++;break;}if(!r){if(!tests.empty()){auto[p,c]=tests[0];out<<m<<'\t'<<n<<'\t'<<p<<'\t'<<c<<'\t';for(int a:A)out<<a;out<<'\n';out.flush();hit++;found=true;}break;}for(int x:d)A.push_back(__builtin_ctz((unsigned)x));}}
done++;}cout<<"attempted "<<done<<" hit "<<hit<<" calls "<<calls<<" nodes "<<nodes<<" unknown "<<unk<<" sec "<<sec()<<endl;}
