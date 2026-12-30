"""Independent half-select guard with the published read port enclosures."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

from audit import require

def check(table):
    raw=table.read_bytes()
    require(sha256(raw).hexdigest()=='dcb7455d2571746913bbc1b5d771e72c5e0f3106e8548617b61194e7dcfc1755',
            'different read port ledger')
    data={name:(F(int(lo),10**9),F(int(hi),10**9))
          for name,_,lo,hi in (line.split(',') for line in raw.decode().splitlines()[1:])}
    def span(name):
        return data[name][1]-data[name][0]
    def size(name):
        return max(map(abs,data[name]))
    require(all(span('ready_'+s)<F('0.106') for s in 'HL'),'idle excursion')
    cmin=90+63*min(data['idle_'+s+'_dd'][0] for s in 'HL')
    cmax=110+63*max(data['idle_'+s+'_dd'][1] for s in 'HL')
    e=63*max(size('idle_'+s+'_ds') for s in 'HL')*F('0.106')
    idle=63*max(size('idle_'+s+'_I') for s in 'HL')
    q=max(data['Q'+s][1] for s in 'HL')-min(data['Q'+s][0] for s in 'HL')
    j=max(size('I'+s) for s in 'HL')
    r=F('3.300')-F('0.010')-j-idle
    b=e+q+F('0.10')
    require(cmin>140 and cmax<165 and e<F('0.0003') and idle<F('0.0254'),'read bounds')
    require(r>F('1.929') and b<F('0.879'),'port')
    require(cmin*F('0.008')>b and 2*r>cmax*F('0.017')+b,'saturated segment')
    print('PASS both lines targeting 1 V with the read storage sets',r,b)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('table',type=Path,help='ports.csv of the companion capacity package')
    check(parser.parse_args().table)
