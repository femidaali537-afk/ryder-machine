#!/usr/bin/env python3
"""🌙 NIGHTLY EVAL — REAL public held-out sets (roadmap #2, Step-1 baseline!).

Benches:
  sample_logic    — mera sample (sanity)
  gpqa_diamond    — GPQA-Diamond MCQ (100 items, mirror: ankner/gpqa)
  math500         — MATH-500 competition math (AIME was gated → honest swap)
  livecodebench   — LCB code: REAL stdin/stdout run → pass@1 + pass@4
  arcagi2         — ARC-AGI-2: program-synthesis, train100% gate → test pixel-match

Run: python3 nightly_eval.py   (history → eval_results.json, last50 rounds)
Engine ka auto-tick (campaign loop) bhi har2h EK bench round-robin chalata hai.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine  # noqa: E402

t0 = time.time()
res = {}


ARGS = [a.strip() for a in sys.argv[1:] if a.strip()]
SYS_ONLY = '--system-only' in ARGS
ONLY = set(a.lower() for a in ARGS if not a.startswith('--'))   # u63: python3 nightly_eval.py math500


def run(name, fn, gap=18):
    if ONLY and name.split('.')[0] not in ONLY:
        return
    if SYS_ONLY and not name.endswith('.system'):
        return
    print('▶', name, flush=True)
    s = time.time()
    try:
        r = fn()
        # cooldown-victim detect: score0 AND <5s = instant-empty (sab provider cooling) → ek retry
        if isinstance(r, dict) and r.get('ok') and r.get('score') == 0 and (time.time() - s) < 5:
            print('  ⏳ instant-zero (provider cooldown?) —60s baad retry…', flush=True)
            time.sleep(60)
            s = time.time()
            r = fn()
        res[name] = r
        slim = {k: v for k, v in r.items() if k != 'detail'}
        print('  →', json.dumps(slim)[:320], f'({round(time.time()-s)}s)', flush=True)
    except Exception as e:
        res[name] = {'ok': False, 'err': str(e)[:200]}
        print('  ✗', str(e)[:200], flush=True)
    time.sleep(gap)   # bench gap — breaker ko rest


run('sample_logic', lambda: engine.eval_run('sample_logic'))
run('gpqa_diamond', lambda: engine.eval_run('gpqa_diamond'))
run('math500', lambda: engine.eval_run('math500'))
run('livecodebench', lambda: engine.eval_code_run('livecodebench', n_items=6, samples=4))
run('arcagi2', lambda: engine.eval_arcagi2(n_tasks=8), gap=60)   # u72b: LCB hammer ke baad provider rest
run('gpqa_diamond.system', lambda: engine.eval_run('gpqa_diamond', track='system'), gap=75)   # u67: cooldown rest
run('math500.system', lambda: engine.eval_run('math500', track='system'), gap=75)

out = {'t': time.time(), 'ms': int((time.time() - t0) * 1000), 'results': res}
here = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(here, 'eval_results.json')
hist = []
if os.path.exists(p):
    try:
        hist = json.load(open(p, encoding='utf-8'))
    except Exception:
        hist = []
hist.append(out)
with open(p, 'w', encoding='utf-8') as f:
    json.dump(hist[-50:], f, indent=1)

print('\n=== BASELINE SUMMARY ===')
for k, v in res.items():
    if isinstance(v, dict) and v.get('ok'):
        extra = ''
        if 'passAt4' in v:
            extra = f" pass@4={v['passAt4']}/{v['n']}"
        print(f"  {k:16s} score={v.get('score')}  n={v.get('n')}{extra}")
    else:
        print(f"  {k:16s} FAIL: {str(v)[:70]}")
print('DONE in', round((time.time() - t0) / 60, 1), 'min → eval_results.json')
