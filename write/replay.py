"""Offline replay of the write certificate. Do not share a build made from the model card. No files are removed."""
import sys
sys.dont_write_bytecode = True
import os
from pathlib import Path
import subprocess
import re
import hashlib
import json
import argparse
from concurrent.futures import ThreadPoolExecutor
import resource
import time
from cooling import blocks
from halfcheck import both
from lag import pole
from config import TOP,STEP,LOW,LENGTH,WEAK,commands
from audit import require,receipt,emit
from driver import check as driver, restore
ROOT = Path(__file__).resolve().parent
E = ROOT/'evidence'
FLAGS = ['-std=c++17','-O1','-fno-fast-math','-ffp-contract=off']
MODULES = ['Write','Sequence','Receipt','Result','CoolA','CoolB','Cycle','Drive','Half','Lag']

def run(*args,cwd=ROOT,env=None):
    tick=time.monotonic()
    p=subprocess.run([str(x) for x in args],cwd=cwd,env=env,stdout=subprocess.PIPE,
                     stderr=subprocess.STDOUT,text=True)
    if p.returncode != 0:
        print(p.stdout[-2400:],file=sys.stderr)
        raise SystemExit(f'{Path(args[0]).name} exited {p.returncode}')
    print(Path(args[0]).name, '%.2f s'%(time.monotonic()-tick),flush=True)
    return p.stdout

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def build(args,task,out):
    base=args.capacity.resolve()
    src=base/'src'
    pins=json.loads((ROOT/'pins.json').read_text())
    for file,v in pins['files'].items():
        require(sha(base/file)==v,'companion file '+file)
    sys.path.insert(0,str(src))
    # Only use the original arithmetic verifier. Avoid importing this script
    # as the capacity module of the same name.
    import importlib.util
    spec=importlib.util.spec_from_file_location('base_replay',src/'replay.py')
    lib=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lib)
    compiler=lib.compiler()
    if task=='card':
        require(args.card and sha(args.card)==pins['card_sha256'],'wrong comparison card')
        run(compiler,*FLAGS,src/'card.cpp','-o',out/'card')
        print(run(out/'card',args.card.resolve(),out/'params.inc'),end='')
        lib.check_arithmetic(args.card,(out/'params.inc').read_text())
    else:
        run(compiler,*FLAGS,'-I',out,'-I',src,task+'.cpp','-o',out/task)

def device(out,tag):
    mode,tail=commands()[tag]
    print(tag,run(out/'device',mode,out/tag,1000-TOP,TOP,STEP,*tail),end='')

def compare(out,which,search=False):
    proof=out if search else E
    if which=='port':
        log=out/'port.ledger'
        text=run(out/'ports','search' if search else 'replay',out,TOP,STEP,LOW,
                 proof/'write.levels',proof/'idle.levels',log)
    else:
        trap=which=='trap'
        mode=('trap-search' if search else 'trap') if trap else ('search' if search else 'replay')
        log=out/(which+'.ledger')
        text=run(out/'check',mode,out,TOP,STEP,WEAK if trap else LOW,0 if trap else LENGTH,
                 proof/(which+'.levels'),log)
    print(text,end='')
    if not search:
        require(log.read_bytes()==(E/log.name).read_bytes(),which+' ledger mismatch')
    if which=='port':
        driver(log)
    else:
        # audit.py expects the levels next to the regenerated ledger.
        if not search:
            (out/(which+'.levels')).write_bytes((E/(which+'.levels')).read_bytes())
        receipt(out,which)

def ledger(out):
    for tag,v,n in [('write',LOW,LENGTH),('trap',WEAK,0)]:
        line=(E/(tag+'.ledger')).read_text().splitlines()[0].split()
        require(list(map(int,line[1:]))==[1000-TOP,TOP,STEP,v,n],'contract '+tag)
    x=(E/'port.ledger').read_text().splitlines()[0].split()
    require(list(map(int,x[1:4]))==[TOP,STEP,LOW],'driver contract')
    emit(out/'Result.lean',receipt(E,'write'),receipt(E,'trap'))
    require((out/'Result.lean').read_bytes()==(E/'Result.lean').read_bytes(),'Lean instance mismatch')
    driver(E/'port.ledger')
    restore(E)
    pole(E/'port.ledger')

