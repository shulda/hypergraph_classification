// Deterministic canonical residual sweep, explicit certificates for AP4/AP5/AP6 and Ramsey.
#define main coverage_main
#include "cover.cpp"
#undef main
#include "ap6lib.cpp"
#include <sstream>
#include <iomanip>
#include <filesystem>
#include <limits>
#include <functional>
#include <set>
using namespace std;
using U=uint64_t;
struct Filter {
 Model M{4}; Six S{M};
 // Canonical masks use original lexicographic tetrahedron order, even though bitset is packed.
 vector<array<array<U,4096>,3>> images;
 function<void(U,U)> learn;
 U bit(int a,int b,int c,int d){return U(1)<<M.id[a][b][c][d];}
 U hit(U m,const vector<U>& sets){
  U H=0;for(U s:sets){assert(s&~m);H|=s&~m;}
  for(int i=0;i<35;i++)if(H>>i&1){U h=H^(U(1)<<i);if(all_of(sets.begin(),sets.end(),[&](U s){return bool(s&h);}))H=h;}
  return H;
 }
 template<class A,class B,class C> pair<U,U> finite_cube(U m,int n,const A&a,const B&b,const C&t){
  int e[4][4]{},k=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)e[i][j]=e[j][i]=k++;
  U F=0;int t0=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)for(int l=j+1;l<n;l++){
   int x=e[i][j],y=e[i][l],z=e[j][l],c=t[t0++];F|=bit(c,a[x],a[y],a[z])|bit(c,b[x],b[y],b[z]);}
  if(n==4)F|=bit(t[0],t[1],t[2],t[3]);assert((F&m)==F);
  vector<U> sets;sets.reserve(1u<<(2*n));
  for(unsigned z=0;z<(1u<<(2*n));z++){U S=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)S|=bit(a[e[i][j]],b[e[i][j]],(z>>(2*i))&3,(z>>(2*j))&3);sets.push_back(S);}
  return {F,hit(m,sets)};
 }
 Filter(){images.resize(24);for(int p=0;p<24;p++)for(int k=0;k<3;k++)for(int x=1;x<4096;x++){
  int t=__builtin_ctz(x),i=12*k+t; U z=0;
  if(i<35) {int j=find(perm.begin(),perm.end(),i)-perm.begin();z=U(1)<<M.perms[p][j];}
  images[p][k][x]=images[p][k][x&(x-1)]|z;
 }}
 bool canonical(U x,U& orig){unsigned a=x&4095,b=(x>>12)&4095,c=x>>24;
  orig=images[0][0][a]|images[0][1][b]|images[0][2][c];
  for(int p=1;p<24;p++)if((images[p][0][a]|images[p][1][b]|images[p][2][c])<orig)return false;
  return true;
 }
 // output finite witness as one line, with lex edges and triples.
 template<class A,class B,class C> void finite(ofstream& out,U m,int n,const A&a,const B&b,const C&t,const char*kind){
  auto arr=[&](auto &v){out<<'[';bool first=true;for(int u:v){if(!first)out<<',';first=false;out<<u;}out<<']';};
  out<<"{\"mask\":"<<m<<",\"n\":"<<n<<",\"a\":";arr(a);out<<",\"b\":";arr(b);out<<",\"t\":";arr(t);out<<",\"kind\":\""<<kind<<"\"";
  if(learn){auto [F,H]=finite_cube(m,n,a,b,t);out<<",\"F\":"<<F<<",\"H\":"<<H;out<<"}\n";learn(F,H);}
  else out<<"}\n";
 }
 // First check AP4 and AP5, then Ramsey necessary condition. On failure, return explicit cert.
 int small(U m,ofstream& out){
  // S.init sets completion relations and common factor triple masks for use by all tests.
  S.init(m);
  int rows[16][4]{},tm[20]{};
  for(int a=0;a<4;a++)for(int b=0;b<4;b++){
   auto it=find(S.pairs.begin(),S.pairs.end(),array<int,2>{min(a,b),max(a,b)});assert(it!=S.pairs.end());int p=it-S.pairs.begin();
   int any=0;for(int c=0;c<4;c++){rows[4*a+b][c]=S.rows[p][c];any|=S.rows[p][c];}
   if(!any&&a!=b){finite(out,m,2,array<int,1>{a},array<int,1>{b},array<int,0>{},"AP4");return 4;}
  }
  for(int i=0;i<20;i++){auto [a,b,c]=M.triples[i];tm[i]=S.tm[a][b][c];}
  for(auto d:M.ds){if(d.diag)continue;int t=tm[d.l]&tm[d.h];if(!t)continue;
   bool ok=false;for(int a=0;a<4&&!ok;a++){int bs=rows[d.p][a];while(bs){int b=__builtin_ctz(bs);bs&=bs-1;if(rows[d.r][a]&rows[d.s][b]){ok=true;break;}}}
   if(!ok){finite(out,m,3,array<int,3>{d.p/4,d.r/4,d.s/4},array<int,3>{d.p%4,d.r%4,d.s%4},array<int,1>{__builtin_ctz(t)},"AP5");return 5;}
  }
  int loop[4][4];for(int a=0;a<4;a++)for(int b=0;b<4;b++){int s=0;for(int c=0;c<4;c++)if(rows[4*a+b][c]>>c&1)s|=1<<c;loop[a][b]=s;}
  for(int t=0;t<4;t++)if(S.tm[t][t][t]>>t&1){
   int good=0;for(int s=1;s<16;s++){bool legal=true;for(int i=0;i<20&&legal;i++){auto[a,b,c]=M.triples[i];if((s>>a&1)&&(s>>b&1)&&(s>>c&1)&&!(tm[i]>>t&1))legal=false;}if(legal)good|=1<<s;}
   int maximal=good;for(int s=1;s<16;s++)if(good>>s&1)for(int r=1;r<16;r++)if(s!=r&&(good>>r&1)&&(s&r)==s){maximal&=~(1<<s);break;}
   for(int u=1;u<16;u++)if(maximal>>u&1)for(int v=u;v<16;v++)if(maximal>>v&1){if(u==v&&__builtin_popcount(u)==1)continue;int l=15;
    for(int a=0;a<4;a++)if(u>>a&1)for(int b=0;b<4;b++)if(v>>b&1)l&=loop[a][b];
    if(!l){out<<"{\"mask\":"<<m<<",\"kind\":\"Ramsey\",\"t\":"<<t<<",\"U\":"<<u<<",\"V\":"<<v;
     if(learn){U F=bit(t,t,t,t);for(int S:{u,v})for(int a=0;a<4;a++)if(S>>a&1)for(int b=a;b<4;b++)if(S>>b&1)for(int c=b;c<4;c++)if(S>>c&1)F|=bit(t,a,b,c);assert((F&m)==F);
       vector<U> M(4);for(int a=0;a<4;a++)if(u>>a&1)for(int b=0;b<4;b++)if(v>>b&1)for(int d=0;d<4;d++)M[d]|=bit(a,b,d,d);
       U H=hit(m,M);out<<",\"F\":"<<F<<",\"H\":"<<H<<"}\n";learn(F,H);
     }else out<<"}\n";return 7;}
   }
  }
  return 0;
 }
 bool six(U m,ofstream& out){ // S has already been initialized on this mask.
  for(auto d:S.diagrams){bool diag=true;for(int p:d)if(S.pairs[p][0]!=S.pairs[p][1]){diag=false;break;}if(diag)continue;
   if(S.sat(d)||!S.factors(d))continue;
   finite(out,m,4,S.wa,S.wb,S.wt,"AP6");return true;
  }return false;
 }
};
int main(int argc,char** argv){
 if(argc<4){cerr<<"usage: filter OUTDIR CAP_PER_SHARD PREFIX [PREFIX ...] (CAP=0 means unlimited)\n";return 2;}
 string dir=argv[1];filesystem::create_directories(dir);U cap=stoull(argv[2]);
 ifstream ord("coverage/order.txt");for(int i=0,j;i<35;i++){ord>>j;assert(j>=0&&j<35);perm[j]=i;}
 vector<Cube> cubes;set<pair<U,U>> unique;ifstream in(getenv("CUBE_FILE")?getenv("CUBE_FILE"):"coverage/cubes.tsv");char kind;U f,h;
 while(in>>kind>>f>>h){assert(!(f&h)&&!((f|h)&~FULL));f=pack(f);h=pack(h);unique.insert({f,h});cubes.push_back({f>>LOW,h>>LOW,pattern(f&63,h&63),uint32_t(f>>6)&WM,WM^(uint32_t((f|h)>>6)&WM)});}
 assert(!cubes.empty());Filter F; vector<U> b(U(1)<<W);cout<<"prefix\topen_labelled\tcanonical_tested\tAP4\tAP5\tRamsey\tAP6\tsurvive\tcomplete\tpost_open_labelled\tlearned_images\tsec\n";
 for(int j=3;j<argc;j++){
  unsigned pref=stoul(argv[j]);assert(pref<(1u<<HI));auto start=chrono::steady_clock::now();fill(b.begin(),b.end(),0);
  for(auto &c:cubes)if((pref&c.f)==c.f&&!(pref&c.h))mark(b,c);
  U labelled=(U(1)<<LOW)-count(b), tested=0,counts[8]{},survive=0;bool complete=true;
  U oldsize=cubes.size();
  if(getenv("ADAPTIVE"))F.learn=[&](U f,U h){
   for(auto &p:F.M.perms){U a=0,c=0;for(U w=f;w;w&=w-1)a|=U(1)<<perm[p[__builtin_ctzll(w)]];for(U w=h;w;w&=w-1)c|=U(1)<<perm[p[__builtin_ctzll(w)]];
    if(!unique.insert({a,c}).second)continue;
    Cube cc{a>>LOW,c>>LOW,pattern(a&63,c&63),uint32_t(a>>6)&WM,WM^(uint32_t((a|c)>>6)&WM)};cubes.push_back(cc);
    if((pref&cc.f)==cc.f&&!(pref&cc.h))mark(b,cc);
   }
  };
  string name=dir+"/"+to_string(pref);ofstream neg(name+".neg.jsonl"),pos(name+".open.txt");assert(neg&&pos);
  for(U i=0;i<b.size()&&complete;i++){
   U w=~b[i];while(w){int z=__builtin_ctzll(w);w&=w-1;U p=(U(pref)<<LOW)|(i<<6)|z,m;
    if(!F.canonical(p,m))continue;
    if(cap&&tested>=cap){complete=false;break;}
    tested++;int res=F.small(m,neg);if(res)counts[res]++;else if(F.six(m,neg))counts[6]++;else{pos<<m<<'\n';survive++;}
    if(F.learn)w&=~b[i];if(!(tested%256)){neg.flush();pos.flush();}
   }
  }
  neg.flush();pos.flush();assert(neg&&pos);cout<<pref<<'\t'<<labelled<<'\t'<<tested<<'\t'<<counts[4]<<'\t'<<counts[5]<<'\t'<<counts[7]<<'\t'<<counts[6]<<'\t'<<survive<<'\t'<<complete<<'\t'<<((U(1)<<LOW)-count(b))<<'\t'<<(cubes.size()-oldsize)<<'\t'<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
 }
}
