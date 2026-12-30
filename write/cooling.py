"""Translate the idle and return ledgers to two modest Lean modules."""
from pathlib import Path
from audit import require

def blocks(directory):
    rows=[list(map(int,row.split())) for row in (directory/'restore.ledger').read_text().splitlines()]
    r=list(map(int,(directory/'idle.levels').read_text().split()))
    m=list(map(int,(directory/'write.levels').read_text().splitlines()[1].split()))
    active=(directory/'port.ledger').read_text().splitlines()[1].split()
    require(rows[0]==m and active[0]=='idle' and len(rows)==111,'return inputs')
    for first,last,name,parent in [(0,27,'CoolA','Result'),(27,55,'CoolB','CoolA')]:
        v=[f'import {parent}','namespace Write.Instance','set_option maxRecDepth 10000',
           'set_option maxHeartbeats 6000000']
        if first==0:
            v.append('def off0 : Level := memory')
        else:
            v.append(f'def idle : Level := entries {r}')
            v.append(f'def quiet : Layer := ⟨idle, idle, entries {list(map(int,active[7::2]))}⟩')
            v.append('theorem idlePass : quiet.Pass 5000 := sound (by decide +kernel)')
            v.append('theorem storedReady : Weaker idle memory := fits_sound (by decide +kernel)')
            v.append(f'def idleBand : Bounds := ⟨{active[2]}, {active[5]}⟩')
            v.append('theorem idleSign : idleBand.Good := by unfold Bounds.Good; decide +kernel')
        for j in range(first,last):
            v.append(f'def off{j+1} : Level := entries {rows[2*j+2]}')
            v.append(f'def cool{j} : Layer := ⟨off{j}, off{j+1}, entries {rows[2*j+1][7::2]}⟩')
        seq='part'+name[-1]
        v.append(f'def {seq} : List Layer := ['+', '.join(f'cool{j}' for j in range(first,last))+']')
        end='off27' if first==0 else 'idle'
        v.append(f'theorem checks{name} : Plan off{first} {seq} {end} := verified (by decide +kernel)')
        v.append(f'theorem length{name} : {seq}.length = {last-first} := by decide +kernel')
        v.extend([f'#print axioms checks{name}',f'#print axioms length{name}','end Write.Instance'])
        yield name,'\n'.join(v)+'\n'

if __name__=='__main__':
    directory=Path(__file__).resolve().parent/'evidence'
    for name,text in blocks(directory):
        (directory/(name+'.lean')).write_text(text)
