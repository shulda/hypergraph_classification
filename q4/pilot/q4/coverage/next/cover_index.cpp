// Exact q4 coverage, indexed prefix lists, bounded-open count in same pass.
#define main old_cover_main
#include "../cover.cpp"
#undef main
#include <atomic>
#include <thread>
#include <mutex>
#include <numeric>
struct Tagged {Cube c; bool positive;};
int main(int argc,char**argv){
 if(argc!=5){cerr<<"usage: cover_index CORPUS START STOP WORKERS\n";return 2;}
 unsigned start=stoul(argv[2]),stop=stoul(argv[3]),workers=stoul(argv[4]);assert(start<stop&&stop<=4096&&workers>0&&workers<=32);
 ifstream ord("coverage/order.txt");array<bool,35> seen{};for(int i=0,j;i<35;i++){assert(bool(ord>>j)&&j>=0&&j<35&&!seen[j]);seen[j]=true;perm[j]=i;}
 U mono=pack((U(1)<<0)|(U(1)<<20)|(U(1)<<30)|(U(1)<<34));
 vector<Tagged> C;ifstream in(argv[1]);char k;U f,h;
 while(in>>k>>f>>h){assert((k=='N'||k=='P')&&!(f&h)&&!((f|h)&~FULL));f=pack(f);h=pack(h);C.push_back({{f>>LOW,h>>LOW,pattern(f&63,h&63),uint32_t(f>>6)&WM,WM^(uint32_t((f|h)>>6)&WM)},k=='P'});}assert(!C.empty());
 vector<vector<uint32_t>> index(stop-start);size_t refs=0;vector<size_t> sizes(stop-start);
 auto visit=[&](const Cube& c,auto fn){unsigned free=4095u^(c.f|c.h);for(unsigned s=free;;s=(s-1)&free){unsigned p=c.f|s;if(p>=start&&p<stop)fn(p-start);if(!s)break;}};
 for(auto& c:C)visit(c.c,[&](unsigned p){sizes[p]++;refs++;});
 for(size_t p=0;p<index.size();p++)index[p].reserve(sizes[p]);
 for(uint32_t i=0;i<C.size();i++)visit(C[i].c,[&](unsigned p){index[p].push_back(i);});
 cerr<<"index refs="<<refs<<" cubes="<<C.size()<<"\n";
 atomic<unsigned> next{start};mutex out;
 cout<<"prefix\tnegative\tpositive\topen\tbounded_open\tsec\n";
 auto run=[&]{vector<U>b(1u<<W),p(b.size());U bounded_pat=pattern(0,mono&63);uint32_t mono_word=(mono>>6)&WM;
  for(unsigned i;(i=next.fetch_add(1))<stop;){auto time=chrono::steady_clock::now();fill(b.begin(),b.end(),0);fill(p.begin(),p.end(),0);bool full=false;unsigned n=0;
   for(uint32_t j:index[i-start]){auto& t=C[j];if(t.positive){mark(p,t.c);continue;}if(full)continue;mark(b,t.c);if((++n&1023)==0)full=all_of(b.begin(),b.end(),[](U x){return x==~U(0);});}
   U neg=0,pos=0,bo=0;bool boundprefix=!(U(i)&(mono>>LOW));for(size_t j=0;j<b.size();j++){assert(!(b[j]&p[j]));neg+=__builtin_popcountll(b[j]);pos+=__builtin_popcountll(p[j]);if(boundprefix&&!(j&mono_word))bo+=__builtin_popcountll(~(b[j]|p[j])&bounded_pat);}
   lock_guard<mutex> l(out);cout<<i<<'\t'<<neg<<'\t'<<pos<<'\t'<<((U(1)<<LOW)-neg-pos)<<'\t'<<bo<<'\t'<<chrono::duration<double>(chrono::steady_clock::now()-time).count()<<endl;
  }};
 vector<thread> pool;for(unsigned i=0;i<workers;i++)pool.emplace_back(run);for(auto& t:pool)t.join();
}
