"""t18_synth.py -- Phase 18 tests (27 November 2026).  Run in the phase folder after compiling bin/fbp3, bin/fbp5, bin/fbp7 and
bin/bfsdy12.  Prints one line per check and SYNTH18_OK when every check passes (exit 0), else SYNTH18_FAIL (exit 1)."""
import os, sys, json, shutil, subprocess, tempfile, random
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
import hashlib as _h
for _f in ('fbp.c', 'lib18.py', 'q18.py', 't18_synth.py', 't18_dry.sh', 'bfsdy12.c', 'bin/fbp3', 'bin/fbp5', 'bin/fbp7', 'bin/bfsdy12'):
    print('DIGEST', _f, _h.sha256(open(os.path.join(HERE, _f), 'rb').read()).hexdigest())
TW = os.path.join(HERE, 'dev', 't18work')
shutil.rmtree(TW, ignore_errors=True)
os.makedirs(TW + '/res'); os.makedirs(TW + '/work')
os.environ.update(DRY18='1', RES18=TW + '/res', WORK18=TW + '/work')
import lib18 as L
import q18 as Q

FAIL = []


def check(name, cond, info=''):
    print(('ok   ' if cond else 'FAIL ') + name + (f'  [{info}]' if info else ''))
    if not cond:
        FAIL.append(name)


def fbp(img, p, cap=0, maxs=10 ** 6, lead=137, dump=True):
    d = tempfile.mkdtemp(dir=TW)
    L.write_modp(d + '/start.txt', img)
    r = subprocess.run([Q.BIN[p], d + '/start.txt', d, str(cap), str(maxs), str(lead)], capture_output=True, text=True,
                       env=dict(os.environ, DUMP='1' if dump else '0'))
    s = json.load(open(d + '/summary.json')) if r.returncode == 0 else None
    return d, r.returncode, s


def flipped(st, p, idx=0):
    """the idx-th flip neighbour (in the order of lib18.neighbours) of a mod-p state with rank 23 and support above the start."""
    out = [c for c in L.neighbours(st, p) if len(c) == len(st)]
    return out[idx]


R = L.read_txt(Q.SRC['R'])
S = L.read_txt(Q.SRC['Smirnov'])
okR, _, R3 = Q.premise(R, 3)
okS, _, S3 = Q.premise(S, 3)
check('premise R p=3', okR and L.support_m(R3) == 138)
check('premise Smirnov p=3', okS and L.support_m(S3) == 139)

# 1-2 regression against flipbfs.c (Phase 6): sizes, edges, rank drops, minimum support of a new state
d, rc, s = fbp(R3, 3)
check('fbp3 R uncapped: 972 states, 12,960 edges, 0 rank drops, new-state minimum 139',
      rc == 0 and s['status'] == 'CLOSED' and s['size'] == 972 and s['edges'] == 12960 and s['rank_drops'] == 0 and s['min_support'] == 138 and s['min_support_new'] == 139, s and (s['size'], s['edges']))
keysR = L.read_states_bin(d + '/states.bin')
d2, rc, s2 = fbp(S3, 3)
check('fbp3 Smirnov uncapped: 26,244 states, 489,888 edges, 0 rank drops',
      rc == 0 and s2['status'] == 'CLOSED' and s2['size'] == 26244 and s2['edges'] == 489888 and s2['rank_drops'] == 0 and s2['min_support'] == 139, s2 and (s2['size'], s2['edges']))

# 3 the independent BFS agrees with fbp.c (sizes and list digests), uncapped and capped, p = 3, 5, 7
res, seen = L.bfs(R3, 3)
check('python BFS R p=3 equals fbp3 list', res['size'] == 972 and L.list_digest(seen) == L.list_digest(keysR) and res['rank_drops'] == 0)
for p, cap in ((3, 141), (5, 141), (7, 140), (5, 142)):
    okp, _, Rp = Q.premise(R, p)
    dp, rc, sp = fbp(Rp, p, cap=cap)
    resp, seenp = L.bfs(Rp, p, cap=cap)
    kp = L.read_states_bin(dp + '/states.bin')
    check(f'R p={p} cap {cap}: fbp{p} and python agree', okp and rc == 0 and sp['status'] == resp['status'] == 'CLOSED' and sp['size'] == resp['size']
          and L.list_digest(kp) == L.list_digest(seenp) and sp['rank_drops'] == resp['rank_drops'] and sp['overcap'] == resp['overcap'], (sp and sp['size'], resp['size']))
