"""Check the public integer ledger, including the lower-time sum, and emit a Lean instance."""
from fractions import Fraction as Q
from pathlib import Path
import argparse

NF = 24
ROOT = Path(__file__).resolve().parent

def require(test, msg):
    if not test:
        raise ValueError(msg)

def receipt(directory, tag, verbose=True):
    trap = tag == 'trap'
    seq = [list(map(int, r.split())) for r in (directory/(tag+'.levels')).read_text().splitlines()]
    entries = [r.split() for r in (directory/(tag+'.ledger')).read_text().splitlines()]
    slack, low, high, step, voltage, n = map(int, entries.pop(0))
    require(slack > 0 and high+low == 1000 and 0 < step <= 50, 'inverse')
    require(len(seq) == (1 if trap else n+3) and all(len(q)==NF for q in seq), 'shape')
    if trap:
        require(n == 0 and 100 <= voltage < 700, 'trap mode')
        pairs = [('trap', seq[0], seq[0])]
    else:
        require(n > 0 and 0 <= voltage <= 300, 'write mode')
        guard, memory, *path = seq
        require(guard == path[0] and all(guard[j]==guard[j^1] for j in range(NF)), 'exchange')
        require(all(z <= y <= x for x,y,z in zip(guard,memory,path[-1])), 'handoff')
        pairs = [('free',guard,guard), ('stored',memory,memory)]
        pairs.extend((str(i),a,b) for i,(a,b) in enumerate(zip(path,path[1:])))
        pairs.append(('end',path[-1],path[-1]))
    count = 0
    minimum = 10**10
    peaks = []
    volts = {}
    for name, a, b in pairs:
        row = entries.pop(0)
        require(row[0]==name and len(row)==6+2*NF,'record order')
        kept,h0,h1,l0,l1 = map(int,row[1:6])
        require(kept>0 and low<h0<=h1<high and low<l0<=l1<high,'boundary')
        volts[name]=(h0,l1)
        if name in ('trap','stored','end'):
            require(h0>500>l1,'readout')
        if verbose and name in ('free','stored','end','trap'):
            print(name,'records',kept,'H',h0,h1,'L',l0,l1,'mV')
        caps = list(map(int,row[7::2]))
        peaks.append(caps)
        for k,h,contacts,peak in zip(a,b,map(int,row[6::2]),caps):
            require(0<=contacts<=kept and h<=k,'layer')
            require((contacts==0)==(peak==-100000000),'missing peak')
            margin = h-k-peak-(0 if trap else 5000)
            require(margin>=50,'drift')
            if contacts:
                minimum=min(minimum,margin)
                count+=contacts
    require(count>0,'no contacts')
    if verbose:
        print(tag,'N',n,'ps, low',voltage,'mV, chart step',step,'mV, diagonal >=',
              slack,'micro-fF, contacts',count,'margin >=',minimum,'nA')
    if not trap:
        key, start, stop = entries.pop(0)
        x,stop=int(start),int(stop)
        require(key=='early' and x<stop,'endpoints')
        delay=Q(0)
        for key, begin, end, rate in entries:
            v,y,r = map(int,(begin,end,rate))
            require(key=='band' and v==x<y<=stop and r>0,'band')
            delay+=Q(y-x,r)
            x=y
        require(x==stop,'band union')
        if verbose:
            print('first joint crossing lower bound',int(delay*1000),'fs (exact sum rounded down)')
    else:
        require(not entries,'trailing data')
    return seq,peaks,volts

def emit(file, main, trap):
    # Unit tests and proofs use the same translation from the decimal integer ledger.
    seq,peaks,volts = main
    guard,mem,*levels=seq
    n=len(levels)-1
    s=['import Receipt','namespace Write.Instance','set_option maxRecDepth 10000',
       'set_option maxHeartbeats 6000000']
    def level(var,q):
        s.append(f'def {var} : Level := entries {q}')
    def make_layer(name,k,h,v):
        s.append(f'def {name} : Layer := ⟨{k}, {h}, entries {v}⟩')
    for name,(high,low) in [('after',volts['stored']),('atEnd',volts['end']),('prior',trap[2]['trap'])]:
        s.append(f'def {name} : Bounds := ⟨{high}, {low}⟩')
        s.append(f'theorem {name}_sign : {name}.Good := by unfold Bounds.Good; decide +kernel')
    level('outer',guard)
    level('memory',mem)
    for i,q in enumerate(levels):
        level('k'+str(i),q)
    make_layer('free','outer','outer',peaks[0])
    make_layer('stored','memory','memory',peaks[1])
    for i in range(n):
        make_layer('c'+str(i),'k'+str(i),'k'+str(i+1),peaks[i+2])
    make_layer('last','k'+str(n),'k'+str(n),peaks[-1])
    s.append('def steps : List Layer := ['+', '.join('c'+str(i) for i in range(n))+']')
    s.extend([f'theorem length : steps.length = {n} := by decide +kernel',
      'theorem route : Plan outer steps memory := verified (by decide +kernel)',
      'theorem reuse : Weaker memory outer := fits_sound (by decide +kernel)',
      'theorem exchanged : Weaker (fun i => memory (partner i)) outer := fits_sound (by decide +kernel)',
      'theorem opening : free.Pass 5000 := sound (by decide +kernel)',
      'theorem preservation : stored.Pass 5000 := sound (by decide +kernel)',
      'theorem plateau : last.Pass 5000 := sound (by decide +kernel)',
      '''theorem result {R : Type} [LE R] [Add R] {a : Axis R} {x : State R}
    (ready : Inside a outer x)
    (tail : Segment a stored 50000 5000) (drive : Path a x steps (tail.x tail.start))
    (ledger : tail.Audit)
    (signs : ∀ t, tail.dom t → ∀ r, tail.occurs t r → r.kept 50000 memory → after.Covers r) :
    Inside a memory (tail.x tail.stop) ∧
      ∀ t, tail.dom t → ∃ r, tail.occurs t r ∧ Bit r :=
  Write.write route ready tail drive preservation ledger
    (fun t ht r hr h => Bounds.bit after_sign (signs t ht r hr h))'''])
    level('old',trap[0][0])
    make_layer('trapped','old','old',trap[1][0])
    s.extend(['theorem weak : trapped.Pass 0 := sound (by decide +kernel)',
        '''theorem adverse {R : Type} [LE R] [Add R] {a : Axis R}
    (s : Segment a trapped 0 0) (init : Inside a old (s.x s.start)) (ledger : s.Audit)
    (signs : ∀ t, s.dom t → ∀ r, s.occurs t r → r.kept 0 old → prior.Covers r) :
    ∀ t, s.dom t → ∃ r, s.occurs t r ∧ Bit r :=
  protectedBit s weak ledger init prior_sign signs''',
        '#print axioms result','#print axioms adverse','#print axioms length',
        '#print axioms exchanged','#print axioms atEnd_sign',
        '#print axioms opening','#print axioms plateau','#print axioms reuse',
        'end Write.Instance'])
    file.write_text('\n'.join(s)+'\n')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--evidence',type=Path,default=ROOT/'evidence')
    p.add_argument('--lean',type=Path,help='output Lean file')
    args=p.parse_args()
    pos=receipt(args.evidence,'write')
    neg=receipt(args.evidence,'trap')
    if args.lean:
        emit(args.lean,pos,neg)
    print('PASS ledger (device enclosure inputs assumed)')

if __name__=='__main__':
    main()
