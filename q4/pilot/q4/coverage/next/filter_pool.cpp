// Restrict a supplied pool of masks to the residual of a frozen cube corpus.
#define main old_cover_main
#include "../cover.cpp"
#undef main
#include <set>
int main(int argc,char**argv){assert(argc>=3);ifstream ord("coverage/order.txt");for(int i=0,j;i<35;i++){assert(bool(ord>>j));perm[j]=i;}
 vector<Cube> c;ifstream in(argv[1]);char k;U f,h;while(in>>k>>f>>h){assert(!(f&h));f=pack(f);h=pack(h);c.push_back({f>>LOW,h>>LOW,pattern(f&63,h&63),uint32_t(f>>6)&WM,WM^(uint32_t((f|h)>>6)&WM)});}
 vector<vector<pair<U,U>>> pools(4096);set<U> seen;for(int a=2;a<argc;a++){ifstream q(argv[a]);U m;while(q>>m)if(seen.insert(m).second){U p=pack(m);pools[p>>LOW].push_back({m,p&((U(1)<<LOW)-1)});}}
 vector<U> b(1u<<W);U left=0;for(unsigned i=0;i<4096;i++)if(!pools[i].empty()){fill(b.begin(),b.end(),0);for(auto& x:c)if((i&x.f)==x.f&&!(i&x.h))mark(b,x);for(auto[m,s]:pools[i])if(!(b[s>>6]>>(s&63)&1)){cout<<m<<'\n';left++;}}
 cerr<<"input="<<seen.size()<<" residual="<<left<<"\n";
}
