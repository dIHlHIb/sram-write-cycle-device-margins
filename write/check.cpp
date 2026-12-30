// Integer replay for a differential write. Units per V, mA, fC, fF are
// 1000, 10^6, 10^6, 10^6 respectively. No floating point below.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>
using namespace std;
using Z=int64_t;
void check(bool p,const char*s){if(!p)throw runtime_error(s);}
constexpr Z margin=50;
Z A=50000,rate=5000;
struct Range {
    Z l=0,h=0;
    Range operator+(Range b)const{return {l+b.l,h+b.h};}
    Range operator*(Z p)const{return {p*(p<0?h:l),p*(p<0?l:h)};}
    void add(Range b){l=min(l,b.l);h=max(h,b.h);}
};
struct Node {
    Range q,f;
    Z slack=0;
    Node operator+(Node b)const{return {q+b.q,f+b.f,slack+b.slack};}
    void read(istream&in,int pol){
        Range i;
        in>>q.l>>q.h>>i.l>>i.h>>slack;
        for(Z z:{q.l,q.h,i.l,i.h,slack})check(-1000000000<=z&&z<=1000000000,"table magnitude");
        check(bool(in)&&q.l<=q.h&&i.l<=i.h,"table row");
        // In the table i is current into the device. Convert polarity
        // first, then take current into the node. Diagonals keep sign.
        q=q*pol; f=i*(-pol);
    }
    void add(Node b){q.add(b.q);f.add(b.f);slack=min(slack,b.slack);}
};
struct Device {
    Node d,g;
    Z ddLo=0,ddHi=0,ds=0,storage=0;
    void add(const Device&b){
        d.add(b.d);g.add(b.g);
        ddLo=min(ddLo,b.ddLo);ddHi=max(ddHi,b.ddHi);
        ds=max(ds,b.ds);storage=min(storage,b.storage);
    }
};
struct Band {int a,b;Device t;};
struct Table {
    map<int,vector<Band>> data;
    Table(string path,char type,int lo,int hi,int m,int gl,int gr,int dl=0,int dr=0){
        ifstream in(path);check(bool(in),"missing table");
        for(int v=lo;v<hi;v+=m){
            int last=gl;
            while(last<gr){
                int i,j,l,r,d,e;char k;
                in>>k>>i>>j>>l>>r>>d>>e;
                check(bool(in)&&k==type&&i==v&&j==v+m&&l==last&&r>l&&r<=gr&&d==dl&&e==dr,"coverage");
                Band b{l,r,{}};
                int pol=k=='p'?-1:1;
                b.t.d.read(in,pol);b.t.g.read(in,pol);
                if(k=='a'){
                    in>>b.t.ddLo>>b.t.ddHi>>b.t.ds>>b.t.storage;
                    check(in&&b.t.ddHi>=b.t.ddLo&&b.t.ds>=0,"port slopes");
                    for(Z z:{b.t.ddLo,b.t.ddHi,b.t.ds,b.t.storage})
                        check(-1000000000<=z&&z<=1000000000,"port magnitude");
                }
                data[i].push_back(b);last=r;
            }
        }
        in>>ws;check(in.eof(),"trailing table data");
    }
    Device get(int v,int a,int b)const{
        check(a<b,"empty request");
        Device t{};
        int end=a;
        for(auto& p:data.at(v)){
            if(p.a>=b)break;
            if(p.b<=a)continue;
            check(p.a<=end,"gap");
            if(end==a)t=p.t;else t.add(p.t);
            end=p.b;
        }
        check(end>=b,"incomplete gate cover");
        return t;
    }
};
struct R {int h,l,gate;Range q,s,f,g;}; // H and L voltages, Q_H,Q_L,F_H,F_L
using Records=vector<R>;
struct Grid {
    int lo,hi,m;
    string path;
    Table n,p;
    vector<pair<Node,Node>> base;
    Z slack=1000000000;
    Z coupled=1000000000,drain=1000000000;
    Grid(string directory,int top,int step,bool fix):
        lo(1000-top),hi(top),m(step),path(directory+"/"),
        n(path+"n",'n',lo,hi,m,lo-30,hi+30),p(path+"p",'p',lo,hi,m,lo-30,hi+30){
        check(hi>1050&&hi<=1600&&m>0&&m<=50&&(hi-lo)%m==0,"chart");
        for(int h=lo;h<hi;h+=m)for(int l=lo;l<hi;l+=m){
            Node z[2];
            for(int a:{0,1}){
                int x=a?l:h,y=a?h:l;
                // 0.2 fF extra shunt. The optional fixed offsets are physical.
                z[a]=z[a]+Node{{200*x,200*(x+m)}, {},200000};
                int u=fix?(a?30:-30):-30, v=fix?u:30;
                Device dn=n.get(x,y+u,y+m+v),dp=p.get(1000-x-m,1000-y-m-v,1000-y-u);
                z[a]=z[a]+dn.d+dp.d;
                z[1-a]=z[1-a]+dn.g+dp.g;
            }
            base.push_back({z[0],z[1]});
        }
    }
    void add(Records& a,const Table& x,const Table& y,int gate,int g0,int g1){
        map<int,Device> u,v;
        for(int h=lo;h<hi;h+=m){u[h]=x.get(h,g0,g1);v[h]=y.get(h,g0,g1);}
        size_t i=0;
        for(int h=lo;h<hi;h+=m)for(int l=lo;l<hi;l+=m){
            auto t=base.at(i++);
            auto& H=u.at(h);auto& L=v.at(l);
            Node b=t.first+H.d,c=t.second+L.d;
            coupled=min(coupled,min(t.first.slack+H.storage,t.second.slack+L.storage));
            drain=min(drain,min(H.g.slack,L.g.slack));
            slack=min(slack,min(b.slack,c.slack));
            a.push_back({h,l,gate,b.q,c.q,b.f,c.f});
        }
        check(i==base.size()&&slack>0,"diagonal slack");
    }
};
// Adjacent directions are exchanged by swapping H,L. All are normalized
// by |a|+|b|. For the ledger round the normalized charge endpoints
// outwards to integers too. Compare floor(lo) > k+A by lo >= k+A+1,
// and ceil(hi) < h by hi <= h-1. This matches the Lean Tile type.
struct P {
    Z a,b;
    Z norm()const{return abs(a)+abs(b);}
    Range q(const R& t)const{return t.q*a+t.s*b;}
    Z flow(const R& t)const{return (t.f*a+t.g*b).h;}
};
constexpr P dir[]={{1,0},{0,1},{-1,0},{0,-1},{1,1},{1,1},{-1,-1},{-1,-1},
    {-1,1},{1,-1},{-2,3},{3,-2},{10,3},{3,10},{-10,-3},{-3,-10},
    {2,1},{1,2},{-2,-1},{-1,-2},{-1,3},{3,-1},{-3,1},{1,-3}};
