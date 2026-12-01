"""t3queue.py -- run configurations one after another (one process at a time, so one core).
Usage: python t3queue.py ID1 ID2 ...   Log per configuration: out/<ID>.log; queue log: out/queue.log.
A configuration killed at the hard cap (23 min) gets a result line written here (outcome not_runnable, note)."""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t3lib as L  # noqa: E402

CAP = 23 * 60


def qlog(msg):
    with open(os.path.join(L.OUT, 'queue.log'), 'a', encoding='utf-8', newline='\n') as fh:
        fh.write(time.strftime('%H:%M:%S ') + msg + '\n')


def has_result(cid):
    try:
        with open(L.FRAG, encoding='utf-8') as fh:
            for line in fh:
                d = json.loads(line)
                if d.get('method_id') == cid and d.get('outcome') not in ('registered',):
                    return True
    except FileNotFoundError:
        pass
    return False


if __name__ == '__main__':
    stop = os.path.join(L.OUT, 'STOP')
    for cid in sys.argv[1:]:
        if os.path.exists(stop):
            qlog('STOP file present, queue ends before ' + cid)
            break
        if has_result(cid):
            qlog('skip %s (result line exists)' % cid)
            continue
        qlog('start ' + cid)
        t0 = time.time()
        with open(os.path.join(L.OUT, cid + '.log'), 'w', encoding='utf-8', newline='\n') as lg:
            try:
                rc = subprocess.run([sys.executable, '-u', os.path.join(HERE, 't3run.py'), cid], cwd=HERE, stdout=lg,
                                    stderr=subprocess.STDOUT, timeout=CAP).returncode
            except subprocess.TimeoutExpired:
                rc = 'killed at cap'
        qlog('end %s rc=%s wall=%.0f s' % (cid, rc, time.time() - t0))
        if not has_result(cid):
            L.frag_append(dict(track='submethod', method_id=cid, outcome='not_runnable', best_support=None,
                               best_rank=None, positive_control=dict(passed=False, what='run did not finish'),
                               cpu_seconds=None, schemes=[], verified=False, points=0,
                               files=['track3e/out/%s.log' % cid],
                               notes='runner ended without a result line (rc=%s, wall %.0f s); see log' % (
                                   rc, time.time() - t0)))
    qlog('queue finished')
