"""How far may the certified current intervals widen before each guarantee is lost?

usage: python3 margins.py BUILD [--write]

Recomputes every line of results/margins.csv from data/ with exact fractions. BUILD is a
directory for one compiled helper (response.cpp, C++17). No model card is needed.
"""
import csv, os, shutil, subprocess, sys
from decimal import Decimal
from pathlib import Path
from tolerances import *
from taps import static
from filters import Circuit, Box, source, area, show

HEAD = ['case', 'statement', 'limit_percent', 'endpoint', 'limiter', '5%', '10%', '20%', 'limit_fraction']
FLAGS = ['-std=c++17', '-O2']


def record(label, text, test, extra=()):
    x, kind, name = test.bound()
    assert x is not None and kind in ('open', 'closed'), (label, kind, name)
    yes = ['yes' if test.passes(Q(e, 100)) else 'no' for e in (5, 10, 20)]
    return [label, text, pct(x), kind, name, *yes, str(x)]


def lumped(a):
    q = Q
    yield 'L4', '1-4 rows, 3.300 mA, 50/24 ps', a.lump(4, q('3.300'))
    yield 'M5', '5 rows that do not all store the same bit, 3.300 mA, 50/24 ps', a.lump(5, q('3.300'), 50, 24, True)
    yield 'L8', '1-8 rows, 6.213 mA, 50/24 ps', a.lump(8, q('6.213'))
    yield 'M9', '9 rows that do not all store the same bit, 6.213 mA, 51/25 ps', a.lump(9, q('6.213'), 51, 25, True)
    yield 'X5', 'one adverse 5-row input breaks the guard by 434 ps, any policy capped at 3.300 mA', a.adverse(5, 434, 90, q('3.300'))[0]
    yield 'X9', 'one adverse 9-row input breaks the guard by 10450 ps, any policy capped at 6.213 mA', a.adverse(9, 10450, 90, q('6.213'))[0]
    yield 'X4far', 'one adverse 4-row input at the far tap, 160 ohm, 45 fF, breaks the guard by 160 ps', a.adverse(4, 160, 45, q('2.5'), True)[0]
    yield 'D4', 'changed design: 1-4 rows, 3.45 mA, 50/24 ps', a.lump(4, q('3.45'))
    yield 'D8', 'changed design: 1-8 rows, 6.85 mA, 55/25 ps', a.lump(8, q('6.85'), 55, 25)


def controls(a):
    """Cases that must be refused, so that the tests are seen to bite."""
    assert not a.lump(8, Q('6.213'), 49).passes(0)
    assert not a.lump(8, Q('6.213'), 50, 23).passes(0)
    assert not a.lump(9, Q('6.213'), 50, 24, True).passes(0)
    assert not a.lump(5, Q('3.300')).passes(0)
    assert not a.lump(4, Q('3.100')).passes(0)
    for D, k, cap in ((433, 5, '3.300'), (10449, 9, '6.213')):
        assert not a.adverse(k, D, 90, Q(cap))[0].passes(0)
    assert a.adverse(5, 434, 90, Q('3.300'))[0].tests[-1][1] == Q('.14018905982555553')


def filtered(a, build):
    program = build/'response'
    cxx = os.environ.get('CXX', 'c++')
    if not shutil.which(cxx):
        raise SystemExit('NOT CHECKED: a C++17 compiler is needed (set CXX)')
    subprocess.run([cxx, *FLAGS, str(HERE/'response.cpp'), '-o', str(program)], check=True)
    d4 = dict(N=32, m=Q('3.45'), c=55+32*a.slope[0], C=55+32*a.slope[1])
    cases = [
        ('T1d', '1-4 rows, two taps, 3.300 mA, 80/40 ps, fixed delay up to 1 ps', 'delay', Q(1), {}, [1], None),
        ('T1p', '1-4 rows, two taps, 3.300 mA, 80/40 ps, pole up to 1.08 ps', 'pole', Q('1.08'), {}, [0], None),
        ('T2p', '1-4 rows, two taps, 3.300 mA, 80/40 ps, pole up to 2 ps', 'pole', Q(2), {}, [0], (Q('.03023'), Q('.03022'))),
        ('D2p', 'changed design: 1-4 rows, 32+32 cells, 55 fF per half, 3.45 mA, 80/40 ps, pole up to 2 ps', 'pole', Q(2), d4, [0], None),
        ('D1d', 'changed design: 1-4 rows, 32+32 cells, 55 fF per half, 3.45 mA, 80/40 ps, fixed delay up to 1 ps', 'delay', Q(1), d4, [1], None),
    ]
    for label, text, kind, T, change, modes, knots in cases:
        x = Circuit(**change)
        assert (a.slope[0] >= Q('.7977') and a.slope[1] <= Q('.8623')) and (x.C <= x.g*x.c or x.N == 36)
        t = source(a, x.N, x.m, Q('.05'))
        w = knots[0] if knots else t.bound()[0]
        assert 0 <= w <= t.bound()[0]
        box = Box(a, x, w)
        assert box.mu >= 0
        high, h, r = box.rise_high(T, kind)
        early, q, _ = box.early(T, kind)
        for part in (high, box.return_guard(), early):
            t.tests += part.tests
        parts = box.pole(T) if kind == 'pole' else box.delay(T)
        if knots:
            # Freeze every enclosure at the upper knot. Only the post-crossing
            # excess moves, along a chord that dominates it.
            mu = Box(a, x, knots[1]).mu
            for _, k, l, hh, tl, th, _, bank, J, cost, _ in parts:
                left = area(J, th, mu)
                slope = (cost-left)/(w-knots[1])
                t.add(f'exit k{k} rho{l}..{hh} T{tl}..{th}', bank-left+knots[1]*slope, slope)
            assert t.passes(knots[1])
        else:
            assert min(parts)[0] > 0
        t.add('working envelope', w, 1, True)
        assert t.passes(0)
        late = Q(0)
        for mode in modes:
            rows = box.finite(program, mode, T)
            assert {z[2] for z in rows} == set(range(5))
            late = max(late, max(rows)[0])
        assert late < Q('2.8')
        print(f'  {label}: {len(parts)} exit cases, late reading {show(late)} < 2.8 fC', flush=True)
        yield label, text, t