for p, cap in ((5, 141), (7, 141)):
    okp, _, Sp = Q.premise(S, p)
    dp, rc, sp = fbp(Sp, p, cap=cap)
    resp, seenp = L.bfs(Sp, p, cap=cap)
    kp = L.read_states_bin(dp + '/states.bin')
    check(f'Smirnov p={p} cap {cap}: fbp{p} and python agree', okp and rc == 0 and sp['size'] == resp['size'] and L.list_digest(kp) == L.list_digest(seenp), (sp and sp['size'], resp['size']))

# 4 closure checker: passes on the true list; fails on a removed state, a duplicate, a non-canonical state, a mutated state
c = L.check_closure(keysR, 3)
check('closure check passes on R list', c['ok'] and c['checked'] == 972, c)
k2 = keysR[:-1]
check('closure check fails with a state removed', not L.check_closure(k2, 3)['ok'])
check('closure check fails with a duplicate', not L.check_closure(keysR + keysR[:1], 3)['ok'])
st = L.from_canon(keysR[5])
bad = bytes(L.canon(st, 3))
bad = bad[:30] + bytes([(bad[30] + 1) % 3]) + bad[31:]
check('closure check fails with a mutated state', not L.check_closure(keysR[:5] + [bad] + keysR[6:], 3)['ok'])
# sampled file check agrees
cf = L.check_closure_file(d + '/states.bin', 3, 200)
check('sampled file closure check passes on R', cf['ok'] and cf['checked'] == 200 and cf['duplicates'] == 0, cf)

# 5 planted reducible pair: R with one product split into two sharing two factors (rank 24) -> every neighbour reduces
u, v, w = R3[0]
x = tuple(1 if e == 0 else 0 for e in range(9))
w1 = tuple((w[e] - x[e]) % 3 for e in range(9))
if not any(w1):
    x = tuple(1 if e == 1 else 0 for e in range(9)); w1 = tuple((w[e] - x[e]) % 3 for e in range(9))
split = [(u, v, w1), (u, v, x)] + list(R3[1:])
check('planted split is a scheme mod 3', L.valid_m(split, 3))
cs = L.check_closure([L.canon(split, 3)], 3)
check('closure check flags the planted reducible pair (rank drops)', cs['rank_drops'] > 0 and not cs['ok'], cs['rank_drops'])
dd, rc, _ = fbp(split, 3)
check('fbp rejects a start that is not rank 23', rc == 1)

# 6 positive control: a support-140 neighbour of R has R's component; lead rule fires below 140
n140 = [c for c in L.neighbours(list(R3), 3) if len(c) == 23 and L.support_m(c) == 140]
check('R has a support-140 flip neighbour', len(n140) > 0)
dp, rc, sp = fbp(n140[0], 3)
check('positive control: component of the 140 neighbour equals R component', rc == 0 and sp['size'] == 972 and L.list_digest(L.read_states_bin(dp + '/states.bin')) == L.list_digest(keysR))
dp, rc, sp = fbp(n140[0], 3, lead=139)
check('lead rule: start 140, LEAD 139 -> status LEAD with a state of support <= 139', rc == 0 and sp['status'] == 'LEAD' and os.path.exists(dp + '/lead.txt'))
dp, rc, sp = fbp(R3, 3, lead=138)
check('the start is never a lead: R with LEAD 138 closes', rc == 0 and sp['status'] == 'CLOSED' and sp['size'] == 972)
dp, rc, sp = fbp(R3, 3, maxs=100)
check('state limit: TRUNCATED at 100', rc == 0 and sp['status'] == 'TRUNCATED' and sp['size'] == 100)

