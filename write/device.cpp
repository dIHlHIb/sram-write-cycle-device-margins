// New storage enclosures. Compile with the published capacity/src headers
// and the params.inc made locally by the matching card reader.
#include "law.hpp"
#include <fstream>
#include <string>
#include <climits>
#include <cstdlib>
#include <iomanip>
using namespace std;
namespace {
B mv(int a, int b){return hull(B(a)/1000,B(b)/1000);}
B pad(B a){return a+sym(2e-12);}
using I=long long;
constexpr I scale=1000000;
I lower(B x){
    B z=x*double(scale);
    require(z.mag()<1e10,"export overflow");
    return I(floor(z.lo));
}
struct Terminal {
    B q,i;
    double slack=0;
    bool first=true;
    void add(B a,B b,B s){
        if(first){q=a;i=b;slack=s.lo;first=false;}
        else {q=hull(q,a);i=hull(i,b);slack=min(slack,s.lo);}
    }
    void add(const Terminal&t){
        require(!t.first,"empty terminal");
        add(t.q,t.i,t.slack);
    }
    void print(ostream&o)const{
        require(!first,"empty export");
        o<<' '<<lower(q)<<' '<<-lower(-q)<<' '<<lower(i)<<' '<<-lower(-i)<<' '<<lower(slack);
    }
};
struct Part {
    Terminal a,b;
    B dd;
    double ds=0, storage=1e5;
    void add(const Part& t,bool acc){
        if(acc){dd=a.first?t.dd:hull(dd,t.dd);ds=max(ds,t.ds);storage=min(storage,t.storage);}
        a.add(t.a);b.add(t.b);
    }
};
long splits=0;
Part box(int pol,Box x,bool acc,int depth=0){
    Part z;
    auto cover=[&](const Four&f,Box v,Point o){
        B main=full(f.core,v,o);
        auto put=[&](Terminal&t,int i,int j){
            auto&h=f.q[i];
            B s=h.p[i]-(j<0?0:h.p[j].mag());
            t.add(full(h,v,o),current(f,i,main),s);
        };
        if(acc){
            const J&d=f.q[0];const J&s=f.q[2];
            z.dd=z.a.first?d.p[0]:hull(z.dd,d.p[0]);
            z.ds=max(z.ds,d.p[2].mag());
            z.storage=min(z.storage,(s.p[2]-s.p[0].mag()).lo);
            put(z.a,2,-1);put(z.b,0,2);
        }
        else {put(z.a,0,1);put(z.b,1,0);}
    };
    try{
        pieces(pol,x,cover);
        require(!z.a.first,"missing branch");
        if(depth<5)require(z.a.slack>-.05&&(acc||z.b.slack>-.05),"refine slope");
        if(acc&&depth<10)require(z.storage>.05&&z.b.slack>.05,"coupled slopes");
        return z;
    }catch(const runtime_error&e){
        if(depth>=15){
            cerr<<"unsupported "<<pol<<" "<<x[0].mid()<<" "<<x[1].mid()<<" "<<x[2].mid()<<" "<<e.what()<<"\n";
            throw;
        }
        int k=0;
        for(int i:{1,2})if(width(x[i])>width(x[k]))k=i;
        Box y=x;y[k].lo=x[k].hi=x[k].mid();++splits;
        Part t=box(pol,x,acc,depth+1);t.add(box(pol,y,acc,depth+1),acc);
        return t;
    }
}
int number(const char*s){
    size_t n=0;int v=stoi(s,&n);
    require(n==string(s).size()&&abs(double(v))<=3000,"bad argument");return v;
}
}
int main(int argc,char**argv){
    try{
        require(argc==9||argc==12,"device n|p|a output start stop step gateLo gateHi gateStep [drainLo drainHi drainStep]");
        string mode=argv[1];bool acc=mode=="a";
        require((acc&&argc==12)||((mode=="n"||mode=="p")&&argc==9),"mode");
        int l=number(argv[3]),r=number(argv[4]),m=number(argv[5]);
        int gl=number(argv[6]),gr=number(argv[7]),gm=number(argv[8]);
        int dl=0,dr=0,dm=1;
        if(acc){dl=number(argv[9]);dr=number(argv[10]);dm=number(argv[11]);}
        require(m>0&&gm>0&&dm>0&&l<r&&gl<gr&&dl<=dr,"empty range");
        ofstream out(argv[2]);
        out.exceptions(ios::badbit|ios::failbit);
        double minA=1e5,minB=1e5,wq=0,wf=0;
        int count=0;
        for(int i=l;i<r;i+=m){
            B v=pad(mv(i,min(r,i+m)));
            for(int g=gl;g<gr;){
                // More resolution in the plateau bands of the two driven ports.
                bool flat=acc&&dr>dl&&gr==1030&&g>=950;
                int dg=flat?min(gm,5):gm,dd=flat?min(dm,5):dm;
                B gate=mv(g,min(gr,g+dg));
                Part p;
                if(!acc)p=box(mode=="p",{v,pad(gate),0},false);
                else for(int d=dl;;d+=dd){
                    p.add(box(0,{mv(d,min(d+dd,dr)),gate,v},true),true);
                    if(d+dd>=dr)break;
                }
                out<<mode<<' '<<i<<' '<<min(r,i+m)<<' '<<g<<' '<<min(gr,g+dg)<<' '<<dl<<' '<<dr;
                p.a.print(out);
                p.b.print(out);
                if(acc)out<<' '<<lower(p.dd)<<' '<<-lower(-p.dd)<<' '<<-lower(-p.ds)<<' '<<lower(p.storage);
                out<<'\n';
                minA=min(minA,p.a.slack);if(!acc)minB=min(minB,p.b.slack);
                wq=max(wq,width(p.a.q));wf=max(wf,width(p.a.i));count++;g+=dg;
            }
        }
        out.close();
        cout<<mode<<" rows "<<count<<" evaluations "<<calls<<" splits "<<splits
            <<" slack "<<minA<<" "<<(acc?0:minB)<<" widest "<<wq<<" "<<wf<<"\n";
        return 0;
    }catch(const exception&e){cerr<<"FAIL "<<e.what()<<"\n";return 1;}
}
