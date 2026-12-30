"""Small reproducible search on the tables made by replay.py with the card."""
import argparse
from pathlib import Path
import subprocess
from audit import require
from config import TOP,STEP,LOW,WEAK

def scan(out):
    # The level search is untrusted. Check successes again without proposing.
    for n in [28,29,30,0]:
        corner = n==0
        trial = ['trap-search','trap'] if corner else ['search','replay']
        line = WEAK if corner else LOW
        witness=out/f'trial{n}.levels'
        log=out/f'trial{n}.ledger'
        print(('adverse invariant' if corner else f'{n} ps plateau'),line,'mV')
        for action in trial:
            p=subprocess.run([str(out/'check'),action,str(out),str(TOP),str(STEP),
                              str(line),str(n),str(witness),str(log)],
                             stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
            if n==28:
                require(p.returncode==1 and 'FAIL memory' in p.stdout,'unexpected 28 ps outcome')
                print('  no certificate, storage separation failed')
                break
            require(p.returncode==0 and 'PASS' in p.stdout,'search or replay failed')
            if action==trial[-1]:
                for row in p.stdout.splitlines():
                    if row.startswith(('stored ','end ','trap ')):
                        print(' ',row)
        if n==30 or corner:
            tag='trap' if corner else 'write'
            require(log.read_bytes()==(out/(tag+'.ledger')).read_bytes(),'changed comparison')
    print('PASS search controls')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('out',type=Path)
    scan(p.parse_args().out.resolve())
