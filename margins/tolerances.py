"""Exact endpoint perturbations of the public port intervals. Units mA, ps, fC, fF, kOhm."""
import csv, hashlib, itertools, math
from fractions import Fraction as Q
from pathlib import Path

if not __debug__: raise RuntimeError("Enable assertion checks")
def read(file):
    out={}
    with file.open() as f:
        r=csv.reader(f)
        assert next(r)==['quantity','unit','lower_nano','upper_nano']
        for name,unit,l,h in r:
            assert name not in out and int(l)<=int(h)
            out[name]=(Q(int(l),10**9),Q(int(h),10**9))
    return out

HERE=Path(__file__).resolve().parent
PINS={'ports.csv':'dcb7455d2571746913bbc1b5d771e72c5e0f3106e8548617b61194e7dcfc1755',
      'levels.csv':'e60f5f367951013fffb65533a850f53189dad7b0d15422b0e33fc242a4dcea36',
      'coverage.txt':'407f9c43cb0334fd14fd25b4f3c1c82e46ad5103583222d3b85397addae24f7a'}
def supplied(name):
    """A file of the public read package, with its digest pinned."""
    raw=(HERE/'data'/name).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==PINS[name],'changed input '+name
    return HERE/'data'/name

def load():
    """The 46 public port intervals and the charge bounds asserted by the public two-tap probe."""
    p=read(supplied('ports.csv'))
    assert len(p)==46
    assert supplied('coverage.txt').read_text().count('PASS local checks\n')==1
    for k in ('selected','ready','recovery'):
        assert mag(both(p,k+'_*'))<=Q('.35')
    with (HERE/'data/residual.csv').open() as f:
        rows=csv.reader(f)
        assert next(rows)==['quantity','unit','lower','upper']
        for name,unit,l,h in rows:
            assert name not in p
            p[name]=(Q(l),Q(h))
    # The published weights are those of the load support, so the two intervals agree.
    assert coeff(p,'load')==(Q('.514'),Q('.166')) and coeff(p,'signal')==(Q('.522'),Q(0))
    p['load_fixed']=p['load']
    assert p['load'][1]==p['I_at_clip'][1]==Q('.769066387')
    return p

def both(p,pat):
    a,b=(p[pat.replace('*',side)] for side in 'HL')
    return min(a[0],b[0]),max(a[1],b[1])
def mag(i):return max(map(abs,i))
def span(i):return i[1]-i[0]
def coeff(p,label):
    a,b=[p[label+'_'+k] for k in 'ab']
    assert all(l<=round(l)<=h and h-l<1 for l,h in (a,b))
    return Q(round(a[0]),1000),Q(round(b[0]),1000)
def burst(p,label,history=True):
    a,b=coeff(p,label)
    return a*span(p['zL'])+b*span(p['zH'])+(a+b)*Q('.05')*history

def mode_cost(ab,side,mode,coef=0):
    # A cost is always subtracted on the left, added on the right.
    if mode=='end':return abs(ab[side])
    if mode=='radius':return span(ab)/2
    if mode=='abs':return Q(1)+5*coef
    raise ValueError(mode)

def negexp(x):
    assert x>=0
    return 1/sum(x**j/math.factorial(j) for j in range(25))

def ratio(x):
    if x is None:return 'unbounded'
    return str(x)
def pct(x):
    if x is None: return ''
    # Divide integers once, directed down at ten significant digits.
    from decimal import Decimal, localcontext, ROUND_FLOOR
    with localcontext() as ctx:
        ctx.prec, ctx.rounding = 10, ROUND_FLOOR
        value = format(Decimal(100*x.numerator) / x.denominator, 'f')
        return value.rstrip('0').rstrip('.') if '.' in value else value
