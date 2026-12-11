// Compile the exact AP obstruction predicate from explicit finite diagrams.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <vector>
using namespace std;using U=uint64_t;
int main(int argc,char**argv){assert(argc==3);vector<array<int,4>> T;int id[4][4][4][4];for(int a=0;a<4;a++)for(int b=a;b<4;b++)for(int c=b;c<4;c++)for(int d=c;d<4;d++)T.push_back({a,b,c,d});assert(T.size()==35);for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int d=0;d<4;d++){array<int,4> v{a,b,c,d};sort(v.begin(),v.end());id[a][b][c][d]=find(T.begin(),T.end(),v)-T.begin();}
 vector<array<int,35>> perms;array<int,4> p{0,1,2,3};do{array<int,35> v;for(int i=0;i<35;i++){auto[a,b,c,d]=T[i];v[i]=id[p[a]][p[b]][p[c]][p[d]];}perms.push_back(v);}while(next_permutation(p.begin(),p.end()));auto image=[&](U x,int j){U y=0;for(;x;x&=x-1)y|=U(1)<<perms[j][__builtin_ctzll(x)];return y;};
 auto bit=[&](int a,int b,int c,int d){assert(min({a,b,c,d})>=0&&max({a,b,c,d})<4);return U(1)<<id[a][b][c][d];};
 ifstream in(argv[1]);ofstream out(argv[2]);assert(in&&out);int j,n;U mask;map<pair<U,vector<U>>,pair<int,int>> rules;unsigned ns=0;size_t maxterms=0;
 while(in>>j>>mask>>n){assert(j==int(ns++)&&n>=2&&n<=8&&!(mask>>35));int E[8][8]{},B[8][8][8]{};int ne=0,nt=0;for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)E[a][b]=ne++;for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)for(int c=b+1;c<n;c++)B[a][b][c]=nt++;vector<int>a(ne),b(ne),t(nt);for(auto* v:{&a,&b,&t})for(int& x:*v)assert(bool(in>>x)&&x>=0&&x<4);assert(a!=b);
  U F=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)for(int k=j+1;k<n;k++){int c=t[B[i][j][k]],x=E[i][j],y=E[i][k],z=E[j][k];F|=bit(c,a[x],a[y],a[z])|bit(c,b[x],b[y],b[z]);for(int l=k+1;l<n;l++)F|=bit(c,t[B[i][j][l]],t[B[i][k][l]],t[B[j][k][l]]);}assert((F&mask)==F);
  vector<array<array<U,4>,4>> rel(ne);for(int i=0;i<ne;i++)for(int u=0;u<4;u++)for(int v=0;v<4;v++)rel[i][u][v]=bit(a[i],b[i],u,v);vector<U>M;M.reserve(1u<<(2*n));for(unsigned z=0;z<(1u<<(2*n));z++){U w=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)w|=rel[E[i][j]][(z>>(2*i))&3][(z>>(2*j))&3];assert(w&~mask);M.push_back(w&~F);}sort(M.begin(),M.end(),[](U x,U y){int a=__builtin_popcountll(x),b=__builtin_popcountll(y);return a!=b?a<b:x<y;});M.erase(unique(M.begin(),M.end()),M.end());vector<U> terms;for(U x:M)if(none_of(terms.begin(),terms.end(),[&](U y){return (x&y)==y;}))terms.push_back(x);assert(!terms.empty()&&terms[0]);maxterms=max(maxterms,terms.size());
  for(int p=0;p<24;p++){vector<U> tt;for(U x:terms)tt.push_back(image(x,p));sort(tt.begin(),tt.end(),[](U x,U y){int a=__builtin_popcountll(x),b=__builtin_popcountll(y);return a!=b?a<b:x<y;});rules.emplace(make_pair(image(F,p),tt),make_pair(j,p));}
 }
 vector<pair<pair<U,vector<U>>,pair<int,int>>> sorted(rules.begin(),rules.end());sort(sorted.begin(),sorted.end(),[](auto&x,auto&y){return make_pair(__builtin_popcountll(x.first.first),x.first)<make_pair(__builtin_popcountll(y.first.first),y.first);});for(auto& [key,ref]:sorted){auto& [F,M]=key;out<<ref.first<<' '<<ref.second<<' '<<F<<' '<<M.size();for(U t:M)out<<' '<<t;out<<'\n';}assert(out);cerr<<"sources "<<ns<<" distinct labelled rules "<<rules.size()<<" maxterms "<<maxterms<<'\n';
}
