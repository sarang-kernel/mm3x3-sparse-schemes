"""t19.py -- Phase 19 tests (PREREG_phase19.md Section 7).  Run from the phase folder:  python t19.py SCRATCH
Prints DIGEST lines for the sources and binaries, one line per check, and T19_OK only if every check passed."""
import os, sys, json, random, subprocess, hashlib, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib18 as L
import lib19 as X

D18 = '/data/ruchita-v2/runs/P18_reduction_20261127'
ST = '/data/ruchita-v2/runs/P15_lib_20261122/campaign/phase10_search/states'
SB, SB24 = 621, 648
FAIL = []
NCHECK = [0]
B3, B3T, B5 = HERE + '/bin/exc19_3', HERE + '/bin/exc19_3t', HERE + '/bin/exc19_5'
PY = sys.executable


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def check(name, ok, info=''):
    NCHECK[0] += 1
    print(f"{'PASS' if ok else 'FAIL'} {name} {info}".rstrip(), flush=True)
    if not ok:
        FAIL.append(name)


def run(args, env=None):
    e = dict(os.environ)
    if env:
        e.update(env)
    r = subprocess.run(args, capture_output=True, text=True, env=e)
    return r.returncode, r.stdout + r.stderr


def states(fn, n=SB):
    b = open(fn, 'rb').read()
    return [b[i:i + n] for i in range(0, len(b), n)]


def summ(d):
    return json.load(open(d + '/summary.json'))


def returns_by_root(fn):
    b = open(fn, 'rb').read()
    d = {}
    for o in range(0, len(b), 4 + SB):
        d.setdefault(int.from_bytes(b[o:o + 4], 'little'), set()).add(b[o + 4:o + 4 + SB])
    return d


def x24_by_root(fn):
    b = open(fn, 'rb').read()
    d = {}
    n = 5 + SB24
    for o in range(0, len(b), n):
        d.setdefault(int.from_bytes(b[o:o + 4], 'little'), {})[b[o + 5:o + n]] = b[o + 4]
    return d


def img_of(path, p):
    return [tuple(tuple(int(x) % p for x in f) for f in pr) for pr in L.read_txt(path)]


def planted(Hs, kind):
    """(state, target tensor) built from R's image: t split into two products sharing two factors (kind 'split'), or replaced by
    x (x) y (x) c and x (x) y (x) (-c) (kind 'zero', whose merge has a zero factor); u removed; the target is the state's own sum."""
    st = L.from_canon(Hs[0])
    t = st[0]
    if kind == 'split':
        c1 = tuple(2 * x % 3 for x in t[2])
        new = [st[k] for k in range(2, 23)] + [(t[0], t[1], c1), (t[0], t[1], c1)]
    else:
        new = [st[k] for k in range(2, 23)] + [t, (t[0], t[1], tuple((-x) % 3 for x in t[2]))]
    tg = [0] * 729
    for (a, b, c) in new:
        for i in range(9):
            if a[i]:
                for j in range(9):
                    if b[j]:
                        for k in range(9):
                            tg[81 * i + 9 * j + k] = (tg[81 * i + 9 * j + k] + a[i] * b[j] * c[k]) % 3
    return new, tg


