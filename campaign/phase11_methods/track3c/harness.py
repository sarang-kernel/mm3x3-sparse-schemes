"""harness.py (track3c) -- the helpers the parent slice-3 scripts import (evals, hks_pool, main), bound to the track3c engine.
main() is never called by the sub-method runner (run_config.py drives the parent functions directly)."""
import flipcore as fc


def evals(st, skip=None):
    out = []
    for mv in st.moves():
        if skip is not None and skip(mv):
            continue
        ev = st.eval(mv)
        if ev is not None:
            out.append((mv, ev))
    return out


def hks_pool(lo, hi):
    sup = fc.hks_supports()
    return [int(i) for i in range(len(sup)) if lo <= sup[i] <= hi]


def main(*a, **k):
    raise RuntimeError("use track3c/run_config.py")
