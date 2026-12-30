// Additional receipt for the idle handoff in the finite-driver corollary.
#define PORTS_ONLY
#include "check.cpp"
int main(int argc,char**argv){
    try{
        check(argc==7,"restore dir top step write.levels idle.levels restore.ledger");
        int top=arg(argv[2]),step=arg(argv[3]);
        check(top==1440&&step==10,"chart");
        Grid x(argv[1],top,step,false);
        Table o(x.path+"off",'a',x.lo,x.hi,step,-30,30,0,1100);
        Records idle;x.add(idle,o,o,-1,-30,30);
        ifstream in(argv[4]),rest(argv[5]);
        (void)input(in);
        K m=input(in),r=input(rest);
        for(int i=0;i<N;i++)check(r[i]<=m[i],"idle to stored");
        vector<K> v;
        (void)contract(idle,m,55,v);
        check(v.size()==56&&v.front()==m,"time");
        ofstream log(argv[6]);
        Audit verifier{x,log};
        for(int j=0;j<55;j++){
            output(log,v[j]);
            verifier.layer(to_string(j),idle,v[j],v[j+1],true);
        }
        output(log,v.back());
        for(int i=0;i<N;i++)check(v.back()[i]<=r[i],"stored to idle");
        log.close();check(bool(log),"restore ledger");
        cout<<"PASS idle return in 55 ps\n";
    }catch(const exception&e){cerr<<"FAIL "<<e.what()<<"\n";return 1;}
}
