#!/usr/bin/env python3
"""Check this package. The last line is PASS, or the command fails.

  python3 check.py                      file digests, write ledgers, refusals, margins (seconds)
  python3 check.py --lean               also the Lean proofs (Lean 4.19.0 on PATH or in LEAN)
  python3 check.py --card CARD --companion DIR
                                        also rebuild every write ledger from the model card

Needs Python 3.10+ and a C++17 compiler (c++ or CXX). No network, no installation, no model card
for the first two forms. Files go to build/ only. MODEL.md says where the card comes from.
"""
import sys
sys.dont_write_bytecode = True
import argparse
from contextlib import redirect_stdout
from hashlib import sha256
import io
import os
from pathlib import Path
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parent
if not __debug__ or sys.version_info < (3, 10):
    raise SystemExit('Use Python 3.10 or later without -O')


def digests():
    listed = {}
    for line in (ROOT/'SHA256SUMS').read_text().splitlines():
        digest, name = line.split('  ')
        listed[name] = digest
    skip = {'build', '.git'}
    found = {str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file()
             and p.relative_to(ROOT).parts[0] not in skip and p.name != '.DS_Store'
             and '__pycache__' not in p.parts} - {'SHA256SUMS'}
    if found != set(listed):
        raise SystemExit('file list differs: '+', '.join(sorted(found ^ set(listed))))
    for name, digest in listed.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise SystemExit('changed file '+name)
    print('PASS digests,', len(listed), 'files')


def refusals(work):
    """Damaged ledgers must be rejected, each for the expected reason."""
    sys.path.insert(0, str(ROOT/'write'))
    from audit import receipt
    evidence = ROOT/'write/evidence'
    good = (evidence/'write.ledger').read_text().splitlines()
    levels = (evidence/'write.levels').read_text()

    def upward(row):
        j = next(j for j in range(6, len(row), 2) if int(row[j]) > 0)
        row[j+1] = '-5000'
    cases = [('drift', 1, upward),
             ('readout', 2, lambda row: row.__setitem__(2, '500')),
             ('band', -1, lambda row: row.__setitem__(1, row[2]))]
    for why, index, change in cases:
        lines = good.copy()
        row = lines[index].split()
        change(row)
        lines[index] = ' '.join(row)
        folder = work/('damaged-'+why)
        folder.mkdir()
        (folder/'write.levels').write_text(levels)
        (folder/'write.ledger').write_text('\n'.join(lines)+'\n')
        try:
            with redirect_stdout(io.StringIO()):
                receipt(folder, 'write')
        except ValueError as error:
            if str(error) != why: raise
        else:
            raise SystemExit('a damaged ledger was accepted: '+why)
    print('PASS refusals,', len(cases), 'damaged ledgers rejected')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--lean', action='store_true')
    parser.add_argument('--card', type=Path)
    parser.add_argument('--companion', type=Path, help='checkout of sram-hold-charge-certificate')
    args = parser.parse_args()
    if bool(args.card) != bool(args.companion):
        parser.error('--card and --companion belong together')
    began = time.monotonic()
    digests()
    (ROOT/'build').mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix='run-', dir=ROOT/'build'))
    refusals(work)
    replay = [sys.executable, '-B', str(ROOT/'write/replay.py')]
    jobs = {
        'write ledgers'+(' and Lean' if args.lean else ''):
            [*replay, str(work/'ledger'), '--part', 'lean' if args.lean else 'ledger'],
        'half-select with the read bounds':
            [sys.executable, '-B', str(ROOT/'write/other.py'), str(ROOT/'margins/data/ports.csv')],
        'margins': [sys.executable, '-B', str(ROOT/'margins/margins.py'), str(work/'margins')],
    }
    if args.card:
        jobs['write ledgers from the model card'] = [
            *replay, str(work/'card'), '--part', 'device', '--card', str(args.card.resolve()),
            '--capacity', str(args.companion.resolve()/'capacity')]
    running = {}
    for name, command in jobs.items():
        log = (work/(name.replace(' ', '-')+'.log')).open('w+')
        running[name] = (subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, cwd=ROOT), log)
    failed = []
    for name, (process, log) in running.items():
        code = process.wait()
        log.seek(0)
        text = log.read()
        log.close()
        if code or not text.rstrip().splitlines()[-1].startswith('PASS'):
            failed.append(name)
            print('FAILED', name, '\n'+text[-3000:])
            continue
        if name == 'margins': print(text.rstrip())
        else: print('PASS', name)
    if not args.lean: print('not run: Lean (use --lean)')
    if not args.card: print('not run: device intervals from the model card (use --card, see MODEL.md)')
    print('details in', work.relative_to(ROOT), '- %.0f s' % (time.monotonic()-began))
    if failed: raise SystemExit('FAILED: '+', '.join(failed))
    print('PASS')


if __name__ == '__main__':
    main()