# 6b rank-drop path of fbp.c (T6): a 24-product build on the planted split
for flag, name in (('-DSKIP_START_REDUCE', 'fbp3_r24'), ('', 'fbp3_r24s')):
    r = subprocess.run(['gcc', '-O2', '-DP=3', '-DR23=24'] + ([flag] if flag else []) + ['-o', TW + '/' + name, os.path.join(HERE, 'fbp.c')], capture_output=True, text=True)
    check(f'build {name}', r.returncode == 0, r.stderr[-200:])
d24 = tempfile.mkdtemp(dir=TW); L.write_modp(d24 + '/start.txt', split)
r = subprocess.run([TW + '/fbp3_r24', d24 + '/start.txt', d24, '0', '1000', '137'], capture_output=True, text=True)
s24 = json.load(open(d24 + '/summary.json'))
check('fbp3 (R23=24, start not reduced): RANKDROP at the first expansion', s24['status'] == 'RANKDROP' and s24['expanded'] == 0 and s24['rank_drops'] == 1 and os.path.exists(d24 + '/rankdrop.txt'), s24['status'])
d24 = tempfile.mkdtemp(dir=TW); L.write_modp(d24 + '/start.txt', split)
r = subprocess.run([TW + '/fbp3_r24s', d24 + '/start.txt', d24, '0', '1000', '137'], capture_output=True, text=True)
s24 = json.load(open(d24 + '/summary.json'))
check('fbp3 (R23=24): a reducible start is a RANKDROP before any expansion', s24['status'] == 'RANKDROP' and s24['size'] == 1 and s24['edges'] == 0, s24['status'])
res24, _ = L.bfs(split, 3, maxs=1000)
check('python BFS on the split reports rank drops', res24['rank_drops'] > 0)
check('reducible(): split yes, R no', L.reducible(split, 3) and not L.reducible(R3, 3))
check('closure check fails when the start is not in the list (full R list, Smirnov start key)', (lambda c: c['start_in_list'] is False and not c['ok'])(L.check_closure(keysR, 3, start_key=L.canon(S3, 3))))
check('closure check passes with the start in the list and recomputes the minimum 138', (lambda c: c['ok'] and c['start_in_list'] and c['min_support'] == 138)(L.check_closure(keysR, 3, start_key=L.canon(R3, 3))))
# CPU and memory limits of run_fbp
ok5, _, R5 = Q.premise(R, 5)
wd, status, summ, cpu, wall, rc, err = Q.run_fbp(R5, 5, 'tlim', 10 ** 6, 1, False)
check('run_fbp: a CPU limit of 1 s on R at p = 5 (uncapped, 10^6 states needed) gives TIMEOUT', ok5 and status == 'TIMEOUT', (status, rc))
wd, status, summ, cpu, wall, rc, err = Q.run_fbp(R3, 3, 'tmem', 10 ** 9, 60, False)
check('run_fbp: a state limit beyond the memory limit gives ERROR (alloc), never CLOSED or TRUNCATED', status == 'ERROR' and 'alloc' in err, (status, err[-40:]))

# 7 premise: a factor divisible by 3 -> not 3-primitive; denominators with 3 rejected; p = 5 accepted
R3x = [list(map(list, pr)) for pr in R]
R3x[0][0] = [Fraction(3) * a for a in R3x[0][0]]
R3x[0][2] = [a / 3 for a in R3x[0][2]]
R3x = [tuple(pr) for pr in R3x]
ok3, why3, _ = Q.premise(R3x, 3)
check('premise: a product rescaled by 3 and 1/3 is rejected at p=3 (p in a denominator)', not ok3 and why3 == 'p_in_denominator', why3)
R3y = [list(map(list, pr)) for pr in R]
R3y[0] = ([Fraction(3) * a for a in R3y[0][0]], R3y[0][1], R3y[0][2])
ok3, why3, _ = Q.premise([tuple(pr) for pr in R3y], 3)
check('premise: a non-scheme is rejected', not ok3 and why3 == 'not_an_exact_rank23_scheme', why3)
ok5, why5, _ = Q.premise(R3x, 5)
check('premise: the same scheme is accepted at p=5', ok5, why5)
# an exact scheme with a factor divisible by 3: u -> 3u, w -> w/3 is excluded above; u -> 3u, v -> v/3 keeps integrality only if v/3 integral
# planted: image_mod_p on an integral product with factor 3u' and the tensor divisible by 3
prod = ([Fraction(3), Fraction(0)] + [Fraction(0)] * 7, [Fraction(1)] + [Fraction(0)] * 8, [Fraction(1)] + [Fraction(0)] * 8)
ok, why, _ = L.image_mod_p([prod], 3)
check('image_mod_p flags a product divisible by 3', not ok and why == 'product_divisible_by_p', why)

