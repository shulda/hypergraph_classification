// Grouped exact strong-palette AP6 test, for s=3; includes diagonal link patterns.
// A failed envelope splits the group, never proves unrestricted non-AP.
#define main census_main
#include "palette_kernel_census.cpp"
#undef main
#include <numeric>
using D=array<uint8_t,6>;
struct Diagram{int n=0; D d{}; U F=0; array<int,6>a{},b{};array<int,4> t{};};
vector<D> shapes;int tr4[4][3]={{0,1,3},{0,2,4},{1,2,5},{3,4,5}};
void shapes_init(){int E[4][4]{},k=0;for(int a=0;a<4;a++)for(int b=a+1;b<4;b++)E[a][b]=E[b][a]=k++;array<int,4> p{0,1,2,3};vector<D> vps;do{D d{};int i=0;for(int a=0;a<4;a++)for(int b=a+1;b<4;b++)d[i++]=E[p[a]][p[b]];vps.push_back(d);}while(next_permutation(p.begin(),p.end()));
 for(int code=0;code<1000000;code++){D d{};int x=code;for(int i=5;i>=0;i--){d[i]=x%10;x/=10;}if(*min_element(d.begin(),d.end())!=d[0])continue;bool ok=true;for(auto p:vps){for(int i=0;i<6;i++){if(d[p[i]]<d[i]){ok=false;break;}if(d[p[i]]>d[i])break;}if(!ok)break;}if(ok)shapes.push_back(d);}assert(shapes.size()==45475);}
