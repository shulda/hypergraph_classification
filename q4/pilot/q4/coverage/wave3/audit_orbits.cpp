// Independent 7-bit-chunk permutation tables, canonicality and orbit mass.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;using U=uint64_t;
int main(int argc,char**argv){assert(argc==2);vector<array<int,4>>ts;for(int a=0;a<4;a++)for(int b=a;b<4;b++)for(int c=b;c<4;c++)for(int d=c;d<4;d++)ts.push_back({a,b,c,d});vector<array<array<U,128>,5>> lut;array<int,4>p{0,1,2,3};do{array<array<U,128>,5>L{};for(int j=0;j<5;j++)for(int k=0;k<128;k++)for(int i=0;i<7;i++)if(k>>i&1){auto t=ts[7*j+i];for(int&x:t)x=p[x];sort(t.begin(),t.end());L[j][k]|=U(1)<<(find(ts.begin(),ts.end(),t)-ts.begin());}lut.push_back(L);}while(next_permutation(p.begin(),p.end()));ifstream in(argv[1],ios::binary);assert(in);U m,previous=0,count=0,mass=0,bounded=0,bmass=0;const U mono=(U(1)<<0)|(U(1)<<20)|(U(1)<<30)|(U(1)<<34);auto start=chrono::steady_clock::now();while(in.read(reinterpret_cast<char*>(&m),8)){assert(!(m>>35)&&(!count||previous<m));previous=m;int stab=0;for(auto&L:lut){U t=L[0][m&127]|L[1][(m>>7)&127]|L[2][(m>>14)&127]|L[3][(m>>21)&127]|L[4][m>>28];assert(t>=m);stab+=t==m;}assert(stab&&24%stab==0);count++;mass+=24/stab;if(!(m&mono)){bounded++;bmass+=24/stab;}}assert(in.eof()&&!in.gcount());cout<<"PASS canonical orbits "<<count<<" labelled mass "<<mass<<" bounded orbits "<<bounded<<" bounded labelled mass "<<bmass<<" sec "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<'\n';}