# 8 dump checks: the Phase 10 dumps of the pilot pass; a mutated dump fails; a planted factor divisible by 3 fails
cd = L.check_dump_file(Q.ST + '/R_den8_cap142/dump.txt', 8, seen, 3)
check('Phase 10 dump R den 8 cap 142 maps into the component', cd['ok'] and cd['states'] == 2546, (cd['states'], cd['not_in_component']))
src = open(Q.ST + '/R_den8_cap142/dump.txt').read().split('\n')
tmpd = tempfile.mkdtemp(dir=TW)
lines = [l for l in src]
# mutate one coordinate of the second state's first product (line index 1 + 24 = 25)
toks = lines[25].split(); toks[0] = str(int(toks[0]) + 8); lines[25] = ' '.join(toks)
open(tmpd + '/m.txt', 'w').write('\n'.join(lines))
cm = L.check_dump_file(tmpd + '/m.txt', 8, seen, 3)
check('mutated dump state fails the dump check', not cm['ok'], (cm['not_in_component'], cm['not_primitive']))
lines = [l for l in src]
toks = lines[26].split(); toks = [str(int(t) * 3) for t in toks[:9]] + toks[9:]; lines[26] = ' '.join(toks)
open(tmpd + '/z.txt', 'w').write('\n'.join(lines))
cz = L.check_dump_file(tmpd + '/z.txt', 8, seen, 3)
check('planted factor divisible by 3 fails the dump check', not cz['ok'] and cz['not_primitive'] >= 1, cz['not_primitive'])
lines = [l for l in src]
toks = lines[25].split(); toks[0] = str(int(toks[0]) + 24); lines[25] = ' '.join(toks)
open(tmpd + '/e.txt', 'w').write('\n'.join(lines))
ce = L.check_dump_file(tmpd + '/e.txt', 8, seen, 3)
check('a change by 3 x den (same image) fails the exactness check', not ce['ok'] and ce['not_exact'] >= 1 and ce['not_in_component'] == 0, (ce['not_exact'], ce['not_in_component']))
check('the passing dump has no inexact state', cd['not_exact'] == 0)

# 9 hash of fbp.c equals lib18.hbytes (census skip rule)
import array
hs = array.array('Q'); hs.frombytes(open(d + '/hashes.bin', 'rb').read())
check('fbp hashes.bin equals lib18.hbytes of states.bin', len(hs) == 972 and all(L.hbytes(k) == h for k, h in zip(keysR, hs)))

# 10 parsers: collection .exp, hill, txt give exact schemes
first = json.loads(open(Q.HKS).readline())
sh = L.read_exp(first['exp'])
check('collection parser: first scheme exact rank 23', len(sh) == 23 and L.is_scheme_exact(sh), first['id'])
c62 = json.load(open(Q.CLASSES62))
nm = sorted(c62['schemes'])[0]
s62 = L.read_hill(c62['schemes'][nm]['scheme'])
check('hill parser: first of the 62 classes exact, support 138', L.is_scheme_exact(s62) and L.support(s62) == 138, nm)
for key in ('R_m5', 'varA', 'varB', 'LaneA', 'C235e', 'ClassD'):
    sk = L.read_txt(Q.SRC[key])
    check(f'txt parser: {key} exact rank 23', len(sk) == 23 and L.is_scheme_exact(sk), L.support(sk))

shutil.rmtree(TW, ignore_errors=True)
print('SYNTH18_OK' if not FAIL else 'SYNTH18_FAIL ' + ','.join(FAIL))
sys.exit(0 if not FAIL else 1)
