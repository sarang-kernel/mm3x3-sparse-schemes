"""t3smoke.py -- development smoke test: every configuration function for a few seconds (no fragment lines, schemes to a
scratch folder).  Usage: python t3smoke.py SECONDS [IDS...]"""
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['T3_FRAG'] = os.path.join(HERE, 'smoke', 'frag_smoke.jsonl')
os.environ['T3_SCHEMES'] = os.path.join(HERE, 'smoke', 'schemes')
os.environ['T3_OUT'] = os.path.join(HERE, 'smoke')
sys.path.insert(0, HERE)
import t3run  # noqa: E402

if __name__ == '__main__':
    sec = float(sys.argv[1])
    ids = sys.argv[2:] or list(t3run.CONFIGS)
    t3run.PS = t3run.L.PSWorker()
    t3run.L.start_pattern_keys()
    for cid in ids:
        for mode in ('control', 'scored'):
            t0 = time.time()
            try:
                rec, x = t3run.CONFIGS[cid]['fn'](cid + '_smoke', mode, sec, 1)
                s = rec.summary()
                print('SMOKE', cid, mode, 'ok', round(time.time() - t0, 1), 'landings', len(s['landings']),
                      'passed', x.get('control_passed'), str(x.get('stats'))[:300], flush=True)
            except Exception:  # noqa: BLE001
                print('SMOKE', cid, mode, 'ERROR', traceback.format_exc()[-1500:], flush=True)
    t3run.PS.close()
