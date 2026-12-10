// Independent, small q=3 enumerator. C++17. Mask bits are lex-sorted tetrahedra.
#include <algorithm>
#include <array>
#include <cassert>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
using A=array<int,10>;
int ids[3][3][3][3], tm[3][3][3], rows[6][3], loops[6];
vector<array<int,4>> types;
vector<array<int,2>> pairs;
int mask;
bool ok(int a,int b,int c,int d){return mask>>ids[a][b][c][d]&1;}
void init(int m){mask=m;for(int a=0;a<3;a++)for(int b=0;b<3;b++)for(int c=0;c<3;c++){tm[a][b][c]=0;for(int d=0;d<3;d++)if(ok(a,b,c,d))tm[a][b][c]|=1<<d;}for(int p=0;p<6;p++){loops[p]=0;auto [a,b]=pairs[p];for(int c=0;c<3;c++){rows[p][c]=tm[a][b][c];if(rows[p][c]>>c&1)loops[p]|=1<<c;}}}
bool ramsey(bool strong){for(int t=0;t<3;t++)if(ok(t,t,t,t)){vector<int> ps;for(int s=1;s<8;s++){bool good=true;for(int a=0;a<3;a++)for(int b=0;b<3;b++)for(int c=0;c<3;c++)if((s>>a&1)&&(s>>b&1)&&(s>>c&1)&&!ok(t,a,b,c))good=false;if(good)ps.push_back(s);}for(int s:ps)for(int r:ps){if(!strong&&s==r&&!(s&(s-1)))continue;int ds=7;for(int p=0;p<6;p++){auto [a,b]=pairs[p];if(((s>>a&1)&&(r>>b&1))||((s>>b&1)&&(r>>a&1)))ds&=loops[p];}if(!ds)return false;}}return true;}
struct Test {
 int n,ne,nt=0,es[5][5]{},idx[5][5][5]{};
 vector<array<int,3>> tr;vector<array<int,4>> tet;vector<A> patterns;
 Test(int n):n(n){ne=n*(n-1)/2;int k=0;for(int j=1;j<n;j++)for(int i=0;i<j;i++)es[i][j]=es[j][i]=k++;for(int c=2;c<n;c++)for(int b=1;b<c;b++)for(int a=0;a<b;a++){idx[a][b][c]=nt++;tr.push_back({es[a][b],es[a][c],es[b][c]});}for(int d=3;d<n;d++)for(int c=2;c<d;c++)for(int b=1;b<c;b++)for(int a=0;a<b;a++)tet.push_back({idx[a][b][c],idx[a][b][d],idx[a][c][d],idx[b][c][d]});
 vector<A> perms;vector<int> p(n);for(int i=0;i<n;i++)p[i]=i;do{A d{};int k=0;for(int j=1;j<n;j++)for(int i=0;i<j;i++)d[k++]=es[p[i]][p[j]];perms.push_back(d);}while(next_permutation(p.begin(),p.end()));
 A x{};auto rec=[&](auto&& self,int k)->void{if(k==ne){patterns.push_back(x);return;}for(int c=k?x[0]:0;c<6;c++){x[k]=c;int len=k+1;bool good=true;if(len==3||len==6||len==ne){for(auto &p:perms){bool inside=true;for(int i=0;i<len;i++)if(p[i]>=len){inside=false;break;}if(!inside)continue;for(int i=0;i<len;i++){if(x[p[i]]<x[i]){good=false;break;}if(x[p[i]]>x[i])break;}if(!good)break;}}if(good)self(self,k+1);}};rec(rec,0);
 }
 bool assign(const A& d,A& z,int k){if(k>=n)return true;assert(k<5);int s=7;for(int i=0;i<k;i++)s&=rows[d[es[i][k]]][z[i]];for(;s;s&=s-1){z[k]=__builtin_ctz(s);if(assign(d,z,k+1))return true;}return false;}
 bool sat(const A& d){int s=7;for(int i=0;i<ne;i++)s&=loops[d[i]];if(s)return true;A z{};return assign(d,z,0);}
 bool base(A& t,const A& dom,int k){if(k==nt)return true;for(int s=dom[k];s;s&=s-1){t[k]=__builtin_ctz(s);bool good=true;for(auto u:tet)if(u[3]==k&&!ok(t[u[0]],t[u[1]],t[u[2]],t[u[3]])){good=false;break;}if(good&&base(t,dom,k+1))return true;}return false;}
 bool factors(const A& d,A& a,A& b,A& t){A aa{},bb{},off{};int k=0;for(int i=0;i<ne;i++){aa[i]=pairs[d[i]][0];bb[i]=pairs[d[i]][1];if(aa[i]!=bb[i])off[k++]=i;}for(int o=0;o<(1<<max(0,k-1));o++){a=aa;b=bb;for(int j=1;j<k;j++)if(o>>(j-1)&1)swap(a[off[j]],b[off[j]]);A dom{};bool good=true;for(int i=0;i<nt;i++){auto [x,y,z]=tr[i];dom[i]=tm[a[x]][a[y]][a[z]]&tm[b[x]][b[y]][b[z]];if(!dom[i]){good=false;break;}}if(good&&base(t,dom,0))return true;}return false;}
 pair<bool,bool> run(bool sap,ostream& out){for(auto &d:patterns){bool diag=true;for(int i=0;i<ne;i++)if(pairs[d[i]][0]!=pairs[d[i]][1]){diag=false;break;}if(diag&&!sap)continue;if(sat(d))continue;A a{},b{},t{};if(!factors(d,a,b,t))continue;out<<mask<<'\t'<<n<<'\t'<<(diag?"SAP":"AP")<<'\t';for(int i=0;i<ne;i++)out<<a[i];out<<'\t';for(int i=0;i<ne;i++)out<<b[i];out<<'\t';for(int i=0;i<nt;i++)out<<t[i];out<<endl;sap=false;if(!diag)return {false,false};}return {true,sap};}
};
int main(){for(int a=0;a<3;a++)for(int b=a;b<3;b++){pairs.push_back({a,b});for(int c=b;c<3;c++)for(int d=c;d<3;d++)types.push_back({a,b,c,d});}for(int a=0;a<3;a++)for(int b=0;b<3;b++)for(int c=0;c<3;c++)for(int d=0;d<3;d++){array<int,4> t{a,b,c,d};sort(t.begin(),t.end());ids[a][b][c][d]=find(types.begin(),types.end(),t)-types.begin();}
 vector<vector<int>> maps;array<int,3> p{0,1,2};do{vector<int> v;for(auto t:types)v.push_back(ids[p[t[0]]][p[t[1]]][p[t[2]]][p[t[3]]]);maps.push_back(v);}while(next_permutation(p.begin(),p.end()));
 Test t2(2),t3(3),t4(4),t5(5);cout<<"patterns "<<t2.patterns.size()<<' '<<t3.patterns.size()<<' '<<t4.patterns.size()<<' '<<t5.patterns.size()<<endl;assert(t4.patterns.size()==2451&&t5.patterns.size()==533358);
 ofstream w("q3_witnesses.tsv"),r("q3_survivors.tsv");w<<"mask\tbase_size\tfailure\tlink_x_colex\tlink_y_colex\tbase_colex\n";r<<"mask\tSAP7\n";int total=0,bounded=0,free=0,ap5=0,sap5=0,rap=0,rsap=0,ap6=0,sap6=0,ap7=0,sap7=0;
 for(int m=0;m<32768;m++){bool canonical=true;for(auto &v:maps){int k=0;for(int i=0;i<15;i++)if(m>>i&1)k|=1<<v[i];if(k<m){canonical=false;break;}}if(!canonical)continue;total++;init(m);bool mono=false,fr=false;for(int a=0;a<3;a++){mono|=ok(a,a,a,a);bool f=true;for(int b=0;b<3;b++)for(int c=0;c<3;c++)f&=ok(a,a,b,c);fr|=f;}if(!mono){bounded++;continue;}if(fr){free++;continue;}auto [a2,s2]=t2.run(true,w);if(!a2)continue;auto [a3,s3]=t3.run(s2,w);if(!a3)continue;ap5++;sap5+=s3;if(!ramsey(false))continue;s3=s3&&ramsey(true);rap++;rsap+=s3;auto [a4,s4]=t4.run(s3,w);if(!a4)continue;ap6++;sap6+=s4;auto [a5,s5]=t5.run(s4,w);if(!a5)continue;ap7++;sap7+=s5;r<<m<<'\t'<<s5<<endl;}
 cout<<"orbits="<<total<<" bounded="<<bounded<<" constant="<<free<<" AP5="<<ap5<<" SAP5="<<sap5<<" RamseyAP="<<rap<<" RamseySAP="<<rsap<<" AP6="<<ap6<<" SAP6="<<sap6<<" AP7="<<ap7<<" SAP7="<<sap7<<endl; return 0;
}
