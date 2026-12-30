"""Optional finite-driver corollary. All comparisons are exact."""
from fractions import Fraction as F
import argparse
from pathlib import Path
from audit import require

def check(path, cap=F(33,10), delay=51, gain=100):
    rows = {}
    for line in path.read_text().splitlines():
        key,*vals = line.split()
        require(key not in rows, 'duplicate')
        rows[key] = list(map(int,vals))
    top,m,low,storage,drain,mn,mx = rows['chart']
    micro = 10**6
    require(storage>0 and 90*micro+64*drain>0,'coupled inverse')
    kept,h0,h1,l0,l1,*peaks = rows['idle']
    require(kept>0 and 1000-top<l0<=l1<500<h0<=h1<top,'idle chart')
    require(len(peaks)==48 and all(z<=-5050 for z in peaks[1::2]), 'idle contact')
    require(1000-top<mn<mx<top,'guard chart')
    idleH,idleL=[list(F(z,micro) for z in rows[key]) for key in ['idleH','idleL']]
    cmin=90+63*min(idleH[4],idleL[4])
    cmax=110+63*max(idleH[5],idleL[5])
    cross=63*max(idleH[6]*F(h1-h0,1000),idleL[6]*F(l1-l0,1000))
    idle=63*max(abs(p[i]) for p in (idleH,idleL) for i in (2,3))
    require(0<cmin<=cmax and cross>=0,'capacitance')
    def down(x):return str((x*10**6)//1)
    print('inversion micro-fF',storage,90*micro+64*drain,'idle',h0,h1,l0,l1)
    print('Cmin Cmax cross idle',cmin,cmax,cross,idle)
    delta=cap/gain
    center=F(low,2000)
    launch=F(41,1000)
    require(0<delta<launch<center and 0<center<F(1,10),'reference')
    for key in ['free','high','low']:
        q0,q1,i0,i1,*_=[F(z,micro) for z in rows[key]]
        load=idle+max(abs(i0),abs(i1))+F(1,100)
        cost=q1-q0+cross+F(1,10)
        width=(center if key=='low' else F(1,20))-max(delta,F(3,1000))
        headroom=cmin*width-cost
        print(key,'current slack nA',down(cap-load),'charge slack micro-fC',down(headroom))
        require(cmin*((center if key=='low' else F(1,20))-launch)>cost,'relaunch guard')
        require(q1>=q0 and cap>load and headroom>0,'line guard '+key)
        if key=='free':
            # To oppose the setup discharge a terminal must supply current.
            reverse=63*max(0,-idleH[2],-idleL[2])+max(0,-i0)+F(1,100)
            setup=cmax*(F(1003,1000)-center-delta)+cost
            print('setup slack micro-fC',down((cap-reverse)*delay-setup))
            require(delay*(cap-reverse)>setup,'setup')
            warm=53*(cap-reverse)-cmax*(1+launch-center-delta)-cost
            recovery=65*(cap-load)-cmax*(1-delta)-cost
            hold=cmin*(launch-delta)-cost
            print('later setup, restore, final hold slacks micro-fC',down(warm),down(recovery),down(hold))
            require(min(warm,recovery,hold)>0,'repeat')
    print('PASS finite driver',cap,'mA',gain,'mS',delay,'ps')

def restore(directory):
    memory=list(map(int,(directory/'write.levels').read_text().splitlines()[1].split()))
    idle=list(map(int,(directory/'idle.levels').read_text().split()))
    data=[list(map(int,row.split())) for row in (directory/'restore.ledger').read_text().splitlines()]
    require(len(data)==111 and len(idle)==len(memory)==24,'handoff size')
    require(all(len(k)==24 for k in data[::2]) and data[0]==memory,'start')
    require(all(t<=r<=m for t,r,m in zip(data[-1],idle,memory)),'return')
    total=0
    for j,rec in enumerate(data[1::2]):
        require(len(rec)==54 and rec[0]==j and rec[1]>0,'restore order')
        require(-440<rec[4]<=rec[5]<500<rec[2]<=rec[3]<1440,'restore logic')
        for k,h,ct,peak in zip(data[2*j],data[2*j+2],rec[6::2],rec[7::2]):
            require(h<=k and 0<=ct<=rec[1] and peak+5050+k-h<=0,'restore contact')
            require((ct==0)==(peak==-100000000),'restore peak')
            total+=ct
    print('PASS 55 ps storage return, contacts',total)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file',type=Path,nargs='?',default=Path(__file__).resolve().parent/'evidence/port.ledger')
    args=parser.parse_args()
    check(args.file)
    restore(args.file.parent)