def storage_faces():
    """Slack of every storage phase if the signed storage currents widen as well."""
    levels = []
    with supplied('levels.csv').open() as f:
        rows = csv.reader(f)
        assert next(rows) == ['pH', 'pL']+['K'+str(i) for i in range(17)]
        for x, y, *k in rows:
            assert abs(Q(x))+abs(Q(y)) == 1
            ks = [Q(float(s)) for s in k]
            assert all(u >= v for u, v in zip(ks, ks[1:]))
            levels.append(ks)
    assert len(levels) == 32
    speeds = {'selected': Q(0), 'ready': Q(0)}
    speeds.update({f'idle {j}': max(k[j]-k[j+1] for k in levels) for j in range(16)})
    t, seen = Tests(), set()
    for line in supplied('coverage.txt').read_text().splitlines():
        if ' drift_checks ' not in line: continue
        name = line.split(' kept ')[0].strip()
        if name not in speeds: continue      # the fast phases serve only the adverse inputs
        text = line.split(' min_margin ')[1].split()[0]
        # First round to eight significant digits, then subtract one last unit.
        measured = Q(text)
        text = format(float(text), '.8g')
        slack = Q(text)-Q(10)**(Decimal(text).adjusted()-7)
        assert 0 < slack <= measured and name not in seen
        seen.add(name)
        t.add(name, slack, slack+speeds[name]+Q('.005'))
    assert seen == set(speeds)
    # The conditional repairs of PROOF.md: recovery slowed by 1/(1-w), alone and with less noise.
    slow = Tests()
    for name, slack, _, _ in t.tests: slow.add(name, slack, slack+Q('.005'))
    assert Q('.00686') < slow.bound()[0] < Q('.00687')
    return t


def main(build, write):
    build.mkdir(parents=True, exist_ok=True)
    p = load()
    a = Data(p, 'end')
    controls(a)
    rows = [record(*x) for x in lumped(a)]
    rows.append(record('T0', '1-4 rows, two taps, 3.300 mA, 80/40 ps, instantaneous clamp', static(a)))
    rows.append(record('D0', 'changed design: 1-4 rows, 32+32 cells, 50 fF per half, 3.45 mA, 90/40 ps, instantaneous clamp',
                       static(a, Q('3.45'), 90, 40, N=32, c=50+32*a.slope[0], C=50+32*a.slope[1])))
    rows += [record(*x) for x in filtered(a, build)]
    rows.append(record('S', 'storage part of every case above except X5, X9 and X4far, if the signed storage currents widen as well', storage_faces()))
    file = HERE/'results/margins.csv'
    if write:
        file.parent.mkdir(exist_ok=True)
        with file.open('w') as f:
            csv.writer(f, lineterminator='\n').writerows([HEAD]+rows)
    with file.open() as f:
        assert list(csv.reader(f)) == [HEAD]+rows, 'results/margins.csv differs'
    for r in rows:
        print(f'  {r[0]:6}{r[2]:>14} %  {r[1]}')
    print('PASS margins,', len(rows), 'limits recomputed')


if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if x != '--write']
    if len(args) != 1: raise SystemExit(__doc__)
    main(Path(args[0]).resolve(), '--write' in sys.argv)