def lean(out,tag):
    exe=os.environ.get('LEAN','lean')
    require('version 4.19.0,' in run(exe,'--version'),'use Lean 4.19.0')
    env=dict(os.environ,LEAN_NUM_THREADS='1',LEAN_PATH=str(out))
    name=tag+'.lean'
    if tag=='Half':
        block=(ROOT/name).read_text().split('-- HALF DATA\n')[1].split('-- END DATA')[0]
        require(block.splitlines()==both(E),'Lean half-select inputs')
    if tag=='Drive':
        rows=[r.split() for r in (E/'port.ledger').read_text().splitlines()]
        lines=[f'def {k} : Port := ⟨{", ".join(xs)}⟩' for k,*xs in rows[2:]]
        ext=list(map(int,rows[1][2:6]))
        vals=[ext[1]-ext[0],ext[3]-ext[2],*rows[0][4:6]]
        lines+=[f'def {k} : Int := {v}' for k,v in
                zip(('spanH','spanL','cellSlack','drainSlack'),vals)]
        block=(ROOT/name).read_text().split('-- PORT DATA\n')[1].split('-- END DATA')[0]
        require(block.splitlines()==lines,'Lean driver inputs')
    if tag in ('CoolA','CoolB'):
        data=dict(blocks(E))[tag]
        require((E/name).read_text()==data,'cooling instance mismatch')
        (out/name).write_text(data)
    elif tag!='Result':
        (out/name).write_bytes((ROOT/name).read_bytes())
    else:
        ledger(out)
    require(not re.search(r'\b(sorry|sorryAx|axiom|unsafe|native_decide|admit)\b',
                          (out/name).read_text()),'untrusted declaration')
    result=run(exe,'-j1','-DElab.async=false','-DwarningAsError=true','-o',tag+'.olean',
               name,cwd=out,env=env)
    print(result,end='')
    reports=set()
    for line in result.splitlines():
        m=re.fullmatch(r"'([^']+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)",line)
        require(m,'unexpected compiler output')
        if m[2]:
            require(set(m[2].split(', '))<={'propext','Classical.choice','Quot.sound'},'dependencies')
        reports.add(m[1])
    key={'Write':'Segment.barrier','Sequence':'write','Receipt':'verified','Result':'Instance.result',
         'CoolA':'Instance.checksCoolA','CoolB':'Instance.checksCoolB','Cycle':'Instance.repeated','Drive':'Drive.margins','Half':'Instance.halfSelected','Lag':'Drive.timing'}
    require('Write.'+key[tag] in reports,'missing proof report')

def main():
    modes=['card','device','check','ports','restore','sample','half',*commands(),'points','write','trap','port','return','both','ledger',*MODULES]
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('out',type=Path,help='build directory outside write/. Do not share a build made from the card')
    p.add_argument('--capacity',type=Path,help='original capacity directory')
    p.add_argument('--card',type=Path,help='reader-supplied PTM HP card')
    p.add_argument('--task',choices=modes,help='run a single stage with prerequisites already built')
    p.add_argument('--part',choices=['device','ledger','lean'],help='only the card part, only the ledgers, or ledgers and Lean')
    p.add_argument('--search',action='store_true',help='propose new levels in the build directory')
    args=p.parse_args()
    out=args.out.resolve()
    require(ROOT not in (out,*out.parents),'choose separate build path')
    out.mkdir(exist_ok=bool(args.task),parents=True)
    if args.task:
        tasks=[args.task]
    elif args.part:
        cut=modes.index('ledger')
        tasks={'device':modes[:cut],'ledger':['ledger'],'lean':modes[cut:]}[args.part]
    elif args.card:
        tasks=modes
    else:
        tasks=modes[modes.index('ledger'):]
    require(not args.search or args.task in ('trap','write','port'),'search requires one comparison task')
    def perform(t):
        print('Checking',t,flush=True)
        if t in MODULES:lean(out,t)
        elif t=='ledger':ledger(out)
        elif t=='points':
            print(run(out/'sample',out),end='')
        elif t=='both':
            log=out/'half.ledger'
            print(run(out/'half',out,E/'write.levels',E/'idle.levels',log),end='')
            require(log.read_bytes()==(E/log.name).read_bytes(),'half-select ledger mismatch')
            both(E)
        elif t=='return':
            log=out/'restore.ledger'
            print(run(out/'restore',out,TOP,STEP,E/'write.levels',E/'idle.levels',log).splitlines()[-1])
            require(log.read_bytes()==(E/'restore.ledger').read_bytes(),'restore ledger mismatch')
            restore(E)
        elif t in ('write','trap','port'):compare(out,t,args.search)
        elif t in commands():device(out,t)
        else:
            require(args.capacity,'--capacity required')
            build(args,t,out)
    # Stages inside one group do not depend on each other. Lean modules import
    # one another and stay serial.
    groups=[['card'],['device','check','ports','restore','sample','half'],list(commands()),
            ['points','write','trap','port','return','both']]
    with ThreadPoolExecutor(3) as pool:
        for group in groups:
            list(pool.map(perform,[t for t in tasks if t in group]))
    for t in tasks:
        if not any(t in group for group in groups):perform(t)
    peak=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    print('peak child RSS bytes',peak if sys.platform=='darwin' else 1024*peak)
    print('PASS',', '.join(tasks))
if __name__=='__main__':
    main()
