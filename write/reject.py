"""Negative controls for the write-certificate replay. Run after replay.py with the card."""
from pathlib import Path
from contextlib import redirect_stdout
import argparse
import io
import subprocess

from audit import require,receipt,ROOT
from config import TOP,STEP,LOW,LENGTH

def run(out):
    e=ROOT/'evidence'
    src=(e/'write.levels').read_text().splitlines()
    def test(name,rows,why):
        path=out/('negative-'+name+'.levels')
        path.write_text('\n'.join(rows)+'\n')
        result=subprocess.run([str(out/'check'),'replay',str(out),str(TOP),str(STEP),
            str(LOW),str(LENGTH),str(path),str(out/'negative.ledger')],
            stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        require(result.returncode==1 and 'FAIL '+why in result.stdout,'unexpected decision '+name)
        print('Rejected',name,why)
    test('truncated',src[:-1],'level')
    changed=src.copy()
    altered=changed[0].split()
    altered[0]=str(int(altered[0])-1)
    changed[0]=' '.join(altered)
    test('exchange',changed,'asymmetric')
    # Omit all but the first and last level by spending one ps on the
    # entire excursion. Keep the number of rows and the two static tests.
    test('one-ps',src[:3]+[src[-1]]*LENGTH,'contact')
    d=out/'faults'
    d.mkdir(exist_ok=True)
    (d/'write.levels').write_bytes((e/'write.levels').read_bytes())
    ledger=(e/'write.ledger').read_text().splitlines()
    def bad_summary(label,idx,why,change):
        lines=ledger.copy()
        row=lines[idx].split()
        change(row)
        lines[idx]=' '.join(row)
        (d/'write.ledger').write_text('\n'.join(lines)+'\n')
        try:
            with redirect_stdout(io.StringIO()):
                receipt(d,'write')
        except ValueError as err:
            require(str(err)==why,'unexpected ledger refusal '+label)
            print('Rejected',label,why)
        else:
            raise ValueError('accepted damaged ledger '+label)
    def upward(row):
        j=next(j for j in range(6,len(row),2) if int(row[j])>0)
        row[j+1]='-5000'
    bad_summary('zero-margin',1,'drift',upward)
    bad_summary('half-supply',2,'readout',lambda row: row.__setitem__(2,'500'))
    bad_summary('missing-band',-1,'band',lambda row: row.__setitem__(1,row[2]))
    # The checker takes a directory of tables. Make an isolated directory
    # with only the damaged first input. Never change a valid table.
    table=(out/'n').read_text().splitlines()
    (d/'n').write_text('\n'.join(table[1:])+'\n')
    result=subprocess.run([str(out/'check'),'replay',str(d),str(TOP),str(STEP),
        str(LOW),str(LENGTH),str(e/'write.levels'),str(out/'negative.ledger')],
        stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    require(result.returncode==1 and 'FAIL coverage' in result.stdout,'coverage refusal')
    print('Rejected missing inverter box')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('out',type=Path)
    run(p.parse_args().out.resolve())
