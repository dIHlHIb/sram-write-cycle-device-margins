// Diagnostic only. Reassemble points via the original deviation-coordinate
// hold code and compare with the new physical-sign storage tables.
namespace spec {constexpr double storageShunt=.2;}
#include "enclose.hpp"
#define PORTS_ONLY
#define Device Enclosure
#include "check.cpp"
#undef Device

void compare(Range r,B a){
    B u=a*1000000;
    check(r.l<=u.lo&&r.h>=u.hi,"point not covered");
}

int main(int argc,char**argv){
    try{
        check(argc==2,"sample build-directory");
        Grid x(argv[1],1440,10,false);
        Table hi(x.path+"high",'a',x.lo,x.hi,10,-30,1030,950,1050);
        Table lo(x.path+"low",'a',x.lo,x.hi,10,-30,1030,0,100);
        Table off(x.path+"off",'a',x.lo,x.hi,10,-30,30,0,1100);
        Law c(1000,0);
        uint32_t state=72948;
        auto draw=[&](int n){state=state*1664525u+1013904223u;return int((state>>4)%n);};
        const int special[]={-435,-105,-5,5,145,335,485,495,505,545,785,995,1005,1435};
        for(int j=0;j<320;j++){
            int h=j<196?special[j/14]:x.lo+5+10*draw(188);
            int l=j<196?special[j%14]:x.lo+5+10*draw(188);
            int gate=j%3==0?-1:j%3==1?980:40*draw(25);
            int a=gate<0?-30:gate-30,b=gate<0?30:gate==980?1030:gate+70;
            int control=gate<0?0:gate==980?980+draw(21):gate+draw(41);
            int i=(h-5-x.lo)/10*188+(l-5-x.lo)/10;
            auto z=x.base.at(i);
            for(int t:{0,1}){
                int v=t?l:h,w=t?h:l;
                int line=gate<0?draw(1101):t?draw(101):950+draw(101);
                int access=control+draw(61)-30;
                auto q=(gate<0?off:t?lo:hi).get(v-5,a,b).d;
                auto box=(t?z.second:z.first)+q;
                Row inv=c.row(t,mv(t?v:1000-v),mv(t?1000-w:w),Row{});
                auto acc=c.range(0,{mv(line),mv(access),mv(v)},true);
                check(inv.ok&&acc.ok,"point access");
                // For H the original shunt was 0.2(1-H), hence the
                // constant when changing to the physical charge.
                compare(box.q,(t?inv.q:dec(.2)-inv.q)+acc.t[0].q);
                compare(box.f,(t?inv.f:-inv.f)-acc.t[0].f);
            }
        }
        cout<<"PASS 320 signed-coordinate checks, two nodes each\n";
    }catch(const exception&e){cerr<<"FAIL "<<e.what()<<"\n";return 1;}
}
