// Integer enclosures for a last upward crossing. One line per parameter box.
// No device equations. Compile without NDEBUG, C++17. Unit = 10^-7.
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <array>
#ifdef NDEBUG
#error Assertions are needed
#endif
using namespace std;
using I=long long;
using Z=__int128;
constexpr I unit=10000000;
I ceildiv(Z n,I d){
    assert(d>0&& n<Z(10000)*unit*d && n>-Z(10000)*unit*d);
    return I((n+(n>0?d-1:0))/d);
}
I hi(I a,I b){return ceildiv(Z(a)*b,unit);}
I lo(I a,I b){return -hi(-a,b);}
I divhi(I a,I b){return ceildiv(Z(a)*unit,b);}
I divlo(I a,I b){return -divhi(-a,b);}
constexpr int steps=800;
constexpr I dx=unit/100;
struct Box {
    I g,u,B,alpha,L,R,H,F,K,b,tmin,tmax,margin,delay,limit,allfour;
    I drive(I total,I j)const{
        return max(total,divhi(total,g))+max(hi(L,H+j),hi(R,H+j));
    }
    I rate(I x,I total,I j)const{
        return drive(total-x,j)-min(x,divlo(x,g));
    }
    // Each interval enforces an inward slope at the boost barrier.
    array<I,steps+1> barrier()const{
        array<I,steps+1> p{};
        p[steps]=B;
        for(int i=steps-1;i>=0;i--){
            I h=p[i+1];
            I paid=divlo(lo(min(L,tmin),lo(max(0LL,h-dx),max(0LL,h-dx))),2*B);
            I cap=hi(alpha,max(0LL,(i+1)*dx-divlo(paid,g)));
            if(h<=cap+margin){assert(h==B);p[i]=B;continue;}
            I gain=max(0LL,h+F);
            I step=min({dx,h-cap-margin-1,divlo(lo(dx,h-cap-1),dx+hi(tmax,gain))});
            I low=h-step;
            assert(step>=0&&low>cap+margin);
            assert(Z(step)*tmax*gain<Z(dx)*unit*(low-cap));
            p[i]=low;
        }
        return p;
    }
    // Convex, nondecreasing solution functional of future boost. This
    // updates an upper bound throughout the step, including partial steps.
    I step(I x,I z,I j,I dt)const{
        I f=rate(x,z,j);
        return x+divhi(max(0LL,f),max(u,divlo(L,dt)+u/2));
    }
    // Exponential survival class, age step 0.01. Use E(s) <= gamma*d
    // to limit how much past delivery could have driven the total up.
    I tail(I d)const{
        I amount=0,h=dx,maximum=0,y=0,s=unit,payment=hi(g,d);
        for(I a=h;a<=10*unit;a+=h){
            payment=L>2*h&&payment<40*unit?min(40*unit,divhi(payment,unit-divhi(2*h,L))):40*unit;
            amount=min(amount+hi(B,h),payment);
            I c=min(B,hi(alpha,max(0LL,d+amount+hi(F,a-h))));
            y+=hi(s,max(0LL,c-maximum));
            maximum=max(c,maximum);
            if(maximum==B)break;
            s=divhi(s,unit+h+lo(h,h)/2);
        }
        return min(B,y+hi(s,B-maximum));
    }
    // Increase over the zero-input solution using only a mean age bound.
    I mean(I z,I d)const{
        const I delta=4*dx, stop=8*unit;
        I x=0,out=0;
        const I invu=divhi(unit,u);
        I p=hi(alpha,B+F);
        I c=hi(alpha,d);
        I t0=max(0LL,divlo(B-c,p));
        for(I t=0;t<=stop;t+=delta){
            I f=rate(x,z,0);
            I top=step(x,z,0,delta);
            if(f<0)x+=divhi(hi(f,delta),R+2*delta);
            else x=top;
            z+=hi(F,delta);
            I r=divlo(lo(u,t),R);
            I decay=max(0LL,unit-ceildiv(r,64));
            for(int j=0;j<6;j++)decay=lo(decay,decay);
            I flat=r?min(unit,divhi(unit-decay,r)):unit;
            I weight=invu+hi(unit-invu,flat);
            I age=t+delta;
            I rate=min(B,max(c+hi(p,age/2),divhi(hi(B,age),t0+age/2)));
            for(int j=0;j<6;j++){
                I v=divhi(hi(B,age)+divhi(hi(rate,rate),2*p),t0+age);
                if(v>=rate || v>lo(p,age))break;
                rate=v;
            }
            if(t==stop){
                rate=B;
                top=max({0LL,top,divhi(drive(z,0),u)});
            }
            out=max(out,top+hi(unit/2,hi(weight,rate)));
        }
        return out;
    }
    I peak(int mode,int stride)const{
        assert(steps%stride==0&&F<0&&B+F>0&&u>unit&&lo(u,g)<=2*unit);
        assert(hi(u,g)<=2*unit);
        assert(divhi(B,alpha)<steps*dx);
        assert(tmax<=2*unit&&L>=0&&L<R&&R<=14*unit/10);
        auto graph=mode==0?barrier():array<I,steps+1>{};
        I best=0;
        for(int i=0;i<steps;i+=stride){
            I x=0,z=min(limit,K-i*dx),d=(i+stride)*dx;
            if (K-d>limit)continue;
            if(mode==3){best=max(best,mean(z,d)+b);continue;}
            I j=mode==0?graph[i+stride]:mode==2?tail(d):B;
            const I dt=mode==1&&F<-5*unit/10?dx:2*dx;
            for(I t=0;t<30*unit;t+=dt){
                if(mode==1){
                    I age=max(0LL,delay-t);
                    j=age==0?0:min(B,hi(alpha,d+hi(B+F,age)));
                    if(L&&allfour){
                        I N=B+H+divhi(K+unit/1000,L);
                        j=min(j,hi(2*alpha,hi(N,age)));
                    }
                }
                I next=z+hi(dt,F+j);
                x=step(x,max(z,next),j,dt);
                if(j+F<=0&&step(x,z,j,dt)==x)break;
                if(mode!=1)j=divhi(j,unit+divlo(dt,tmax));
                z=next;
                assert(t+dt<30*unit);
            }
            best=max(best,x+b);
        }
        return best;
    }
};
int main(){
    int mode,stride;
    Box a;
    while(scanf("%d %d",&mode,&stride)==2){
        for(auto p:{&a.g,&a.u,&a.B,&a.alpha,&a.L,&a.R,&a.H,&a.F,&a.K,&a.b,&a.tmin,&a.tmax,&a.margin,&a.delay,&a.limit,&a.allfour}){
            assert(scanf("%lld",p)==1&&*p>=-10*unit&&*p<=10*unit);
        }
        assert(0<=mode&&mode<=3);
        printf("%lld\n",a.peak(mode,stride));
    }
    assert(feof(stdin));
}
