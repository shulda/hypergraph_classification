// Reuse the audited one-point diagram enumerator; only bounded masks, AP only.
#define main unbounded_census_main
#include "q3.cpp"
#undef main
int main(){
 for(int a=0;a<3;a++)for(int b=a;b<3;b++){pairs.push_back({a,b});for(int c=b;c<3;c++)for(int d=c;d<3;d++)types.push_back({a,b,c,d});}
 for(int a=0;a<3;a++)for(int b=0;b<3;b++)for(int c=0;c<3;c++)for(int d=0;d<3;d++){array<int,4> t{a,b,c,d};sort(t.begin(),t.end());ids[a][b][c][d]=find(types.begin(),types.end(),t)-types.begin();}
 vector<vector<int>> maps;array<int,3> p{0,1,2};do{vector<int> v;for(auto t:types)v.push_back(ids[p[t[0]]][p[t[1]]][p[t[2]]][p[t[3]]]);maps.push_back(v);}while(next_permutation(p.begin(),p.end()));
 Test t2(2),t3(3),t4(4),t5(5);assert(t5.patterns.size()==533358);
 ofstream w("q3_bounded_witnesses.tsv"),r("q3_bounded_survivors.tsv");w<<"mask\tbase_size\tfailure\tlink_x_colex\tlink_y_colex\tbase_colex\n";r<<"mask\n";int total=0,ap4=0,ap5=0,ap6=0,ap7=0;
 for(int m=0;m<32768;m++){bool canonical=true;for(auto &v:maps){int k=0;for(int i=0;i<15;i++)if(m>>i&1)k|=1<<v[i];if(k<m){canonical=false;break;}}if(!canonical)continue;init(m);bool mono=false;for(int a=0;a<3;a++)mono|=ok(a,a,a,a);if(mono)continue;total++;if(!t2.run(false,w).first)continue;ap4++;if(!t3.run(false,w).first)continue;ap5++;if(!t4.run(false,w).first)continue;ap6++;if(!t5.run(false,w).first)continue;ap7++;r<<m<<endl;}
 cout<<"bounded="<<total<<" AP4="<<ap4<<" AP5="<<ap5<<" AP6="<<ap6<<" AP7="<<ap7<<endl;
}
