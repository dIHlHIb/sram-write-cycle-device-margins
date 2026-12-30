"""Rational two-tap comparisons with memory. The proof is in FILTERS.md."""
from taps import *
from dataclasses import dataclass
U=10**8
def up(v):
    return -((-v.numerator)//v.denominator)
def ceil(v):return up(v*U)
def down(v):return (v*U)//1
def show(x):return '%.9f'%float(x)

@dataclass(frozen=True)
class Circuit:
    N:int=36
    m:Q=Q('3.3')
    c:Q=Q(70)
    C:Q=Q('82.6')
    R:Q=Q('.02')
    g:Q=Q('1.035')
    S:int=80
    P:int=40
    offG:int=40
    drop:Q=Q('.2977')
    wake:int=20
    late:int=48

# Returns the value of P(0) with the graph rounded out. Segment lengths are
# exact multiples of a fixed scale. d and C are evaluated at the upper end.
def approach(box,k,rlo,tlo,thi,a,A,adj,credit,step=5000*100):
    M,alpha=box.M,box.alpha
    J=ceil(M)
    if not rlo:return Q(J,U)
    assert Q(9)<70*(Q('.15')-Q('.0045'))
    b0=ceil(box.raw(k)+Q('.01')-box.x.m)
    b1=ceil(adj)
    t=ceil(thi)
    r=down(rlo)
    W=ceil(box.W1(k))
    f=down(a)
    ar=ceil(alpha)
    g=ceil(box.x.g)
    def du(p,q):return -((-p)//q)
    if credit:
        assert tlo>0
        # Gap drift multiplied by rlo, after discarding helpful wire slack
        assert (2*credit*M+2*credit*rlo*M/tlo+credit**2*M**3)<rlo/box.x.g
    cred=down(credit)
    assert 9*U%step==0
    for d in range(9*U,0,-step):
        lower=max(0,J-step)
        pay=cred*lower*lower//(U*U)
        cmd=max(0,du(ar*max(d-pay,2*(d-f+U)),U))
        cmd=min(cmd,du(ar*d,U))
        floor=max(0,du(2*ar*(d-f),U))
        # For negative d-f the multiplication is clamped at zero.
        wire=du(U*max(0,W-min(f-d,(f-d)*U//g)),r)
        gain1=max(0,b0+J+b1)
        gain2=max(0,b0+J+wire)
        if J<=max(cmd,floor)+2:
            assert J==ceil(M)
            continue
        change=min(step,(J-cmd-1)*step*U//(step*U+t*gain1),
                        (J-floor-1)*step*U//(step*U+t*gain2))
        assert 0<=change<=step
        P=J-change
        assert change*t*gain1<step*U*(P-cmd)
        assert change*t*gain2<step*U*(P-floor)
        J=P
    return Q(J,U)

def loglow(z):
    assert z>=1
    n=0
    while z>=2:
        z/=2
        n+=1
    def atanh(r):return 2*sum(r**i/i for i in range(1,18,2))
    return n*atanh(Q(1,3))+atanh((z-1)/(z+1))
def area(P,T,mu):
    """Integral of the positive part of the shortfall minus the reserve."""
    assert mu>=0
    if not T or P<=mu:return Q(0)
    if mu==0:return P*T
    return T*(P-mu*(1+loglow(P/mu)))

class Box:
    def __init__(self,a,x,wid):
        assert a.mode=='end' and 0<=wid<=1
        self.a,self.x,self.wid=a,x,wid
        self.M=x.m+Q('.05')
        self.B=x.m-Q('.05')
        self.alpha=self.B/Q('5.6')
        self.z=Q(70)/x.c
        self.zmin=Q(70)/x.C
        self.rho=70*x.R
        assert 0<self.zmin<=self.z<=1 and 0<self.rho<=Q('1.4')
        l,lc,wd,w,wh,whp,wlp=settings(a)
        self.W,self.b,self.h,self.hp,self.lp=[v*self.z for v in (wd,w,wh,whp,wlp)]
        self.idle=2*x.N*a.ai*self.z
        self.noise=Q('.10')*self.z
        self.i=a.I*(1+wid)
        self.l=l+lc*wid
        self.I=a.p['IL'][1]*(1+wid)
        self.Il=a.p['below850_IL'][1]*(1+wid)
        self.r=a.rev*(1+wid)
        self.ih=a.h*(1+wid)
        self.pl=a.pl*(1-wid)
        self.sig=a.sig-wid*a.cost('signal',0)
        self.expense=burst(a.p,'signal')*self.z
        assert self.I>=self.Il>=self.l>=self.i>=self.ih
        self.mu=x.m-self.adj(4)-self.adj(0)-Q('.01')
    def raw(self,k):return self.I*k+(self.x.N-k)*self.i
    def low(self,k):return self.Il*k+(self.x.N-k)*self.i
    def adj(self,k):return self.l*k+(self.x.N-k)*self.i
    def b0(self,k):return self.idle+self.b*k+self.noise
    def b1(self,k):return self.idle+self.b*(4-k)
    def W1(self,k):return self.idle+self.W*(4-k)
    def G(self,a,b,rho):
        g=self.x.g
        return max(Q('.63'),rho*(g*max(a,b)+min(a,b))/(1+g))
    def gaps(self,k,rho):
        return (self.G(self.x.m+Q('.01')+k*self.r,self.raw(4-k),rho),
                self.G((4-k)*self.r,self.raw(k)+Q('.06'),rho))
    def improved(self,old,rho,send,take,width):
        # At a proposed exit there has been a long interval with high local
        # draw restricted to the low-voltage chart, or the lower gap bound holds.
        g=self.x.g
        small=self.G(send,take,rho)
        if small>=old:return old
        if take*rho<=small:return small
        t=(70*(self.x.drop-Q('.15'))-width)/(take-small/rho)
        return small+(old-small)*negexp(2*t/(g*rho))
    def branch(self,k,lo,hi,tl,th,credit=0,step=500000):
        x,g=self.x,self.x.g
        b,c=self.b0(k),self.b1(k)
        D,E=self.gaps(k,hi)
        # Apply the low-voltage tightening only on the side which would exit.
        L=b+c+self.improved(D,hi,x.m+Q('.01')+k*self.r,self.low(4-k),c)
        V=b+c+self.improved(E,hi,(4-k)*self.r,self.low(k)+Q('.06'),b)
        Gc=self.G(x.m+Q('.01')+k*self.r,self.adj(4-k),hi)
        assert Gc>=hi*self.adj(4-k)
        a=max(Gc+b,g*(E+c)+Q('.00001'))
        H=70*(x.drop-Q('.15'))
        assert H>max(a,L,V)
        W=2*self.idle+self.noise+4*self.W
        bank=min(2*H-L-a,2*H-V-a,H+g*(H-V-a))-W
        P=approach(self,k,lo,tl,th,a,Gc,self.adj(4-k),credit,step)
        excess=area(P,th,self.mu)
        return bank,P,excess,a
    def pole(self,T,step=500000):
        top=T*self.z
        rows=[]
        for k in range(5):
            for l,h in zip([0,700,1000,1200,1300],[700,1000,1200,1300,1400]):
                if l>=1000 and top>Q('1.3'):
                    pairs=[(0,Q('1.3'),0),(Q('1.3'),top,Q('.065') if l>=1200 else Q('.06'))]
                else:pairs=[(0,top,0)]
                for tl,th,credit in pairs:
                    if credit:
                        # Use the strongest element of a short menu satisfying the polynomial test.
                        credit=next(Q(j,1000) for j in range(85,0,-1) if
                            2*Q(j,1000)*self.M*(1+Q(l,1000)/tl)+Q(j,1000)**2*self.M**3<Q(l,1000)/self.x.g)
                    bank,J,cost,a=self.branch(k,Q(l,1000),Q(h,1000),tl,th,credit,step)
                    rows.append((bank-cost,k,l,h,tl,th,credit,bank,J,cost,a))
        return rows
    def delay(self,age=Q(1),mixture=False):
        rows=[]
        for k in range(5):
            for l,h in zip([0,700,1000,1200,1300],[700,1000,1200,1300,1400]):
                lo,hi=Q(l,1000),Q(h,1000)
                bank,_,_,a=self.branch(k,0,hi,0,0)
                cap=self.M
                if bank<=self.M*age and lo>0:
                    # old deficit <= min(M, L*age). The launch deficit of A exceeds 9.
                    gain=self.raw(k)+Q('.06')+self.adj(4-k)
                    m0=self.raw(k)+Q('.06')
                    # prove for d<=q, a lower charge-loss per unit of command deficit
                    # y<=0 needs d>=a+cmd/(2 alpha), y>0 needs d>=cmd/alpha.
                    q=min(Q(9),self.M/self.alpha)
                    rate=max(gain,m0+max(0,self.W1(k)-min(a-q,(a-q)/self.x.g))/lo)
                    L=rate*max(self.alpha,self.M/(a+self.M/(2*self.alpha)),self.M/q)
                    T=age
                    z=min(T,self.M/L)
                    cap=L*z*z/2+self.M*(T-z)
                    if mixture:
                        # survival <= exp(-t), integral of truncated ramp
                        b=self.M/L
                        cap=max(cap,self.M/2,L*(1-max(0,1-b/128)**128))
                else:cap*=age
                rows.append((bank-cap,k,l,h,bank,cap))
        return rows

    def return_guard(self):
        x,a=self.x,self.a
        g,N=x.g,x.N
        t=Tests()
        b=2*((N-4)*a.ai+4*a.ar)
        J=((N-4)*a.I+4*a.R)*(1+self.wid)
        assert a.I<=a.R and a.ai<=a.ar
        head=(2*J+Q('.01001'))/x.offG+Q('.00001')
        w=x.R*(J+Q('.000005'))+Q('.05')/x.c
        e=(g*(2*b+Q('.1'))/2+b)/x.c
        t.add('off voltage',Q('.30')-x.drop-e-max(Q('.10')/x.c,w))
        rate=Q('.16')*Q('82.6')/x.C
        t.add('off head rate',x.offG-18-x.C*rate)
        t.add('off far rate',18-x.C*rate*(1+18*x.R))
        v=x.drop*negexp(rate*(x.P-1))
        t.add('head history',Q('.0045')-head-e-Q('.1')/x.c-v)
        t.add('far history',Q('.0045')-head-e-w-(1+18*x.R)*v)
        assert x.P>=17 and head<x.drop
        return t
    def rise_high(self,age,kind):
        # kind selects delay, pole, or kernel hull. age is a physical maximum.
        x,g,r=self.x,self.x.g,self.rho
        R=age*self.z
        t=Tests()
        z=Q('.034')
        maxrise=Q(0)
        for k in range(5):
            D,E=self.gaps(k,r)
            diff=Q('8.4')-D-E-self.b0(k)-self.b1(k)
            need=Q('8.4')+min(diff,g*diff)
            time=(need-self.B*R)/(Q('.06')+4*self.r)
            t.add('boost-free duration',time)
            if time>0:
                if kind=='pole':
                    t.add('pole rise tail',z-self.B*negexp(time/R))
                elif kind=='delay':t.add('delay rise tail',time-R)
                else:
                    t.add('mixture support',time-1)
                    t.add('mixture Markov',z*time-self.B/2)
                    t.add('mixture exponential',z-self.B*negexp(time))
            b,c=self.b0(k)+Q('.10')*R,self.b1(k)
            u,v=k*self.r+z-Q('.04'),(4-k)*self.r
            t.add('sink',-u-v)
            for h in (0,r):
                w=(h*(v-u)+b-c)/2
                level=g*(b+c)/2
                maxrise=max(maxrise,Q('.0101')+(level+max(b+max(0,-w),c+max(0,w)))/70)
        t.add('rise volt',Q('.065')-maxrise)
        # All-high drop. Shrink the joint and remote thresholds using exactly
        # the slack after moving the head reference into the keeper region.
        high=0
        for k in range(5):
            j=x.N*self.i
            floor=Q('.01')
            delta=min(Q('.0108'),Q('.04')-2*j-Q('.00001'))
            t.add('all high rate',delta)
            b=self.idle+self.noise+Q('.10')*R
            head=b+self.h*k
            final=b+self.hp*k
            remote=self.idle+self.h*(4-k)
            extra=r*(j+delta)+Q('.00001')
            y=max(g*(final+extra),g*(head+extra)-delta*(x.S-10)*self.zmin)
            h=g/(g+1)*(y+remote)+Q('.00001')
            high=max(high,floor+(h+final)/70)
            t.add('H head drift',Q('.04')-j-g/(g+1)*delta)
        t.add('all high',Q('.03')-high)
        return t,high,maxrise
    def crossing(self,m,k,rho):
        # m head lows, k head selected. The rest may all be remote lows.
        g=self.x.g
        b=self.idle+self.noise+m*self.lp+(k-m)*self.hp
        r1=self.idle+(4-k)*max(self.lp,self.hp)
        n=m*self.I+(self.x.N-k)*self.i+max(0,k-m)*self.ih+Q('.06')+(4-k)*self.r
        H=Q('.06')+(k-m)*self.r-m*self.pl
        F=Q('.06')+(4-max(1,m))*self.r-max(1,m)*self.pl
        # Remote lower inverse minus head upper inverse, with the head width
        # paid only once, and a separate ceiling on the off branch.
        K=g*(g*rho*n/2+b)+r1+Q('.00015')
        return b,r1,H,F,K
    def early(self,age,kind):
        x,g,rho=self.x,self.x.g,self.rho
        t=Tests()
        T=age*self.z
        # Starting at physical time wake the inverse gap transient is <= eps/g.
        init=Q(10)
        t.add('gap transient',Q('.00015')-g*init*negexp(2*(x.wake-10)*self.zmin/(rho*g)))
        t.add('start low',self.sig-Q('.06')-4*self.r)
        margin=Q('.34')
        early_head=None
        if kind=='pole':t.add('initialization',margin*(x.late-x.wake)*self.zmin-T*self.B)
        else:
            # For the delay tail and the mixture the ramp must have
            # reached its cap by the time the new gap estimate starts.
            t.add('history span',self.alpha*(self.B+Q('.06')-4*self.pl)*
                  (x.late-x.wake)*self.zmin-self.B)
        maxq=0
        for m in range(5):
            for k in range(m,5):
                if k==4 and not m:continue
                b,r1,H,F,K=self.crossing(m,k,rho)
                if kind!="pole" and m==4:K+=g*self.noise
                t.add('direct rate',-F)
                D,E=self.gaps(k,rho)
                # Width at launch plus both changes of origin.
                b0,c=self.b0(k),self.b1(k)
                t.add('initial gap',init-E-c-rho*self.B/2)
                a0=2*g*70*Q('.1145')+b0+c
                a1=g*(E+b0+c)+b0+c+self.B*T
                start=max(a0,a1)+(Q('.06')+4*self.r)*10*self.z
                old=g*(E+b+self.noise)+c
                if m==4 and k==4:
                    early_head=max(start,old)
                # Use one or all head lows, whichever is enough, on the
                # part of the plateau with no new boost commands.
                u=2/g
                window=Q(3)
                for s,z in [(10,start),(x.wake,old),(x.late,K)]:
                    time=(x.S-s)*self.zmin-window
                    assert time>0
                    J=self.B*T/time
                    if kind=='pole':J=min(J,self.B*negexp(time/T))
                    if kind=='delay' and time>T:J=0
                    Z=z+self.B*T+min(F*time,
                      (Q('.06')+4*self.r-self.sig*max(1,m))*time+max(1,m)*self.expense)
                    force=max(0,Z)+rho*max(0,H+J)
                    peak=70*g*Q('.175')*negexp(window*u/rho)+force/u+b
                    maxq=max(maxq,peak)
        t.add('no recent crossing',Q('2.8')-maxq)
        # In the all-head-low case, first enforce a coarser bound 19 ps
        # earlier. Then use the clipped remote bound for the last 12 ps.
        b,r1,H,F,K=self.crossing(4,4,rho)
        if kind!="pole":K+=g*self.noise
        assert x.S-19>x.late and r1==self.idle
        for s,end in [(x.late,x.S-19),(x.S-12,x.S)]:
            time=(end-s)*self.zmin-3
            assert time>0
            J=min(self.B,self.B*T/time)
            if kind=='pole':J=min(J,self.B*negexp(time/T))
            if kind=='delay' and time>T:J=0
            Z=K+self.B*T+min(F*time,(Q('.06')+4*self.r-4*self.sig)*time+4*self.expense)
            bound=70*g*Q('.175')*negexp(3*(2/g)/rho)+(max(0,Z)+rho*max(0,H+J))/(2/g)+b
            t.add('earlier four',Q('2.8')-bound)
        # When the last crossing is before wake or absent, check the
        # shorter estimate for the same head-only pattern separately.
        assert early_head is not None
        t.add('earlier no crossing',Q('2.8')-(
            70*g*Q('.175')*negexp(3*(2/g)/rho)+b+
            (max(0,early_head+self.B*T+4*self.expense+
                 (Q('.06')+4*self.r-4*self.sig)*((x.S-19-x.wake)*self.zmin-3))
             +rho*max(0,H+self.B*T/((x.S-19-x.wake)*self.zmin-3)))/(2/g)))
        assert 70*g*Q('.175')+self.idle<13
        return t,maxq,margin
    def rows(self,mode,age,coarse=0,first=False):
        # Rational parameters are rounded *before* the finite checks.
        scale=10**7
        def high(a):return up(a*scale)
        def low(a):return a*scale//1
        x=self.x
        if mode:
            slabs=[(0,1)]
        else:
            end=age*self.z
            levels=sorted(set([Q(0),min(end,Q(1)),min(end,Q('1.45')),end]))
            slabs=list(zip(levels,levels[1:]))
        stride=10 if mode==3 else 4
        if coarse:stride=10
        for m in range(5):
            if first and m<4:continue
            l=0
            while l<1400:
                h=min(1400,l+(100 if l<800 or coarse or m<3 else 25 if l<1300 or m!=4 else 10))
                r=Q(h,1000)
                # For a fixed m the greatest margins need not occur at the
                # same k. Split actual k to avoid charging a fifth residual.
                for k in range(m,5):
                    if not m and k==4:continue
                    b,r1,H,F,K=self.crossing(m,k,r)
                    if m==4 and mode: K+=x.g*self.noise
                    assert F<0
                    for tl,th in slabs:
                        remote=K
                        if m==4 and not first:
                            remote=x.g*Q('3.1')+self.idle+13*negexp(7*self.zmin/(x.g*r))
                        v=[mode,(2 if mode==1 and m==4 else 10 if m<4 and mode==0 else stride),high(x.g),low(2/x.g),high(self.B),high(self.alpha),l*10000,
                            h*10000,high(H),high(F),high(K),high(b),low(tl),high(th),
                            high(Q('.34')),high(age*self.z),high(min(K,remote)),int(m==4)]
                        yield (mode,m,k,l,h,tl,th),' '.join(map(str,v))+'\n'
                l=h
    def finite(self,program,mode,age,coarse=0,head=None):
        import subprocess
        it=[v for v in self.rows(mode,age,coarse) if head is None or v[0][1]==head]
        initial=list(self.rows(mode,age,coarse,True)) if head in (None,4) else []
        it+=initial
        proc=subprocess.run([str(program)],input=''.join(v for _,v in it),capture_output=True,
                            text=True,timeout=300)
        if proc.returncode:raise RuntimeError(proc.stderr)
        answers=list(map(int,proc.stdout.split()))
        assert len(answers)==len(it)
        if initial:assert max(answers[-len(initial):])<31000000
        ans=[(Q(z,10**7),)+key for z,(key,_) in zip(answers,it)]
        return ans[:-len(initial)] if initial else ans