struct Test {
 U K;vector<const D*> bad; vector<const Pattern*> bad3;__uint128_t tab[10][6]{};
 Test(U k):K(k){int pow3[4]={1,3,9,27};int E[6][2]={{0,1},{0,2},{0,3},{1,2},{1,3},{2,3}};for(int p=0;p<10;p++)for(int e=0;e<6;e++)for(int z=0;z<81;z++)if(K&bits[pairs[p][0]][pairs[p][1]][(z / pow3[E[e][0]]) % 3][(z / pow3[E[e][1]]) % 3])tab[p][e]|=__uint128_t(1)<<z;
 for(auto& p:patterns)if(!(tab[p.p][0]&tab[p.r][1]&tab[p.s][3]))bad3.push_back(&p);
 for(auto& d:shapes){__uint128_t a=tab[d[0]][0],b=tab[d[1]][1],c=tab[d[2]][2],e=tab[d[3]][3],f=tab[d[4]][4],g=tab[d[5]][5];if(a&b&c&e&f&g)continue;if(!(a&b&e)||!(a&c&f)||!(b&c&g)||!(e&f&g))continue;bad.push_back(&d);}
 }
 Diagram check(U Utop){
 // First check the upper envelope itself for palette AP5.
 for(auto p:bad3)for(U F:p->F)if(!(F&~Utop)){Diagram w;w.n=3;w.d={uint8_t(p->p),uint8_t(p->r),uint8_t(p->s),0,0,0};w.F=F;for(int o=0;o<8;o++){for(int i=0;i<3;i++){w.a[i]=pairs[w.d[i]][o>>i&1];w.b[i]=pairs[w.d[i]][1-(o>>i&1)];}for(int t=0;t<4;t++)if((bits[w.a[0]][w.a[1]][w.a[2]][t]|bits[w.b[0]][w.b[1]][w.b[2]][t])==F){w.t[0]=t;return w;}}assert(false);}
 int tm[4][4][4]{};for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int t=0;t<4;t++)if(Utop&bits[a][b][c][t])tm[a][b][c]|=1<<t;
 for(auto dp:bad){const D &d=*dp;array<int,6>a,b;int off[6],n=0;for(int i=0;i<6;i++){a[i]=pairs[d[i]][0];b[i]=pairs[d[i]][1];if(a[i]!=b[i])off[n++]=i;}
  for(int o=0;o<(1<<max(0,n-1));o++){auto A=a,B=b;for(int j=1;j<n;j++)if(o>>(j-1)&1)swap(A[off[j]],B[off[j]]);int s[4];bool good=true;for(int j=0;j<4;j++){auto e=tr4[j];s[j]=tm[A[e[0]]][A[e[1]]][A[e[2]]]&tm[B[e[0]]][B[e[1]]][B[e[2]]];if(!s[j]){good=false;break;}}if(!good)continue;
   for(int a=0;a<4;a++)if(s[0]>>a&1)for(int b=0;b<4;b++)if(s[1]>>b&1)for(int c=0;c<4;c++)if(s[2]>>c&1){int h=tm[a][b][c]&s[3];if(!h)continue;Diagram w;w.n=4;w.d=d;w.a=A;w.b=B;w.t={a,b,c,__builtin_ctz(h)};w.F=bits[a][b][c][w.t[3]];for(int j=0;j<4;j++){auto e=tr4[j];w.F|=bits[A[e[0]]][A[e[1]]][A[e[2]]][w.t[j]]|bits[B[e[0]]][B[e[1]]][B[e[2]]][w.t[j]];}return w;}
  }
 }
 return {};
 }
};
int main(int argc,char**argv){assert(argc==4);init();shapes_init();int lim=stoi(argv[2]);ifstream in(argv[1]);assert(in);string line;getline(in,line);U T;unsigned f4,f5;vector<U>A;vector<unsigned> flags5;vector<Entry>E;U H=0;for(int i=0;i<35;i++)if(count_if(types[i].begin(),types[i].end(),[](int c){return c<3;})>=2)H|=U(1)<<i;
 while(in>>T>>f4>>f5){uint32_t i=A.size();A.push_back(T);flags5.push_back(f5);if(!f5)continue;array<U,16>bK,bT;bK.fill(~U(0));bT.fill(~U(0));for(auto&p:perms){int k=p.pre[7];if(!(f5>>k&1))continue;U v=p.img(T),h=v&H;if(make_pair(h,v)<make_pair(bK[k],bT[k])){bK[k]=h;bT[k]=v;}}vector<Entry> local;for(int k=0;k<16;k++)if(bK[k]!=~U(0)){auto it=find_if(local.begin(),local.end(),[&](Entry&e){return e.K==bK[k]&&e.T==bT[k];});if(it==local.end())local.push_back({bK[k],bT[k],i,uint16_t(1<<k)});else it->sm|=1<<k;}E.insert(E.end(),local.begin(),local.end());}
 sort(E.begin(),E.end(),[](auto a,auto b){return tie(a.K,a.T)<tie(b.K,b.T);});vector<unsigned> flags6(A.size()),processed(A.size());string prefix=argv[3];ofstream leaves(prefix+".leaves.tsv"),fails(prefix+".fails.tsv");assert(leaves&&fails);leaves<<"K\tU\tmembers\n";fails<<"K\tU\tF\tn\ta\tb\tt\tremoved\n";
 U ng=0,calls=0,nleaves=0,nfail=0,kept=0,removed=0,processedEntries=0,groupsKept=0,maxDepth=0,totalBad=0;auto start=chrono::steady_clock::now();
 for(size_t i=0;i<E.size();){size_t j=i+1;while(j<E.size()&&E[j].K==E[i].K)j++;if(lim&&ng>=U(lim))break;ng++;U K=E[i].K;Test test(K);totalBad+=test.bad.size();U oldKept=kept;vector<size_t> v(j-i);iota(v.begin(),v.end(),i);processedEntries+=v.size();for(size_t k:v)processed[E[k].i]|=E[k].sm;
  auto rec=[&](auto&&self,const vector<size_t>&v,int depth)->void{assert(!v.empty());maxDepth=max(maxDepth,U(depth));U Utop=0;for(size_t k:v)Utop|=E[k].T;calls++;auto w=test.check(Utop);if(!w.n){kept+=v.size();nleaves++;leaves<<K<<'\t'<<Utop<<'\t'<<v.size()<<'\n';for(size_t k:v)flags6[E[k].i]|=E[k].sm;return;}nfail++;U F=w.F&~H;assert(!(w.F&~Utop));array<vector<size_t>,35>sub;U n=0;for(size_t k:v){U miss=F&~E[k].T;if(!miss)n++;else sub[__builtin_ctzll(miss)].push_back(k);}removed+=n;fails<<K<<'\t'<<Utop<<'\t'<<w.F<<'\t'<<w.n<<'\t';for(int e=0;e<w.n*(w.n-1)/2;e++)fails<<w.a[e];fails<<'\t';for(int e=0;e<w.n*(w.n-1)/2;e++)fails<<w.b[e];fails<<'\t';for(int t=0;t<(w.n==3?1:4);t++)fails<<w.t[t];fails<<'\t'<<n<<'\n';for(auto& u:sub)if(!u.empty())self(self,u,depth+1);};rec(rec,v,0);groupsKept+=oldKept<kept;i=j;if(ng%100==0){leaves.flush();fails.flush();}}
 ofstream out(prefix+".flags.tsv");assert(out);out<<"T\tAP5\tprocessed\tAP6\n";U masksKept=0,fullyProcessed=0,masksFullKept=0;for(size_t i=0;i<A.size();i++){out<<A[i]<<'\t'<<flags5[i]<<'\t'<<processed[i]<<'\t'<<flags6[i]<<'\n';masksKept+=flags6[i]!=0;fullyProcessed+=processed[i]==flags5[i];masksFullKept+=processed[i]==flags5[i]&&flags6[i]!=0;}
 assert(kept+removed==processedEntries);cout<<"shapes="<<shapes.size()<<" input_marked_orbits="<<E.size()<<" kernels_processed="<<ng<<" entries_processed="<<processedEntries<<" calls="<<calls<<" fail="<<nfail<<" leaves="<<nleaves<<" kept="<<kept<<" removed="<<removed<<" groups_kept="<<groupsKept<<" maxdepth="<<maxDepth<<" total_bad4_patterns="<<totalBad<<" masks_with_pass="<<masksKept<<" fully_processed_masks="<<fullyProcessed<<" full_masks_with_pass="<<masksFullKept<<" secs="<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
