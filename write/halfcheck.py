"""Integer replay of the optional both-high extension."""
from audit import require

def both(directory):
    rows = [row.split() for row in (directory/'half.ledger').read_text().splitlines()]
    require(rows[0][0]=='half' and rows[1][0]=='drain','header')
    cell,drain=map(int,rows[0][1:])
    require(cell>0 and 90000000+64*drain>0,'half inverse')
    q0,q1,i0,i1=map(int,rows[1][1:])
    require(q0<=q1 and i0<=i1,'half port')
    data=[f'def halfCell : Int := {cell}', f'def halfDrain : Int := {drain}',
          f'def bothPort : Port := ⟨{q0}, {q1}, {i0}, {i1}, 0, 0, 0, 0⟩']
    # Only the charge and current projections of this port enter the test.
    k=list(map(int,rows[2]))
    m=list(map(int,(directory/'write.levels').read_text().splitlines()[1].split()))
    r=list(map(int,(directory/'idle.levels').read_text().split()))
    require(len(k)==len(m)==len(r)==24 and all(x<=y for x,y in zip(r,k)),'half entry')
    data.append(f'def halfSet : Level := entries {k}')
    n=(len(rows)-4)//2
    require(0<=n<=10 and len(rows)==4+2*n,'half step count')
    names=[]
    for i in range(n+1):
        row=rows[3 if i==0 else 2+2*i]
        require(row[0]==('same' if i==0 else str(i-1)) and len(row)==54,'half order')
        cnt,h0,h1,l0,l1=map(int,row[1:6])
        require(cnt>0 and -440<l0<=l1<500<h0<=h1<1440,'half memory')
        h=k if i==0 else list(map(int,rows[3+2*i]))
        require(len(h)==24,'half face count')
        peaks=list(map(int,row[7::2]))
        for a,b,c,p in zip(k,h,map(int,row[6::2]),peaks):
            require(b<=a and 0<=c<=cnt and p+5050+a-b<=0 and
                    (c==0)==(p==-100000000),'half drift')
        if i==0:
            data.append(f'def halfBand : Bounds := ⟨{h0}, {l1}⟩')
            data.append(f'def bothHigh : Layer := ⟨halfSet, halfSet, entries {peaks}⟩')
            last='halfSet'
        else:
            data.append(f'def hset{i} : Level := entries {h}')
            data.append(f'def hr{i} : Layer := ⟨{last}, hset{i}, entries {peaks}⟩')
            names.append(f'hr{i}')
            last=f'hset{i}'
        k=h
    require(all(y<=x for y,x in zip(k,m)),'half to memory')
    data.append('def releaseSteps : List Layer := ['+', '.join(names)+']')
    data.append('theorem bridgeTime : releaseSteps.length + 55 ≤ 65 := by decide +kernel')
    return data
