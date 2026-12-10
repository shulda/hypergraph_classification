// Independent scalar audit: every nonzero reason is an actual exact obstruction.
// This also partitions the original sorted pool with no duplicates or losses.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;using U=uint64_t;
template<class T> vector<T> read(const char*path){ifstream f(path,ios::binary|ios::ate);assert(f&&f.tellg()%sizeof(T)==0);vector<T>v(f.tellg()/sizeof(T));f.seekg(0);f.read(reinterpret_cast<char*>(v.data()),sizeof(T)*v.size());assert(f);return v;}
struct R{U F;vector<U> terms;};
int main(int argc,char**argv){assert(argc==5);auto xs=read<U>(argv[1]);auto reason=read<uint32_t>(argv[3]);assert(xs.size()==reason.size()&&adjacent_find(xs.begin(),xs.end(),greater_equal<U>())==xs.end());ifstream in(argv[2]);unsigned s,p,k;U F;vector<R>rules;while(in>>s>>p>>F>>k){R r{F,vector<U>(k)};for(auto&t:r.terms)assert(bool(in>>t));rules.push_back(move(r));}assert(in.eof()&&!rules.empty());vector<U>left;vector<unsigned>hits(rules.size());U neg=0,bneg=0,bopen=0;const U mono=(U(1)<<0)|(U(1)<<20)|(U(1)<<30)|(U(1)<<34);for(size_t i=0;i<xs.size();i++){U m=xs[i];assert(!(m>>35));if(!reason[i]){left.push_back(m);bopen+=!(m&mono);continue;}assert(reason[i]<=rules.size());auto&r=rules[reason[i]-1];assert((m&r.F)==r.F);for(U t:r.terms)assert((m&t)!=t);hits[reason[i]-1]++;neg++;bneg+=!(m&mono);}assert(neg+left.size()==xs.size());ofstream out(argv[4],ios::binary);assert(out);out.write(reinterpret_cast<const char*>(left.data()),left.size()*8);out.close();assert(out);cout<<"PASS pool "<<xs.size()<<" excluded "<<neg<<" bounded_excluded "<<bneg<<" unbounded_excluded "<<neg-bneg<<" remaining "<<left.size()<<" bounded_remaining "<<bopen<<" unbounded_remaining "<<left.size()-bopen<<" used_rules "<<count_if(hits.begin(),hits.end(),[](auto n){return n>0;})<<'\n';}
