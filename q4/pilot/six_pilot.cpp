#include "structural_defs.hpp"
#include <fstream>
#include <string>
string dec(Mask m){if(!m)return "0";string s;while(m){s+=char('0'+m%10);m/=10;}reverse(s.begin(),s.end());return s;}
struct Six {
 using D=array<uint8_t,6>;
 Model& M; int q,n,full;vector<array<int,2>> pairs;vector<D> diagrams;int es[4][4]{};int tr[4][3]={{0,1,3},{0,2,4},{1,2,5},{3,4,5}};
 int rows[15][5],tm[5][5][5],loops[15];Mask mask;array<int,6> wa,wb;array<int,4> wt;
 Six(Model& m):M(m),q(m.q),full((1<<q)-1){for(int a=0;a<q;a++)for(int b=a;b<q;b++)pairs.push_back({a,b});n=pairs.size();int e=0;for(int a=0;a<4;a++)for(int b=a+1;b<4;b++)es[a][b]=es[b][a]=e++;
  vector<D> perms;array<int,4> p{0,1,2,3};do{D d;int i=0;for(int a=0;a<4;a++)for(int b=a+1;b<4;b++)d[i++]=es[p[a]][p[b]];perms.push_back(d);}while(next_permutation(p.begin(),p.end()));
  for(int a=0;a<n;a++)for(int b=a;b<n;b++)for(int c=b;c<n;c++)for(int d=b;d<n;d++)for(int f=a;f<n;f++)for(int g=a;g<n;g++){D x{(uint8_t)a,(uint8_t)b,(uint8_t)c,(uint8_t)d,(uint8_t)f,(uint8_t)g};bool canon=true;for(auto p:perms){for(int i=0;i<6;i++){if(x[p[i]]<x[i]){canon=false;break;}if(x[p[i]]>x[i])break;}if(!canon)break;}if(canon)diagrams.push_back(x);}
 }
 void init(Mask m){mask=m;for(int p=0;p<n;p++){loops[p]=0;for(int a=0;a<q;a++){rows[p][a]=0;for(int b=0;b<q;b++)if(M.has(m,M.id[pairs[p][0]][pairs[p][1]][a][b]))rows[p][a]|=1<<b;if(rows[p][a]>>a&1)loops[p]|=1<<a;}}
 for(int a=0;a<q;a++)for(int b=0;b<q;b++)for(int c=0;c<q;c++){tm[a][b][c]=0;for(int t=0;t<q;t++)if(M.has(m,M.id[a][b][c][t]))tm[a][b][c]|=1<<t;}}
 bool sat(D d){int l=full;for(int e:d)l&=loops[e];if(l)return true;for(int a=0;a<q;a++){int bs=rows[d[0]][a];while(bs){int b=__builtin_ctz(bs);bs&=bs-1;int cs=rows[d[1]][a]&rows[d[3]][b],ds=rows[d[2]][a]&rows[d[4]][b];if(!ds)continue;while(cs){int c=__builtin_ctz(cs);cs&=cs-1;if(rows[d[5]][c]&ds)return true;}}}return false;}
 bool tetra(int* m){for(int a=0;a<q;a++)if(m[0]>>a&1)for(int b=0;b<q;b++)if(m[1]>>b&1)for(int c=0;c<q;c++)if(m[2]>>c&1){int s=tm[a][b][c]&m[3];if(s){wt={a,b,c,__builtin_ctz(s)};return true;}}return false;}
 bool factors(D d){array<int,6> a,b;int off[6],k=0;for(int i=0;i<6;i++){a[i]=pairs[d[i]][0];b[i]=pairs[d[i]][1];if(a[i]!=b[i])off[k++]=i;}
 int total=1<<max(0,k-1);for(int o=0;o<total;o++){auto aa=a,bb=b;for(int j=1;j<k;j++)if(o>>(j-1)&1)swap(aa[off[j]],bb[off[j]]);int s[4];bool ok=true;for(int i=0;i<4;i++){auto e=tr[i];s[i]=tm[aa[e[0]]][aa[e[1]]][aa[e[2]]]&tm[bb[e[0]]][bb[e[1]]][bb[e[2]]];if(!s[i]){ok=false;break;}}if(ok&&tetra(s)){wa=aa;wb=bb;return true;}}return false;}
 pair<bool,bool> test(Mask m,bool sap,ofstream& out){init(m);bool ap=true;for(auto d:diagrams){bool diag=true;for(auto p:d)if(pairs[p][0]!=pairs[p][1]){diag=false;break;}if(diag&&!sap)continue;if(sat(d)||!factors(d))continue;out<<q<<'\t'<<dec(m)<<'\t'<<(diag?"SAP":"AP")<<'\t';for(int a:wa)out<<a;out<<'\t';for(int a:wb)out<<a;out<<'\t';for(int a:wt)out<<a;out<<'\n';sap=false;if(!diag){ap=false;break;}}
 return {ap,sap};}
};
int main(){mt19937_64 rng(20261210);ofstream wit("six_witnesses.tsv"),surv("six_survivors.tsv");wit<<"q\tallowed_mask_decimal\tfailure\tlink_x_01_02_03_12_13_23\tlink_y_01_02_03_12_13_23\tbase_012_013_023_123\n";surv<<"q\tallowed_mask_decimal\tSAP6_and_previous_filters\n";for(int q=2;q<=5;q++){auto t=chrono::steady_clock::now();Model M(q);Six S(M);uint64_t total=0,ap=0,sap=0,pre_sap=0;int samples=q<=3?(1<<M.N):20000, cap=samples;Mask full=(Mask(1)<<M.N)-1;for(int i=0;i<samples&&total<(uint64_t)cap;i++){Mask m=q<=3?Mask(i):((Mask(rng())<<64)|rng())&full;if(q<=3&&!M.canonical(m))continue;auto r=M.test(m);if(!r[0]||r[1]||!r[4]||!ramsey(M,m,false))continue;bool strong=r[5]&&ramsey(M,m,true);total++;pre_sap+=strong;auto [a,s]=S.test(m,strong,wit);ap+=a;sap+=s;if(a)surv<<q<<'\t'<<dec(m)<<'\t'<<s<<'\n';if(total%50==0){wit.flush();surv.flush();}}
 cout<<"q="<<q<<" unordered_pair_diagrams="<<S.diagrams.size()<<" tested="<<total<<" pre_SAP="<<pre_sap<<" AP6+previous="<<ap<<" SAP6+previous="<<sap<<" sec="<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<endl;
 }}
