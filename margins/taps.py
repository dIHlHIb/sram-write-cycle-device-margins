"""Static two-tap proofs, with a signed perturbation in mA or relative endpoint cost."""
from tolerances import *

def settings(a):
    p=a.p
    # Both sides of the clip implication. The second uses a guard in potential,
    # independent of the magnitude of a putative perturbed current.
    U=max(p['load_fixed'][1],p.get('I_at_clip',(0,0))[1])
    uc=max(a.cost('load_fixed',1),a.cost('I_at_clip',1) if 'I_at_clip' in p else 0)
    raw=max(span(p['qL']),span(p['qH']))
    wh=span(p['qH'])
    whp=p['qH_plat'][1]-p['qH'][0]
    wlp=p['qL_plat'][1]-p['qL'][0]
    # z+A >= -K and lower z receipt = -K-.05 rounded down.
    offset=-(p['zL'][0]+Q('.05'))*Q('.514')-(p['zH'][0]+Q('.05'))*Q('.166')
    cost=max(wh,span(p['qL'])+offset+Q('.6604')+Q('.034'))
    assert offset>0
    return U+Q('.0034'),uc,cost,raw,wh,whp,wlp

def source(a,N,cap,keep,K=4):
    t=Tests()
    a.storage(t)
    l,lc,*_=settings(a)
    for k in range(1,K+1):
        n=2*N-k
        t.add(f'{k}/source',cap-Q('.01')-k*l-n*a.I,k*lc+n*a.idlecost)
        t.add(f'{k}/keeper',keep-Q('.01')-k*a.h-n*a.I,k*a.cost('IH',1)+n*a.idlecost)
        t.add(f'{k}/sink',keep-Q('.01')-k*a.rev,k*a.revco+n*(a.idlefloor if a.mode!='end' else 0))
    t.add('load ordering',l-a.h,max(0,a.cost('IH',1)-lc))
    if a.mode=='end':t.add('nonnegative low and idle',1,1,True)
    return t

def static(a,cap=Q('3.30'),S=80,P=40,N=36,c=Q(70),C=Q('82.6'),g=Q('1.035'),
           R=Q('.02'),keep=Q('.04'),K=4,lag=Q(0),slower=False,offer=None):
    """For fixed thresholds, each geometric comparison uses an affine worst sign."""
    assert 0<R<=Q('.02') and g>=1 and S>10 and P>=16 and c<=C
    p=a.p
    iw=rw=0
    if offer:
        from copy import copy
        assert a.mode=='end'
        a=copy(a)
        (a.I,iw),(a.R,rw)=offer
        a.idlecost=a.I
        a.reccost=a.R
    t=source(a,N,cap,keep,K)
    l,lc,wd,w,wh,whp,wlp=settings(a)
    # All widths depend only on fixed charge enclosures and selection counts.
    rate=Q('13.15')/C if slower else Q('.16')
    v0,tail=Q('.0045'),Q('.30')*negexp(rate*P)
    J=(N-K)*a.I+K*a.R
    Jc=(N-K)*a.idlecost+K*a.reccost
    assert a.I<=a.R and a.idlecost<=a.reccost and a.ai<=a.ar
    idle=2*N*a.ai
    off=max(2*((N-j)*a.ai+j*a.ar)+(N-j)*iw+j*rw for j in range(K+1))
    # Let u be the minimum head restoring reference. Pad for a neighborhood.
    u=(2*J+Q('.01001'))/40+Q('.00001')
    uc=Jc/20
    # Use exactly the guaranteed minimum restoration minus a small rate pad.
    wo=R*(J+Q('.000005'))+Q('.05')/c
    woc=R*Jc
    eo=(g*(2*off+Q('.1'))/2+off)/c
    t.add('off motion head',40-18-C*rate)
    t.add('off motion far',18-C*rate*(1+18*R))
    t.add('off reference',Q('.01')-u,uc)
    t.add('return head',v0-u-tail-eo-Q('.1')/c,uc)
    t.add('return far',v0-u-wo-(1+18*R)*tail-eo,uc+woc)
    # Set fixed launch/terminal references for the plateau travel.
    init,final=Q('.071'),-Q('.106')
    rise=Q('.052')
    if slower:
        init,final,rise=Q('.085'),-Q('.1099'),Q('.060')
    motion=C*(init-final)/(S-10)
    for k in range(1,K+1):
        n=2*N-k
        leak=a.idlefloor if a.mode!='end' else Q(0)
        t.add(f'{k}/motion',a.sig-Q('.07')-k*a.rev-2*motion,
              a.cost('signal',0)+k*a.revco+n*leak)
        for h in range(k+1):
            r=k-h
            def add(key,x,y=0):t.add(f'{h}+{r}/'+key,x,y)
            def pair(W,sel,sc,other,oc,adjust,idx=None,drop=False,small=False):
                b=idle+h*W+Q('.1')+lag*(Q('.1') if small else cap+Q('.05'))
                f=idle+r*W
                if drop:
                    b+=(N-h)*iw
                    f+=(N-r)*iw
                diff=(r-h)*(sel-other)-adjust
                # Rate cost is paid for the same monotone perturbed data on both sides.
                change=(r-h)*(sc-oc)
                if idx is not None:
                    if idx==0:b+=burst(p,'signal')
                    else:f+=burst(p,'signal')
                    diff+=(1-2*idx)*a.sig
                    change-=(1-2*idx)*a.cost('signal',0)
                d=g*(b+f)/2
                for j in (Q(1)/C,Q(1)/c):
                    for z in (Q(0),R):
                        yield (z*diff+(b-f)*j)/2,z*change/2,(d+b)*j,(d+f)*j,j
            for W,y,yc,j,jc,head,floor,limit,name in [
                (wd,l,lc,a.I,a.idlecost,Q('.01')-cap,Q('.15001'),Q('.30'),'drop'),
                (w,a.rev,a.revco,0,leak,Q('.01')-keep,Q('.01001'),Q('.10'),'rise')]:
                for gap,gc,x,y0,inv in pair(W,y,yc,j,jc,head,drop=name=='drop'):
                    for e,ec in [(x,0),(x-gap,-gc),(y0,0),(y0+gap,gc)]:
                        add(name+'/off-head',limit-floor-e-eo-Q('.1')/c,max(0,ec))
                        add(name+'/off-far',limit-floor-e-wo-eo,max(0,ec+woc))
                        if name=='rise':add('rise before plateau',rise-floor-e,max(0,ec))
            for gap,gc,x,_,inv in pair(wh,a.h,a.cost('IH',1),a.I,a.idlecost,Q('.01')-keep,drop=True,small=True):
                room=Q('.03')-x+h*(wh-whp)*inv
                add('H drive',room-Q('.01001'))
                add('H entry',room-v0+gap,max(0,-gc))
            for idx in [0,1]:
                if not (h,r)[idx]:continue
                for gap,gc,x,_,inv in pair(max(wlp,whp),a.rev,a.revco,0,leak,Q('.07'),idx):
                    add('L entry',init+gap-rise,max(0,-gc))
                    add('L observation',-Q('.07')-final-x)
    return t