constexpr int N=sizeof(dir)/sizeof(P);
using K=array<Z,N>;
Z ceilq(Z a,Z b){return a/b+(a%b>0?1:0);}
using Set=vector<const R*>;
Set all(const Records&a){Set u;u.reserve(a.size());for(auto&t:a)u.push_back(&t);return u;}
bool kept(const R&t,const K&k){
    for(int i=0;i<N;i++)if(dir[i].q(t).l>=(k[i]+A+1)*dir[i].norm())return false;
    return true;
}
void filter(Set& u,const K&k){
    size_t n=0;for(auto t:u)if(kept(*t,k))u[n++]=t;
    check(n>0,"empty layer");u.resize(n);
}
void join(K&k,const K&b){for(int i=0;i<N;i++)k[i]=max(k[i],b[i]);}
void symm(K&k){for(int i=0;i<N;i+=2)k[i]=k[i+1]=max(k[i],k[i+1]);}
K blank(Z v){K k;k.fill(v);return k;}
Set start(const Records&a,int m){
    Set u;for(auto&t:a)if(t.gate==-1&&t.h>=1000-m&&t.h<=1000&&t.l>=-m&&t.l<=0)u.push_back(&t);
    check(!u.empty(),"empty start");return u;
}
K initial(const Set&u){
    K k=blank(-100000000);
    for(auto t:u)for(int i=0;i<N;i++)k[i]=max(k[i],ceilq(dir[i].q(*t).h,dir[i].norm())+1);
    return k;
}
// If a tile can see the face it needs a drift test. Otherwise it just
// needs a level strictly beyond its support. The smaller option suffices.
K propose(const Set&u,const K&k,bool move){
    K y=blank(-100000000);
    for(auto t:u)for(int i=0;i<N;i++){
        P p=dir[i];
        Z n=p.norm(),v=ceilq(p.flow(*t),n)+rate+margin;
        if(!move&&v<=0)continue;
        Z z=ceilq(p.q(*t).h,n)+1;
        y[i]=max(y[i],move?min(z,k[i]+v):z);
    }
    return y;
}
K guard(const Records&a,K k){
    symm(k);
    K seed=k;k=blank(100000000);
    Set u=all(a);
    for(int i=0;i<64;i++){
        filter(u,k);
        K y=propose(u,k,false);symm(y);
        join(y,seed);if(y==k)return k;k=y;
    }
    throw runtime_error("guard search");
}
K retain(const Records&a,K k){
    Set u;
    for(int i=0;i<64;i++){
        u=all(a);filter(u,k);
        K y=propose(u,k,false);join(y,k);if(y==k)return k;k=y;
    }
    throw runtime_error("memory search");
}
K contract(const Records&a,K k,int count,vector<K>&path){
    Set u=all(a);path.push_back(k);
    for(int j=0;j<count;j++){
        filter(u,k);
        K y=propose(u,k,true);check(y!=blank(-100000000),"empty proposal");
        for(int i=0;i<N;i++)check(y[i]<=k[i],"failed contraction");
        k=y;path.push_back(k);
    }
    return k;
}
struct Ext {
    int x=5000,y=-5000,s=5000,t=-5000;
    void add(const R&r,int m){x=min(x,r.h);y=max(y,r.h+m);s=min(s,r.l);t=max(t,r.l+m);}
};
void output(ostream&o,const K&k){for(Z v:k)o<<' '<<v;o<<'\n';}
K input(istream&i){
    K k;
    for(Z &v:k)check(bool(i>>v)&&v>=-100000000&&v<=100000000,"level");
    return k;
}
struct Witness {
    K g,m;
    vector<K> levels;
    void save(string file)const{
        ofstream out(file);output(out,g);output(out,m);
        for(auto k:levels)output(out,k);
        out.close();check(bool(out),"level output");
    }
    void load(string file,int count){
        ifstream in(file);g=input(in);m=input(in);
        for(int i=0;i<=count;i++)levels.push_back(input(in));
        in>>ws;check(in.eof(),"trailing levels");
    }
};
struct Audit {
    Grid&grid;
    ostream& log;
    void layer(string name,const Records&a,const K&k,const K&h,bool stable){
        for(int i=0;i<N;i++)check(h[i]<=k[i],"ordering");
        Ext e;K maxf=blank(-100000000),num=blank(0);
        Z records=0,contacts=0;
        for(const R&t:a){
            if(!kept(t,k))continue;
            e.add(t,grid.m);++records;
            for(int i=0;i<N;i++){
                P p=dir[i];Z n=p.norm();
                if(p.q(t).h<=(h[i]-1)*n)continue;
                Z flow=p.flow(t);
                if(flow+(k[i]-h[i]+rate+margin)*n>0){
                    cerr<<"drift failure "<<name<<' '<<i<<" H L WL "<<t.h<<' '<<t.l<<' '<<t.gate<<" flow "<<flow<<'/'<<n<<'\n';
                    throw runtime_error("contact");
                }
                maxf[i]=max(maxf[i],ceilq(flow,n));
                ++num[i];++contacts;
            }
        }
        check(records>0,"empty");
        cout<<name<<" kept "<<records<<" contacts "<<contacts<<" H "<<e.x<<' '<<e.y<<" L "<<e.s<<' '<<e.t<<'\n';
        check(e.x>grid.lo&&e.y<grid.hi&&e.s>grid.lo&&e.t<grid.hi,"boundary");
        if(stable)check(e.x>500&&e.t<500,"memory");
        log<<name<<' '<<records<<' '<<e.x<<' '<<e.y<<' '<<e.s<<' '<<e.t;
        for(int i=0;i<N;i++)log<<' '<<num[i]<<' '<<maxf[i];
        log<<'\n';
    }
    void early(const Records&a,const Set&u,const K&g) {
        // To have H >= .5 and L <= .5, even briefly, D=(Q_H-Q_L)/2-Apair
        // must rise. Sum the time to traverse disjoint charge intervals.
        const P p{1,-1};
        Z begin=-100000000,finish=100000000;
        for(auto t:u)begin=max(begin,ceilq(-p.q(*t).l,2));
        Set rec=all(a);filter(rec,g);
        for(auto t:rec)if(t->h+grid.m>=500&&t->l<=500)
            finish=min(finish,-ceilq(-p.q(*t).l,2)-A);
        log<<"early "<<begin<<' '<<finish<<'\n';
        check(-3500000<begin&&begin<finish&&finish<1000000,"early endpoints");
        Z fs=0;
        for(Z x=begin;x<finish;x+=50000){
            Z y=min(x+50000,finish),cap=1;
            for(auto t:rec){
                auto q=p.q(*t);
                if(q.l<=2*(y+A)&&q.h>=2*x)
                    cap=max(cap,ceilq(p.flow(*t),2)+rate);
            }
            log<<"band "<<x<<' '<<y<<' '<<cap<<'\n';
            fs+=(y-x)*1000/cap;
        }
        cout<<"first joint half-supply arrival needs at least "<<fs<<" fs\n";
    }
    void run(const Records&a,const Records&b,const Set&u,const Witness&w){
        for(int i=0;i<N;i++){
            check(w.g[i]==w.g[i^1],"asymmetric");
            check(w.m[i]<=w.g[i],"reuse");
            for(auto t:u)check(dir[i].q(*t).h<w.m[i]*dir[i].norm(),"initial");
            check(w.levels.front()[i]==w.g[i]&&w.levels.back()[i]<=w.m[i],"transfer");
        }
        layer("free",a,w.g,w.g,false);
        layer("stored",a,w.m,w.m,true);
        for(int j=0;j+1<(int)w.levels.size();j++)
            layer(to_string(j),b,w.levels[j],w.levels[j+1],false);
        layer("end",b,w.levels.back(),w.levels.back(),true);
        early(a,u,w.g);
    }
};
int arg(char*s){
    size_t n=0;int v=stoi(s,&n);
    check(n==string(s).size()&&0<=v&&v<=3000,"bad argument");return v;
}
void trap(char**argv,int top,int step,int voltage){
    check(voltage>=100&&voltage<700,"trap voltage");
    // One allowed input, no disturbance. H now names the old high.
    A=0;rate=0;
    Grid x(argv[2],top,step,true);
    Table low(x.path+"weak",'a',x.lo,x.hi,step,-30,950,voltage,voltage);
    Table high(x.path+"one",'a',x.lo,x.hi,step,-30,950,1000,1000);
    Table o(x.path+"off",'a',x.lo,x.hi,step,-30,30,0,1100);
    Records a;
    a.reserve(x.base.size()*50);
    x.add(a,o,o,-1,-30,30);
    for(int i=0;i<980;i+=20)x.add(a,low,high,i,i-30,i-10);
    cout<<"trap_slack "<<x.slack<<" records "<<a.size()<<'\n';
    auto u=start(a,step);
    K m;
    if(string(argv[1])=="trap-search"){
        m=retain(a,initial(u));
        ofstream out(argv[7]);output(out,m);
        out.close();check(bool(out),"level file");
    }else{
        ifstream in(argv[7]);m=input(in);in>>ws;check(in.eof(),"trailing levels");
    }
    for(auto t:u)for(int i=0;i<N;i++)check(dir[i].q(*t).h<m[i]*dir[i].norm(),"initial trap");
    ofstream log(argv[8]);
    log<<x.slack<<' '<<x.lo<<' '<<x.hi<<' '<<step<<' '<<voltage<<" 0\n";
    Audit{x,log}.layer("trap",a,m,m,true);
    log.close();check(bool(log),"trap ledger");
    cout<<"PASS\n";
}
#ifndef PORTS_ONLY
int main(int argc,char**argv){
    try{
        check(argc==9,"check search|replay dir top step low duration levels ledger");
        int top=arg(argv[3]),step=arg(argv[4]),low=arg(argv[5]),duration=arg(argv[6]);
        check(step>0&&step<=50&&top>=1100&&top<=1600&&1000%step==0&&top%step==0,"arguments");
        if(string(argv[1])=="trap-search"||string(argv[1])=="trap"){
            check(!duration,"static trap");trap(argv,top,step,low);return 0;
        }
        check(low<=300&&duration>0,"write input");
        Grid x(argv[2],top,step,false);
        Table h(x.path+"high",'a',x.lo,x.hi,step,-30,1030,950,1050);
        Table l(x.path+"low",'a',x.lo,x.hi,step,-30,1030,0,low);
        Table o(x.path+"off",'a',x.lo,x.hi,step,-30,30,0,1100);
        Records a,b;
        a.reserve(x.base.size()*26);
        x.add(a,o,o,-1,-30,30);
        for(int i=0;i<1000;i+=40)x.add(a,h,l,i,i-30,i+70);
        x.add(b,h,l,980,950,1030);
        cout<<"storage_slack "<<x.slack<<" free "<<a.size()<<" plateau "<<b.size()<<'\n';
        auto u=start(a,step);
        Witness w;
        if(string(argv[1])=="search"){
            K seed=initial(u);
            w.g=guard(a,seed);
            K y=contract(b,w.g,duration,w.levels);
            join(y,seed);w.m=retain(a,y);w.save(argv[7]);
        }else{
            check(string(argv[1])=="replay","mode");w.load(argv[7],duration);
        }
        ofstream log(argv[8]);log<<x.slack<<' '<<x.lo<<' '<<x.hi<<' '<<step<<' '<<low<<' '<<duration<<'\n';
        Audit{x,log}.run(a,b,u,w);
        log.close();check(bool(log),"ledger");
        cout<<"PASS\n";return 0;
    }catch(const exception&e){cerr<<"FAIL "<<e.what()<<"\n";return 1;}
}
#endif
