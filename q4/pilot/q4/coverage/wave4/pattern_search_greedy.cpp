// Targeted AP7 pattern search on a sorted canonical pool. Discovery only:
// every result is a literal legal-factor witness, separately audited later.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <vector>
using namespace std;using U=uint64_t;using D=array<int,10>;
struct Geometry{
 int e[5][5]{},ix[5][5][5]{};vector<array<int,3>> tr;vector<array<int,4>> tet;
 vector<array<int,2>> pairs;int pairid[4][4],id[4][4][4][4];vector<array<int,4>> types;vector<D> vp,cp;
 vector<vector<int>> edgefinish,basefinish;
 Geometry(){int k=0;for(int i=0;i<5;i++)for(int j=i+1;j<5;j++)e[i][j]=e[j][i]=k++;k=0;for(int i=0;i<5;i++)for(int j=i+1;j<5;j++)for(int l=j+1;l<5;l++){ix[i][j][l]=k++;tr.push_back({e[i][j],e[i][l],e[j][l]});}
 for(int i=0;i<5;i++)for(int j=i+1;j<5;j++)for(int l=j+1;l<5;l++)for(int m=l+1;m<5;m++)tet.push_back({ix[i][j][l],ix[i][j][m],ix[i][l][m],ix[j][l][m]});
 edgefinish.resize(10);basefinish.resize(10);for(int i=0;i<10;i++)edgefinish[*max_element(tr[i].begin(),tr[i].end())].push_back(i);for(int i=0;i<5;i++)basefinish[*max_element(tet[i].begin(),tet[i].end())].push_back(i);
 for(int a=0;a<4;a++)for(int b=a;b<4;b++){pairid[a][b]=pairid[b][a]=pairs.size();pairs.push_back({a,b});for(int c=b;c<4;c++)for(int d=c;d<4;d++)types.push_back({a,b,c,d});}
 for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int d=0;d<4;d++){array<int,4> t{a,b,c,d};sort(t.begin(),t.end());id[a][b][c][d]=find(types.begin(),types.end(),t)-types.begin();}
 array<int,5> p{0,1,2,3,4};do{D d;int i=0;for(int a=0;a<5;a++)for(int b=a+1;b<5;b++)d[i++]=e[p[a]][p[b]];vp.push_back(d);}while(next_permutation(p.begin(),p.end()));array<int,4> c{0,1,2,3};do{D d;for(int i=0;i<10;i++)d[i]=pairid[c[pairs[i][0]]][c[pairs[i][1]]];cp.push_back(d);}while(next_permutation(c.begin(),c.end()));}
 U bit(int a,int b,int c,int d){return U(1)<<id[a][b][c][d];}
 D vcanon(D d){D best=d;for(auto&p:vp){D a;for(int i=0;i<10;i++)a[i]=d[p[i]];best=min(best,a);}return best;}
 vector<D> images(D d){set<D>s;for(auto&p:cp){D a;for(int i=0;i<10;i++)a[i]=p[d[i]];s.insert(vcanon(a));}return vector<D>(s.begin(),s.end());}
 vector<U> terms(D d){U R[10][4][4];for(int i=0;i<10;i++)for(int a=0;a<4;a++)for(int b=0;b<4;b++)R[i][a][b]=bit(pairs[d[i]][0],pairs[d[i]][1],a,b);vector<U> v;for(int z=0;z<1024;z++){U f=0;for(int i=0;i<5;i++)for(int j=i+1;j<5;j++)f|=R[e[i][j]][z>>(2*i)&3][z>>(2*j)&3];v.push_back(f);}sort(v.begin(),v.end(),[](U a,U b){int x=__builtin_popcountll(a),y=__builtin_popcountll(b);return x!=y?x<y:a<b;});v.erase(unique(v.begin(),v.end()),v.end());vector<U> out;for(U f:v)if(none_of(out.begin(),out.end(),[&](U x){return (f&x)==x;}))out.push_back(f);return out;}
};
struct Factor{
 Geometry&g;D d,a,b,t,ds;U mask;int dom[4][4][4]{};int first=-1;unsigned long long nodes=0;
 Factor(Geometry&g,D d,U m):g(g),d(d),mask(m){for(int i=0;i<10;i++)if(g.pairs[d[i]][0]!=g.pairs[d[i]][1]){first=i;break;}assert(first>=0);for(int i=0;i<4;i++)for(int j=0;j<4;j++)for(int k=0;k<4;k++)for(int c=0;c<4;c++)if(m&g.bit(i,j,k,c))dom[i][j][k]|=1<<c;}
 bool base(int k){if(k==10)return true;for(int s=ds[k];s;s&=s-1){t[k]=__builtin_ctz(s);bool good=true;for(int l:g.basefinish[k]){auto z=g.tet[l];if(!(mask&g.bit(t[z[0]],t[z[1]],t[z[2]],t[z[3]]))){good=false;break;}}if(good&&base(k+1))return true;}return false;}
 bool orient(int k){nodes++;if(k==10)return base(0);auto [u,v]=g.pairs[d[k]];for(int i=0;i<((u!=v&&k!=first)?2:1);i++){a[k]=i?v:u;b[k]=i?u:v;bool good=true;for(int l:g.edgefinish[k]){auto z=g.tr[l];ds[l]=dom[a[z[0]]][a[z[1]]][a[z[2]]]&dom[b[z[0]]][b[z[1]]][b[z[2]]];if(!ds[l]){good=false;break;}}if(good&&orient(k+1))return true;}return false;}
 U required(){U f=0;for(int i=0;i<10;i++){auto z=g.tr[i];f|=g.bit(t[i],a[z[0]],a[z[1]],a[z[2]])|g.bit(t[i],b[z[0]],b[z[1]],b[z[2]]);}for(auto z:g.tet)f|=g.bit(t[z[0]],t[z[1]],t[z[2]],t[z[3]]);assert((f&mask)==f);return f;}
};
vector<int> bits(U f){vector<int>v;while(f){v.push_back(__builtin_ctzll(f));f&=f-1;}return v;}
int main(int argc,char**argv){assert(argc==7);Geometry g;ifstream in(argv[1],ios::binary|ios::ate);assert(in&&in.tellg()%8==0);size_t N=in.tellg()/8,W=(N+63)/64;in.seekg(0);vector<U> pool(N);in.read((char*)pool.data(),8*N);assert(in);array<vector<U>,35> col;for(auto&c:col)c.resize(W);for(size_t i=0;i<N;i++)for(U x=pool[i];x;x&=x-1)col[__builtin_ctzll(x)][i/64]|=U(1)<<(i%64);array<U,35> freq{};for(int j=0;j<35;j++)for(U x:col[j])freq[j]+=__builtin_popcountll(x);vector<U> alive(W,~U(0));if(N%64)alive.back()=(U(1)<<(N%64))-1;
 ifstream src(argv[2]);set<D> seen;vector<D> patterns;int j,n;U m;while(src>>j>>m>>n){int ne=n*(n-1)/2,nt=n*(n-1)*(n-2)/6;vector<int>a(ne),b(ne),t(nt);for(auto*v:{&a,&b,&t})for(int&x:*v)assert(bool(src>>x));if(n!=5)continue;D d;for(int i=0;i<10;i++)d[i]=g.pairid[a[i]][b[i]];auto imgs=g.images(d);if(seen.insert(imgs[0]).second)patterns.push_back(imgs[0]);}
 unsigned maxp=stoul(argv[4]),maxw=stoul(argv[5]);double limit=stod(argv[6]);ofstream out(argv[3]);assert(out);auto start=chrono::steady_clock::now();auto elapsed=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count();};unsigned nw=0;U removed=0;cerr<<"pool "<<N<<" source patterns "<<patterns.size()<<"\n";
 for(unsigned k=0;k<patterns.size()&&k<maxp;k++){U cand=0,fail=0,neg=0;unsigned images=0,before=nw;auto ti=elapsed();for(D d:g.images(patterns[k])){if(elapsed()>limit||nw>=maxw)break;images++;auto ts=g.terms(d);vector<vector<int>> tb;for(U t:ts)tb.push_back(bits(t));vector<U> bad(W);vector<size_t> words;for(size_t i=0;i<W;i++){U z=alive[i];for(auto&b:tb){U x=z;for(int j:b){x&=col[j][i];if(!x)break;}z&=~x;if(!z)break;}if(z){bad[i]=z;words.push_back(i);cand+=__builtin_popcountll(z);}}
  for(size_t i:words){while(bad[i]){if(elapsed()>limit||nw>=maxw)break;int b=__builtin_ctzll(bad[i]);size_t q=64*i+b;assert(q<N);U m=pool[q];Factor f(g,d,m);if(!f.orient(0)){bad[i]&=bad[i]-1;fail++;continue;}
    U F=f.required();
    // Greedily search alternative factor assignments while dropping rare types.
    U avail=m;auto bs=bits(m);sort(bs.begin(),bs.end(),[&](int a,int b){return freq[a]<freq[b];});
    for(int h:bs){U H=U(1)<<h;if(!(F&H)){avail&=~H;continue;}Factor trial(g,d,avail&~H);if(trial.orient(0)){avail&=~H;f.a=trial.a;f.b=trial.b;f.t=trial.t;F=f.required();assert((F&avail)==F);}}
    assert(none_of(ts.begin(),ts.end(),[&](U t){return (t&m)==t;}));out<<"{\"mask\":"<<m<<",\"n\":5,\"a\":[";auto emit=[&](D v){for(int j=0;j<10;j++){if(j)out<<',';out<<v[j];}};emit(f.a);out<<"],\"b\":[";emit(f.b);out<<"],\"t\":[";emit(f.t);out<<"]}\n";out.flush();nw++;
    auto fb=bits(F);for(size_t l:words){U z=bad[l];for(int j:fb){z&=col[j][l];if(!z)break;}if(z){assert((z&alive[l])==z);bad[l]^=z;alive[l]^=z;neg+=__builtin_popcountll(z);}}}
   if(elapsed()>limit||nw>=maxw)break;}
 }removed+=neg;cout<<"pattern "<<k<<" images "<<images<<" Mbad "<<cand<<" factor_fail "<<fail<<" witnesses "<<nw-before<<" removed "<<neg<<" total "<<removed<<" sec "<<elapsed()-ti<<endl;if(elapsed()>limit||nw>=maxw)break;}
 cout<<"DONE witnesses "<<nw<<" removed "<<removed<<" elapsed "<<elapsed()<<endl;
}
