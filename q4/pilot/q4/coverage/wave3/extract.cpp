// Enumerate canonical residual masks from the frozen audited cube corpus.
// Output is split into contiguous ranges of packed prefixes; only completed files are used.
#define main old_cover_main
#include "../cover.cpp"
#undef main
#include <atomic>
#include <thread>
#include <mutex>
#include <filesystem>
using namespace std;
struct Tagged {Cube c; bool positive;};
int main(int argc,char**argv){
 if(argc!=6){cerr<<"usage: extract CORPUS START STOP WORKERS OUTDIR\n";return 2;}
 unsigned start=stoul(argv[2]),stop=stoul(argv[3]),workers=stoul(argv[4]);assert(start<stop&&stop<=4096&&workers>0&&workers<=32);
 filesystem::create_directories(argv[5]);
 ifstream ord("coverage/order.txt");array<int,35> inv{};array<bool,35> seen{};for(int i=0,j;i<35;i++){assert(bool(ord>>j)&&j>=0&&j<35&&!seen[j]);seen[j]=true;perm[j]=i;inv[i]=j;}
 vector<array<int,4>> T;for(int a=0;a<4;a++)for(int b=a;b<4;b++)for(int c=b;c<4;c++)for(int d=c;d<4;d++)T.push_back({a,b,c,d});
 vector<array<array<U,4096>,3>> lut;array<int,4> p{0,1,2,3};do{array<array<U,4096>,3> table{};array<int,35> map{};for(int j=0;j<35;j++){auto t=T[inv[j]];for(int& x:t)x=p[x];sort(t.begin(),t.end());map[j]=find(T.begin(),T.end(),t)-T.begin();assert(map[j]<35);}for(int k=0;k<3;k++)for(int i=1;i<4096;i++){int b=12*k+__builtin_ctz(i);table[k][i]=table[k][i&(i-1)]|(b<35?(U(1)<<map[b]):0);}lut.push_back(table);}while(next_permutation(p.begin(),p.end()));
 assert(lut.size()==24);
 auto canonical=[&](U x,U& orig){unsigned a=x&4095,b=(x>>12)&4095,c=x>>24;orig=lut[0][0][a]|lut[0][1][b]|lut[0][2][c];for(int i=1;i<24;i++)if((lut[i][0][a]|lut[i][1][b]|lut[i][2][c])<orig)return false;return true;};
 vector<Tagged>C;ifstream in(argv[1]);char k;U f,h;while(in>>k>>f>>h){assert((k=='N'||k=='P')&&!(f&h)&&!((f|h)&~FULL));f=pack(f);h=pack(h);C.push_back({{f>>LOW,h>>LOW,pattern(f&63,h&63),uint32_t(f>>6)&WM,WM^(uint32_t((f|h)>>6)&WM)},k=='P'});}assert(!C.empty());
 vector<vector<uint32_t>> index(stop-start);vector<size_t> sizes(stop-start);auto visit=[&](const Cube& c,auto fn){unsigned free=4095u^(c.f|c.h);for(unsigned s=free;;s=(s-1)&free){unsigned p=c.f|s;if(p>=start&&p<stop)fn(p-start);if(!s)break;}};
 for(auto& c:C)visit(c.c,[&](unsigned p){sizes[p]++;});for(size_t p=0;p<index.size();p++)index[p].reserve(sizes[p]);for(uint32_t i=0;i<C.size();i++)visit(C[i].c,[&](unsigned p){index[p].push_back(i);});
 U mono=(U(1)<<0)|(U(1)<<20)|(U(1)<<30)|(U(1)<<34);atomic<unsigned> next{start};mutex out;
 cout<<"prefix\tnegative\tpositive\topen\tcanonical\tbounded_canonical\tsec\n";
 auto run=[&]{vector<U>b(1u<<W),pos(b.size());vector<U> result;for(unsigned i;(i=next.fetch_add(1))<stop;){auto time=chrono::steady_clock::now();fill(b.begin(),b.end(),0);fill(pos.begin(),pos.end(),0);bool full=false;unsigned n=0;
  for(uint32_t j:index[i-start]){auto& t=C[j];if(t.positive){mark(pos,t.c);continue;}if(full)continue;mark(b,t.c);if((++n&1023)==0)full=all_of(b.begin(),b.end(),[](U x){return x==~U(0);});}
  result.clear();U neg=0,positive=0,bo=0;for(size_t j=0;j<b.size();j++){assert(!(b[j]&pos[j]));neg+=__builtin_popcountll(b[j]);positive+=__builtin_popcountll(pos[j]);for(U w=~(b[j]|pos[j]);w;w&=w-1){U m,x=(U(i)<<LOW)|(U(j)<<6)|__builtin_ctzll(w);if(canonical(x,m)){result.push_back(m);bo+=!(m&mono);}}}
  string path=string(argv[5])+"/"+to_string(i)+".bin";{ofstream f(path+".tmp",ios::binary);assert(f);f.write(reinterpret_cast<const char*>(result.data()),result.size()*sizeof(U));f.close();assert(f);}filesystem::rename(path+".tmp",path);
  lock_guard<mutex>l(out);cout<<i<<'\t'<<neg<<'\t'<<positive<<'\t'<<((U(1)<<LOW)-neg-positive)<<'\t'<<result.size()<<'\t'<<bo<<'\t'<<chrono::duration<double>(chrono::steady_clock::now()-time).count()<<endl;
 }};vector<thread>pool;for(unsigned i=0;i<workers;i++)pool.emplace_back(run);for(auto&t:pool)t.join();
}
