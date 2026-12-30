"""Exact inequalities for the optional first-order write controller."""
from fractions import Fraction as F
from pathlib import Path
from audit import require
from halfcheck import both

def pole(ledger):
    rows={}
    for row in ledger.read_text().splitlines():
        name,*rest=row.split()
        require(name not in rows,'duplicate port record')
        rows[name]=[F(int(x),10**6) for x in rest]
    both(ledger.parent)
    aux=(ledger.parent/'half.ledger').read_text().splitlines()
    rows['both']=[F(int(x),10**6) for x in aux[1].split()[1:]]
    h,l=rows['idleH'],rows['idleL']
    _,a,b,c,d,*_=rows['idle']
    lower=90+63*min(h[4],l[4])
    upper=110+63*max(h[5],l[5])
    err=63000*max(h[6]*(b-a),l[6]*(d-c))
    def mag(rec):
        return max(-rec[2],rec[3])
    idle=63*max(mag(h),mag(l))
    cap,gain,lag=F('2.3'),460,F('1.08')
    edge=cap/gain
    extra=2*lag*cap
    width=F('0.05')-edge
    require(0<F('0.003')<edge<F('0.05'),'initial')
    for key in ('high','low','both','free'):
        p=rows[key]
        r=cap-idle-mag(p)-F('0.010')
        cost=p[1]-p[0]+err+F('0.10')+extra
        require(r>0 and lower*width>cost,'pole '+key)
        print(key,'rate',r,'charge margin',lower*width-cost)
        if key=='free':
            fall=cap-63*max(0,-h[2],-l[2])-max(0,-p[2])-F('0.010')
            for t,start in [(78,F('1.003')),(82,F('1.05'))]:
                slack=t*fall-upper*(start-F('0.050')-edge)-cost
                print('setup',t,slack)
                require(slack>0,'setup')
            for t,distance in [(114,1-edge),(49,width)]:
                slack=t*r-upper*distance-cost
                print('recharge',t,slack)
                require(slack>0,'late visit')
    print('PASS first-order 1.08 ps, cap 2.3 mA, gain 460 mS')

if __name__=='__main__':
    pole(Path(__file__).resolve().parent/'evidence/port.ledger')
