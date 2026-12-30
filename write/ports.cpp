// Optional one-write realization with a finite driver. The voltage theorem
// and weak-drive counterexample use only check.cpp.
#define PORTS_ONLY
#include "check.cpp"

Device port(const Table&t,int lo,int hi,int m,int gmin,int gmax){
    check(lo<hi,"empty port");
    Device v=t.get(lo,gmin,gmax);
    for(int x=lo+m;x<hi;x+=m)v.add(t.get(x,gmin,gmax));
    return v;
}
void report(ostream& o,const char*label,const Device&v){
    o<<label<<' '<<v.g.q.l<<' '<<v.g.q.h<<' '<<-v.g.f.h<<' '<<-v.g.f.l
     <<' '<<v.ddLo<<' '<<v.ddHi<<' '<<v.ds<<' '<<v.g.slack<<'\n';
}
int main(int argc,char**argv){
    try{
        check(argc==9,"ports search|replay dir top step low write.levels idle.levels port.ledger");
        int top=arg(argv[3]),step=arg(argv[4]),low=arg(argv[5]);
        check(step>0&&step<=50&&1000%step==0&&top%step==0&&top>=1100&&top<=1600&&low<=300,"chart");
        Grid x(argv[2],top,step,false);
        Table h(x.path+"high",'a',x.lo,x.hi,step,-30,1030,950,1050);
        Table l(x.path+"low",'a',x.lo,x.hi,step,-30,1030,0,low);
        Table o(x.path+"off",'a',x.lo,x.hi,step,-30,30,0,1100);
        Records idle,drive;
        x.add(idle,o,o,-1,-30,30);
        for(int i=0;i<1000;i+=40)x.add(drive,h,l,i,i-30,i+70);
        auto u=start(idle,step);
        K r;
        if(string(argv[1])=="search"){
            r=retain(idle,initial(u));
            ofstream out(argv[7]);output(out,r);
            out.close();check(bool(out),"idle level output");
        }else{
            check(string(argv[1])=="replay","mode");
            ifstream in(argv[7]);r=input(in);in>>ws;check(in.eof(),"idle levels");
        }
        for(auto t:u)for(int i=0;i<N;i++)check(dir[i].q(*t).h<r[i]*dir[i].norm(),"initial idle");
        ifstream main(argv[6]);K g=input(main);
        Ext e,allV;
        for(auto&t:idle){
            if(kept(t,r))e.add(t,step);
            if(kept(t,g))allV.add(t,step);
        }
        for(auto&t:drive)if(kept(t,g))allV.add(t,step);
        int mn=min(allV.x,allV.s),mx=max(allV.y,allV.t);
        ofstream log(argv[8]);
        log<<"chart "<<top<<' '<<step<<' '<<low<<' '<<x.coupled<<' '<<x.drain<<' '<<mn<<' '<<mx<<'\n';
        Audit{x,log}.layer("idle",idle,r,r,true);
        report(log,"idleH",port(o,e.x,e.y,step,-30,30));
        report(log,"idleL",port(o,e.s,e.t,step,-30,30));
        report(log,"free",port(o,mn,mx,step,-30,30));
        // At WL=0 during setup, use either side of the full G source hull.
        // On the edges, respect the jointly feasible source and gate cells.
        Device highGuard=port(h,mn,mx,step,-30,30),lowGuard=port(l,mn,mx,step,-30,30);
        for(auto&t:drive)if(kept(t,g)){
            highGuard.add(h.get(t.h,t.gate-30,t.gate+70));
            lowGuard.add(l.get(t.l,t.gate-30,t.gate+70));
        }
        report(log,"high",highGuard);
        report(log,"low",lowGuard);
        log.close();check(bool(log),"port output");
        return 0;
    }catch(const exception&e){cerr<<"FAIL "<<e.what()<<"\n";return 1;}
}