class Tests:
    """A list of rational inequalities margin - cost * widening > 0 (or >=0)."""
    def __init__(self):
        self.tests=[]
    def add(self,name,margin,cost=0,closed=False):
        assert type(margin) in (int,Q) and type(cost) in (int,Q) and cost>=0,(name,margin,cost)
        self.tests.append((name,Q(margin),Q(cost),closed))
    def passes(self,x):
        return all(a-b*x>=0 if closed else a-b*x>0 for _,a,b,closed in self.tests)
    def fail(self,x=0):
        return [n for n,a,b,c in self.tests if a-b*x<0 or (not c and a==b*x)]
    def bound(self):
        if not self.passes(0):return None,'empty',self.fail()[0]
        cuts=[(a/b,n) for n,a,b,_ in self.tests if b]
        if not cuts:return None,'all',''
        x,name=min(cuts)
        assert all(a-b*x>=0 for n,a,b,_ in self.tests)
        assert not self.passes(x+Q(1,10**15))
        return x,'closed' if self.passes(x) else 'open',name
    def line(self,label):
        x,kind,name=self.bound()
        return [label,pct(x),kind,name]+['yes' if self.passes(Q(e,100)) else '-' for e in [0,5,10,20]]+[
            ratio(x) if kind!='empty' else '']

