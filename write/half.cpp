// Both targets at 1 V on an unaddressed column, one active word line.
// Reuse the 55-step return after checking the transfer into M.
#define PORTS_ONLY
#include "check.cpp"
int main(int argc,char**argv){
    try{
        check(argc==5,"half dir write.levels idle.levels half.ledger");
        Grid x(argv[1],1440,10,false);
        Table h(x.path+"high",'a',x.lo,x.hi,x.m,-30,1030,950,1050);
        Table o(x.path+"off",'a',x.lo,x.hi,x.m,-30,30,0,1100);
        Records a,idle;
        a.reserve(x.base.size()*26);
        // Even when the word is off, both drains are in the high band.
        x.add(a,h,h,-1,-30,30);
        for(int i=0;i<1000;i+=40)x.add(a,h,h,i,i-30,i+70);
        x.add(idle,o,o,-1,-30,30);
        ifstream w(argv[2]),r(argv[3]);
        (void)input(w);
        K m=input(w),ready=input(r),k=retain(a,ready);
        ofstream log(argv[4]);
        log<<"half "<<x.coupled<<' '<<x.drain<<'\n';
        check(x.coupled>0&&90000000+64*x.drain>0,"coupled diagonal");
        Ext e;
        for(auto&t:a)if(kept(t,k))e.add(t,x.m);
        int lo=min(e.x,e.s),hi=max(e.y,e.t);
        check(lo<hi,"half source");
        Device p=h.get(lo,-30,1030);
        for(int z=lo+x.m;z<hi;z+=x.m)p.add(h.get(z,-30,1030));
        log<<"drain "<<p.g.q.l<<' '<<p.g.q.h<<' '<<-p.g.f.h<<' '<<-p.g.f.l<<'\n';
        output(log,k);
        Audit test{x,log};
        test.layer("same",a,k,k,true);
        vector<K> path;
        int n=6;
        K end=contract(idle,k,n,path);
        for(int j=0;j<n;j++){
            test.layer(to_string(j),idle,path[j],path[j+1],true);
            output(log,path[j+1]);
        }
        for(int i=0;i<N;i++){
            check(ready[i]<=k[i],"initial half");
            if(end[i]>m[i])cout<<"short "<<i<<" "<<end[i]-m[i]<<'\n';
        }
        for(int i=0;i<N;i++)check(end[i]<=m[i],"to memory");
        log.close();check(bool(log),"half ledger");
        cout<<"PASS both high\n";
    }catch(const exception&e){cerr<<"FAIL "<<e.what()<<'\n';return 1;}
}