def main():
    scr = sys.argv[1]
    if os.path.exists(scr):
        print('scratch folder exists')
        sys.exit(1)
    os.makedirs(scr)
    for f in ('exc19.c', 'lib19.py', 'lib18.py', 'q19.py', 't19.py', 'z19.py', 'bin/exc19_3', 'bin/exc19_3t', 'bin/exc19_5', 'inputs/R_p3.txt',
              'inputs/R_p5.txt', 'inputs/Smirnov_p3.txt', 'inputs/LaneA_p3.txt', 'inputs/C235e_p3.txt', 'inputs/ClassD_p3.txt'):
        print(f'DIGEST {f} {sha(HERE + "/" + f)}')
    t0 = time.time()
    # T1 regression against Phase 18's fbp.c lists (p = 3 and p = 5)
    for name, b, inp, ref, n in (('R', B3, 'R_p3', D18 + '/work/q1_R_p3/states.bin', 972), ('Smirnov', B3, 'Smirnov_p3', D18 + '/work/q1_Smirnov_p3/states.bin', 26244),
                                 ('R_p5', B5, 'R_p5', D18 + '/work/q1_R_p5/states.bin', 28125)):
        d = f'{scr}/t1_{name}'
        os.makedirs(d)
        rc, out = run([b, 'close', '-', f'{HERE}/inputs/{inp}.txt', d, '0', '10000000', '137'])
        A = set(states(d + '/add.bin'))
        Bs = set(states(ref))
        check(f'T1 regression {name}', rc == 0 and summ(d)['status'] == 'CLOSED' and len(A) == n and A == Bs, f'{len(A)} vs {len(Bs)}')
    # T1b the pinned image files are the images of the pinned integer starts
    ok = True
    for nm, f in (('R', 'R.txt'), ('Smirnov', 'Smirnov.txt'), ('LaneA', 'LaneA.txt'), ('C235e', 'C235e.txt'), ('ClassD', 'ClassD.txt')):
        s = L.read_txt(f'{ST}/{f}')
        for p in ((3, 5) if nm == 'R' else (3,)):
            okp, why, im = L.image_mod_p(s, p)
            ok = ok and okp and L.canon(im, p) == L.canon(img_of(f'{HERE}/inputs/{nm}_p{p}.txt', p), p)
    check('T1b pinned images', ok)
    H0 = f'{scr}/t1_R/add.bin'
    Hs = states(H0)
    # T2 Python agreement: returns and rank-24 layers, root 0 and 8 seeded roots (p = 3); root 0 and 3 seeded roots (p = 5)
    rng = random.Random(19)
    roots = [0] + rng.sample(range(1, len(Hs)), 8)
    for p, b, Hf, rts, cases in ((3, B3, H0, roots, ((0, 150), (1, 146), (2, 146))),):
        rf = f'{scr}/t2_roots_p{p}.bin'
        HH = states(Hf)
        open(rf, 'wb').write(b''.join(HH[i] for i in rts))
        for F, c24 in cases:
            d = f'{scr}/t2_p{p}_f{F}_c{c24}'
            os.makedirs(d)
            rc, out = run([b, 'expand', Hf, rf, '0', '1', d, '0', str(c24), str(F), '137', '4000000'], {'RETDUMP': '1', 'X24DISTINCT': '1'})
            C = returns_by_root(d + '/returns.bin')
            XL = x24_by_root(d + '/x24.bin')
            sm = summ(d)
            ok = rc == 0 and sm['status'] == 'CLOSED'
            nret = n24 = unsat = 0
            union = set()
            for qi, ri in enumerate(rts):
                rets, drop, seen = X.excursion(L.from_canon(HH[ri]), p, 0, c24, F)
                nret += len(rets)
                n24 += len(seen)
                union |= set(seen)
                unsat += (F == 0 and bool(seen)) or any(lv == F for lv in seen.values()) if F else bool(seen)
                ok = ok and not drop and rets == C.get(qi, set()) and seen == XL.get(qi, {})
            ok = ok and sm['roots_unsaturated'] == unsat and sm['x24_distinct'] == len(union) and sm['roots_active'] == sum(1 for qi in range(len(rts)) if XL.get(qi))
            check(f'T2 python agreement p={p} f={F} c24={c24}', ok, f'roots {len(rts)} returns {nret} rank-24 states {n24} distinct {len(union)} unsaturated {unsat}')
    H5 = f'{scr}/t1_R_p5/add.bin'
    HH5 = states(H5)
    r5 = [0] + random.Random(19).sample(range(1, len(HH5)), 3)
    rf = f'{scr}/t2_roots_p5.bin'
    open(rf, 'wb').write(b''.join(HH5[i] for i in r5))
    d = f'{scr}/t2_p5_f1_c146'
    os.makedirs(d)
    rc, out = run([B5, 'expand', H5, rf, '0', '1', d, '0', '146', '1', '137', '4000000'], {'RETDUMP': '1'})
    C, XL = returns_by_root(d + '/returns.bin'), x24_by_root(d + '/x24.bin')
    ok = rc == 0 and summ(d)['status'] == 'CLOSED'
    for qi, ri in enumerate(r5):
        rets, drop, seen = X.excursion(L.from_canon(HH5[ri]), 5, 0, 146, 1)
        ok = ok and not drop and rets == C.get(qi, set()) and seen == XL.get(qi, {})
    check('T2 python agreement p=5 f=1 c24=146', ok, f'roots {len(r5)}')
    # T3 plus identity: every plus move of 5 states
    ok, cnt = True, 0
    for ri in roots[:5]:
        for x in X.plus_moves(L.from_canon(Hs[ri]), 3):
            cnt += 1
            ok = ok and len(x) == 24 and L.valid_m(x, 3)
    check('T3 plus identity', ok, f'{cnt} moves')
    # T12 property (independent of lib19): with no cap, f = 1, every root is among its own returns
    rf = f'{scr}/t12_roots.bin'
    open(rf, 'wb').write(b''.join(Hs[i] for i in roots[:4]))
    d = f'{scr}/t12'
    os.makedirs(d)
    rc, _ = run([B3, 'expand', H0, rf, '0', '1', d, '0', '648', '1', '137', '4000000'], {'RETDUMP': '1'})
    C = returns_by_root(d + '/returns.bin')
    check('T12 roots return to themselves', rc == 0 and all(Hs[ri] in C.get(qi, set()) for qi, ri in enumerate(roots[:4])))
    # driver tests in a dry setting
    os.environ['DRY19'] = '1'
    os.environ['RES19'] = scr + '/res'
    os.environ['WORK19'] = scr + '/work'
    os.makedirs(scr + '/res')
    os.makedirs(scr + '/work')
    import q19
    # T4 shard invariance and T13 the whole H of R at L1 reproduced in Python
    r1, _, _ = q19.instance('t4w1', f'{HERE}/inputs/R_p3.txt', f'{scr}/t4w1', 3, 146, 1, 1, 1e18)
    r8, comp8, H8 = q19.instance('t4w8', f'{HERE}/inputs/R_p3.txt', f'{scr}/t4w8', 3, 146, 1, 8, 1e18)
    check('T4 shard invariance', r1['status'] == r8['status'] == 'CLOSED' and r1['h_sha256'] == r8['h_sha256'] and r1['h'] == 1801, f"{r1['h']} {r8['h']}")
    rs, _, _ = q19.instance('t4sat', f'{HERE}/inputs/R_p3.txt', f'{scr}/t4sat', 3, 139, 3, 4, 1e18)
    check('T4 saturated flags', rs['status'] == 'CLOSED' and rs['saturated'] is True and rs['h'] == 972 and r8['saturated'] is False,
          f"{rs['saturated']} {r8['saturated']}")
    stp, HP = X.closure(img_of(f'{HERE}/inputs/R_p3.txt', 3), 3, 146, 1)
    check('T13 Python closure of R at L1', stp == 'CLOSED' and q19.list_digest(HP) == r8['h_sha256'], f'{len(HP)} states')
    H = f'{scr}/t4w8/H.bin'
    ok, det = q19.reexpand(f'{scr}/t4w8', 3, 146, 1, 1e18)
    check('T11 re-expansion', ok is True, json.dumps(det))
    # T5 planted leads
    d = f'{scr}/t5a'
    os.makedirs(d)
    rc, _ = run([B3, 'close', '-', f'{HERE}/inputs/R_p3.txt', d, '0', '10000000', '139'])
    lt = img_of(d + '/lead.txt', 3) if os.path.exists(d + '/lead.txt') else None
    check('T5 planted lead (close, 139)', rc == 0 and summ(d)['status'] == 'LEAD' and lt is not None and L.support_m(lt) == 139)
    d = f'{scr}/t5b'
    os.makedirs(d)
    rc, _ = run([B3, 'expand', H0, H0, '0', '1', d, '0', '146', '1', '140', '4000000'])
    lt = img_of(d + '/lead.txt', 3) if os.path.exists(d + '/lead.txt') else None
    check('T5 planted lead (expand, 140)', rc == 0 and summ(d)['status'] == 'LEAD' and lt is not None and L.support_m(lt) == 140 and L.valid_m(lt, 3))
    # T6 planted rank drops (test build with a planted target tensor)
    for kind in ('split', 'zero'):
        st, tg = planted(Hs, kind)
        tgf = f'{scr}/t6_{kind}_tg.txt'
        open(tgf, 'w').write(' '.join(map(str, tg)))
        sf = f'{scr}/t6_{kind}.txt'
        L.write_modp(sf, st)
        hb = f'{scr}/t6_{kind}.bin'
        open(hb, 'wb').write(L.canon(st, 3))
        d = f'{scr}/t6c_{kind}'
        os.makedirs(d)
        rc, out = run([B3T, 'close', '-', sf, d, '0', '1000000', '0'], {'TG19': tgf})
        check(f'T6 planted rank drop, close, {kind}', rc == 0 and summ(d)['status'] == 'RANKDROP' and os.path.exists(d + '/rankdrop.txt'), out.strip()[-60:])
        d = f'{scr}/t6e_{kind}'
        os.makedirs(d)
        rc, out = run([B3T, 'expand', hb, hb, '0', '1', d, '0', '648', '1', '0', '4000000'], {'TG19': tgf})
        check(f'T6 planted rank drop, expand, {kind}', rc == 0 and summ(d)['status'] == 'RANKDROP' and summ(d)['rank_drops'] >= 1, out.strip()[-60:])
    rc, out = run([B3, 'close', '-', f'{scr}/t6_split.txt', f'{scr}/t6b', '0', '1000000', '137'])
    check('T6 production build refuses the planted state', rc == 1)
    # T7 truncation
    d = f'{scr}/t7a'
    os.makedirs(d)
    rc, _ = run([B3, 'expand', H0, H0, '0', '1', d, '0', '146', '1', '137', '10'])
    d2 = f'{scr}/t7b'
    os.makedirs(d2)
    rc2, _ = run([B3, 'close', '-', f'{HERE}/inputs/R_p3.txt', d2, '0', '100', '137'])
    check('T7 truncation', rc == 0 and rc2 == 0 and summ(d)['status'] == 'TRUNCATED' and summ(d2)['status'] == 'TRUNCATED')
    # T8 budget
    r, _, _ = q19.instance('t8', f'{HERE}/inputs/R_p3.txt', f'{scr}/t8', 3, 150, 2, 4, q19.METER.total() + 1.0)
    check('T8 budget', r['status'] == 'BUDGET', r['status'])
    # T9 refused inputs
    b = bytearray(open(H0, 'rb').read())
    b[5] = (b[5] + 1) % 3
    open(f'{scr}/t9_mut.bin', 'wb').write(bytes(b))
    b2 = bytearray(open(H0, 'rb').read()[:SB])
    b2[0:27], b2[27:54] = b2[27:54], b2[0:27]
    open(f'{scr}/t9_noncanon.bin', 'wb').write(bytes(b2))
    open(f'{scr}/t9_root.bin', 'wb').write(open(H, 'rb').read()[-SB:])
    for dd in (f'{scr}/t9x', f'{scr}/t9y', f'{scr}/t9z'):
        os.makedirs(dd)
    for nm, args in (('mutated H', [B3, 'close', f'{scr}/t9_mut.bin', '-', f'{scr}/t9x', '0', '10', '137']),
                     ('non-canonical', [B3, 'close', '-', f'{scr}/t9_noncanon.bin', f'{scr}/t9y', '0', '10', '137']),
                     ('root outside H', [B3, 'expand', H0, f'{scr}/t9_root.bin', '0', '1', f'{scr}/t9z', '0', '146', '1', '137', '10'])):
        rc, out = run(args)
        check(f'T9 refuses {nm}', rc == 1, out.strip()[-60:])
    # T10 inheritance (home set and flip component), partial order, resume
    ln = q19.Lane('T')
    ln.closed.append((3, 1, H8, 't4w8', 138, None))
    ln.comps.append((3, comp8, 'R'))
    ln.results[('R', 3, 1)] = dict(status='CLOSED', instance='t4w8', min_support=138)
    ln.results[('R', 3, 2)] = dict(status='TRUNCATED', instance='x')
    allH = states(H)
    out1 = ln.ladder('probe_h', 'c62', 3, L.from_canon(allH[1500]), [(1, 1, 146)])
    out2 = ln.ladder('probe_c', 'c62', 3, L.from_canon(allH[100]), [(1, 1, 146), (2, 2, 146), (3, 3, 146)])
    rows = [json.loads(l) for l in open(scr + '/res/q19_q1_T.jsonl')]
    st = [(r['start'], r['rung'], r['status'], r.get('rule')) for r in rows]
    check('T10 inheritance', out1 == out2 == 'DONE' and st == [('probe_h', 1, 'INHERITED', 'home set'), ('probe_c', 1, 'INHERITED', 'flip component'),
                                                              ('probe_c', 2, 'SAME_AS_PARENT', None), ('probe_c', 3, 'SKIPPED_DOMINATED', None)], str(st))
    # flagged parent: the flag reaches inheriting rows under both rules
    lnf = q19.Lane('TF')
    lnf.closed.append((3, 1, H8, 't4w8f', 138, 'CONTROL_NOT_RUN'))
    lnf.comps.append((3, comp8, 'R'))
    lnf.results[('R', 3, 1)] = dict(status='CLOSED', instance='t4w8f', min_support=138, flag='CONTROL_NOT_RUN')
    lnf.ladder('fh', 'c62', 3, L.from_canon(allH[1500]), [(1, 1, 146)])
    lnf.ladder('fc', 'c62', 3, L.from_canon(allH[100]), [(1, 1, 146)])
    rowsf = [json.loads(l) for l in open(scr + '/res/q19_q1_TF.jsonl')]
    check('T10 flag reaches inheriting rows', [(r['status'], r.get('rule'), r.get('flag')) for r in rowsf] ==
          [('INHERITED', 'home set', 'CONTROL_NOT_RUN'), ('INHERITED', 'flip component', 'CONTROL_NOT_RUN')])
    ln2 = q19.Lane('T')
    ln2.ladder('probe_c', 'c62', 3, L.from_canon(allH[100]), [(1, 1, 146), (2, 2, 146), (3, 3, 146)])
    rows2 = [json.loads(l) for l in open(scr + '/res/q19_q1_T.jsonl')]
    check('T10 resume keeps final rows', len(rows2) == len(rows))
    # T18 rerun of an interrupted instance in a new folder; the last final row is the result
    ln3 = q19.Lane('R3')
    inst = 'R3_Q1_rr_p3_L1'
    os.makedirs(f'{scr}/work/{inst}')
    ln3.write(dict(key='Q1:rr:p3:1', question='Q1', instance=inst, start='rr', p=3, rung=1, status='STOP'))
    ln3 = q19.Lane('R3')
    out = ln3.ladder('rr', 'R', 3, img_of(f'{HERE}/inputs/R_p3.txt', 3), [(1, 1, 146)])
    rows = [json.loads(l) for l in open(scr + '/res/q19_q1_R3.jsonl')]
    check('T18 interrupted instance rerun', out == 'DONE' and rows[-1]['status'] == 'CLOSED' and rows[-1]['work'].endswith('_rerun1') and rows[-1]['h'] == 1801)
    # T19 a pinned image that disagrees with its integer start halts
    os.makedirs(scr + '/inputs_bad')
    for nm in ('R_p3', 'Smirnov_p3'):
        open(f'{scr}/inputs_bad/{nm}.txt', 'w').write(open(f'{HERE}/inputs/{"Smirnov_p3" if nm == "R_p3" else "R_p3"}.txt').read())
    q19.INPUTS = scr + '/inputs_bad'
    ln4 = q19.Lane('R4')
    o4 = ln4.named('R', 'R', 3, [(1, 1, 146)])
    halted = os.path.exists(scr + '/res/HALT')
    q19.INPUTS = HERE + '/inputs'
    rows = [json.loads(l) for l in open(scr + '/res/q19_q1_R4.jsonl')]
    check('T19 input mismatch halts', o4 == 'HALT' and halted and rows[-1]['status'] == 'INPUT_MISMATCH')
    os.remove(scr + '/res/HALT')
    # T20 a failed re-expansion gives CONTROL_FAILED and HALT, and no inheritance source
    real = q19.reexpand
    q19.reexpand = lambda *a, **k: (False, dict(new=1))
    ln5 = q19.Lane('R5')
    o5 = ln5.ladder('cf', 'R', 3, img_of(f'{HERE}/inputs/R_p3.txt', 3), [(1, 1, 146)])
    q19.reexpand = real
    rows = [json.loads(l) for l in open(scr + '/res/q19_q1_R5.jsonl')]
    check('T20 failed control', o5 == 'HALT' and rows[-1]['status'] == 'CONTROL_FAILED' and os.path.exists(scr + '/res/HALT') and not ln5.closed)
    os.remove(scr + '/res/HALT')
    # T21 process count
    n, by = q19.our_processes()
    check('T21 process count', isinstance(n, int) and n >= 1 and sum(by.values()) == n, json.dumps(by)[:150])
    # T14 driver lead path (LEAD threshold 140, subprocess with its own constants)
    code = ("import q19, lib18 as L, json, os; ln = q19.Lane('A'); img = [tuple(tuple(int(x) %% 3 for x in f) for f in pr) for pr in L.read_txt(%r)];"
            " print(json.dumps(dict(out=ln.ladder('R', 'R', 3, img, [(1, 1, 146)]), blocked=q19.blocked())))") % (HERE + '/inputs/R_p3.txt',)
    os.makedirs(scr + '/res14')
    rc, out = run([PY, '-c', code], {'DRY19': '1', 'LEAD19': '140', 'RES19': scr + '/res14', 'WORK19': scr + '/work14', 'PYTHONPATH': HERE})
    try:
        o = json.loads(out.strip().splitlines()[-1])
        rows = [json.loads(l) for l in open(scr + '/res14/q19_q1_A.jsonl')]
        lf = [n for n in os.listdir(scr + '/res14') if n.startswith('LEAD_')]
        ok = o['out'] == 'LEAD' and o['blocked'] == 'LEAD_FILE' and rows[-1]['status'] == 'LEAD' and rows[-1]['saved'] and len(lf) == 1
    except Exception as e:
        ok, o = False, str(e) + out[-300:]
    check('T14 driver lead path', ok, str(o)[:200])
    # T17 saturation flag: no plus move within c24 = 139 (saturated, the same at f = 3 and f = 5); at c24 = 140 root 0 is not saturated
    rf = f'{scr}/t17_root.bin'
    open(rf, 'wb').write(Hs[0])
    res17 = {}
    for F, c24 in ((3, 139), (5, 139), (3, 140)):
        d = f'{scr}/t17_f{F}_c{c24}'
        os.makedirs(d)
        rc, _ = run([B3, 'expand', H0, rf, '0', '1', d, '0', str(c24), str(F), '137', '4000000'], {'RETDUMP': '1'})
        s = summ(d)
        res17[(F, c24)] = (rc, s['status'], s['roots_unsaturated'], open(d + '/x24.bin', 'rb').read(), open(d + '/returns.bin', 'rb').read())
        if c24 == 140:
            rets, drop, seen = X.excursion(L.from_canon(Hs[0]), 3, 0, 140, 3)
            agree140 = seen == x24_by_root(d + '/x24.bin').get(0, {}) and rets == returns_by_root(d + '/returns.bin').get(0, set())
    a1, a2, a3 = res17[(3, 139)], res17[(5, 139)], res17[(3, 140)]
    check('T17 saturation flag', a1[:3] == (0, 'CLOSED', 0) and a2[:3] == (0, 'CLOSED', 0) and a1[3:] == a2[3:] and a3[:3] == (0, 'CLOSED', 1) and agree140,
          f'unsaturated at 140: {a3[2]}')
    # T16 integer-side check over Z[1/2] (unit scalars) against H(R; 2, 146), and the non-unit probe
    r2, _, _ = q19.instance('t16', f'{HERE}/inputs/R_p3.txt', f'{scr}/t16', 3, 146, 2, 8, 1e18)
    H2 = f'{scr}/t16/H.bin'
    zo = f'{scr}/z19_unit.json'
    rc, out = run([PY, HERE + '/z19.py', f'{ST}/R.txt', H2, '2', '146', '6000', '19', zo])
    zu = json.load(open(zo)) if os.path.exists(zo) else {}
    check('T16 integer excursions (unit scalars)', rc == 0 and r2['status'] == 'CLOSED' and zu.get('ok') is True,
          json.dumps({k: zu.get(k) for k in ('trials', 'checked_trials', 'checked_steps', 'returned_by_reduction', 'returned_by_flip',
                                             'excluded_trials', 'overcap_trials', 'plus_pm1', 'plus_units6')}))
    zo = f'{scr}/z19_probe.json'
    rc, out = run([PY, HERE + '/z19.py', f'{ST}/R.txt', H2, '2', '146', '2000', '19', zo, 'probe'])
    zp = json.load(open(zo)) if os.path.exists(zo) else {}
    check('T16 non-unit probe: every checked trial is a split outside the enumerated moves', rc == 0 and zp.get('ok') is True,
          json.dumps({k: zp.get(k) for k in ('trials', 'checked_trials', 'split_steps', 'excluded_trials', 'overcap_trials')}))
    print(f'elapsed {time.time() - t0:.0f} s')
    if FAIL:
        print('T19_FAILED ' + ' '.join(FAIL))
    else:
        print(f'T19_OK checks {NCHECK[0]}')


if __name__ == '__main__':
    main()