class Data:
    def __init__(self,p,mode):
        self.p=p
        self.mode=mode
        self.ai=mag(both(p,'ready_*'))*mag(both(p,'idle_*_ds'))
        self.ar=mag(both(p,'recovery_*'))*mag(both(p,'rec_*_ds'))
        self.d,self.D=both(p,'idle_*_dd')
        self.g,self.G=both(p,'rec_*_dd')
        self.slope=both(p,'rail_*') if 'rail_H' in p else (min(self.d,self.g),max(self.D,self.G))
        self.slope=min(self.slope[0],Q('.82')),max(self.slope[1],Q('.82'))
        self.i,self.I=both(p,'idle_*_I')
        self.R=mag(both(p,'rec_*_I'))
        self.rev=max(0,-p['IH'][0],-p['IL'][0])
        self.h=p['IH'][1]
        self.load=p['load'][1]+Q('.005')*sum(coeff(p,'load'))
        self.sig=p['signal'][0]-Q('.005')*sum(coeff(p,'signal'))
        self.fast=p['fast'][0]+Q('.005')*sum(coeff(p,'fast'))
        self.pl=p['plateau_IL'][0]
        self.idlecost=max(self.cost('idle_'+s+'_I',1) for s in 'HL')
        self.idlefloor=max(self.cost('idle_'+s+'_I',0) for s in 'HL') if mode!='end' else self.i
        self.reccost=max(self.cost('rec_'+s+'_I',j) for s in 'HL' for j in (0,1))
        self.revco=self.rev if mode=='end' else max(self.cost('I'+s,0) for s in 'HL')
        assert min(self.h,self.i,self.pl,self.load,self.sig,self.fast,self.R,p['IL'][0])>=0
    def cost(self,key,j):
        if key in ('fast','load','signal'):coef=sum(coeff(self.p,key))
        elif key=='load_fixed':coef=Q('.680')
        else:coef=0
        return mode_cost(self.p[key],j,self.mode,coef)
    def storage(self,t,fast=False):
        if self.mode=='abs':
            for s in ['min_drift','dc']+(['min_drift_fast'] if fast else []):
                t.add(s,self.p[s][0],5)
    def lump(self,K,cap,S=50,P=24,mixed=False,G=40,keep=Q('.04'),ready=None,beta=Q(0)):
        """Use a common charge budget per selected terminal, and the published split at 10 ps."""
        p=self.p
        assert 0<=beta<=1 and 0<=keep<=Q('.06')
        idle,width,ic=self.I,0,self.idlecost
        if ready:
            assert self.mode=='end'
            idle,width=ready
            ic=idle
        t=Tests()
        self.storage(t)
        q0,q1=both(p,'Q*')
        qp=both(p,'above930_Q*')[0]
        # The sense proof can charge the pre-plateau reverse loss to the full 10 ps.
        for k in range(1,K+1):
            n=64-k
            a,b=90+n*self.d,110+n*self.D
            c,C=a+k*self.g,b+k*self.G
            fixed=Q('.1')+2*n*self.ai
            oh=2*(n*self.ai+k*self.ar)
            off=n*self.I+k*self.R
            oc=n*self.idlecost+k*self.reccost
            assert self.I==mag(both(p,'idle_*_I'))
            def test(name,v,w=0):t.add(str(k)+'/'+name,v,w)
            # Compare each idle sign using a signed rate; at zero the nonnegative
            # idle floor is discarded. Negative floors are paid in full.
            # For endpoint factors above 1 retain the signed idle correction by
            # adding a second constraint (zero or the full negative endpoint).
            def signed(name,v,w):
                test(name,v,w)
                test(name+' signed idle',v+n*self.i,w+n*self.idlefloor)
            m=1 if mixed and k==K else 0
            test('source',cap-Q('.01')-(k-m)*self.load-m*self.h-n*self.I,
                 (k-m)*self.cost('load',1)+m*self.cost('IH',1)+n*self.idlecost)
            # L support dominates H as long as this comparison holds.
            if k>m:
                test('load ordering',self.load-self.h,max(0,self.cost('IH',1)-self.cost('load',1)))
            test('drop',Q('.14')*a-k*(q1-q0+burst(p,'load'))-fixed)
            signed('sink',Q('.03')-k*self.rev,k*self.revco)
            test('rise',Q('.08')*a-k*(q1-q0)-fixed)
            if not m:
                test('keeper',keep-Q('.01')-k*self.h-n*idle,k*self.cost('IH',1)+n*ic)
                test('H',Q('.02')*a-k*(p['plateau_QH'][1]-p['at990_QH'][0])-fixed-n*width)
            opp=Q('.07')+(k-1)*self.rev
            ocost=(k-1)*self.revco
            B=k*(q1-qp)+fixed
            signed('plateau',(1-beta)*self.pl+beta*self.sig-opp,
                   (1-beta)*self.cost('plateau_IL',0)+beta*self.cost('signal',0)+ocost)
            test('late rise',Q('.04')*a-B-beta*burst(p,'signal'))
            signed('signal slope',self.sig-opp,self.cost('signal',0)+ocost)
            m0=self.sig*(S-10)-S*opp-burst(p,'signal')-B-Q('.073')*b
            m1=(S-10)*self.cost('signal',0)+S*ocost
            for j in [0,10]:
                for u in [0,n*S]:
                    test('sense',m0+j*p['IL'][0]+u*self.i,m1+j*self.cost('IL',0)+u*self.idlefloor)
            test('off',Q('.09')*G-off-Q('.01'),oc)
            test('revisit',Q('.01')*c-Q('.1')-oh)
            lam=G/C
            ep=negexp(lam*P)
            tail=Q('.1')/(1-negexp(lam*10))
            test('return',Q('.003')*c-Q('.29')*C*ep-oh-off/lam-tail,oc/lam)
        return t
    def adverse(self,k,D,C,cap,remote=False):
        t=Tests()
        self.storage(t,True)
        p=self.p
        n=(32 if remote else 64)-k
        bill=Q('.4')*(C+n*self.D)+2*n*self.ai+k*(span(p['QL'])+burst(p,'fast',False))
        j=self.fast
        rate=k*j+n*self.i+(0 if remote else Q('.01'))
        loss=k*self.cost('fast',0)+n*self.idlefloor
        t.add('sustained', (D-26)*(rate-cap)-bill, (D-26)*loss)
        return t,bill,rate,loss
    def edge(self):
        t=Tests()
        self.storage(t)
        t.add('leaf',self.p['launch_QH'][0]-self.p['plateau_QH'][1]-Q(11,64)
              -(40+self.h)/10000,self.cost('IH',1)/10000)
        return t
