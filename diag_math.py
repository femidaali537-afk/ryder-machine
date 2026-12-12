#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""diag_math.py — Math500 RAW-CAPTURE DIAGNOSTIC (u62, roadmap #1)

Sawal: math500 ka 4% = format-artifact ya genuine miss?
- eval_run ke EXACT same prompt/call_llm/clean_llm se raw capture (20 baseline-fail + 2 control)
- Buckets: FORMAT-SCORABLE / EXTRACTION-LOSS / EQUIVALENT (sympy) / GENUINE-WRONG / EMPTY
- Scorer audit: current `ans in norm` logic ke false-positive bhi flag (PASS-suspect-FP)
Run: python3 diag_math.py  →  diag_math_results.json
"""
import json
import os
import re
import sys
import time
from collections import Counter

os.chdir(os.path.dirname(os.path.abspath(__file__)) or '.')
try:
    sys.stdout.reconfigure(line_buffering=True)
except Exception:
    pass
import engine  # noqa: E402  (exact same call_llm / clean_llm / lang_hint as eval_run)

BENCH = 'math500'
N_FAIL = 20
N_CTRL = 2


def current_scorer(truth, out):
    """engine.eval_run ka EXACT scorer (line ~1801) — audit ke liye dobara."""
    ans = str(truth).strip().lower().rstrip('.! ')
    norm = str(out).strip().lower().rstrip('.! ')
    return bool(ans) and (norm == ans or ans in norm or norm in ans and len(norm) >= 2)


def canon(s):
    """LaTeX/notation → canonical comparable string (don taraf same treatment)."""
    s = str(s).strip().lower()
    s = s.replace('$', '').replace('\\!', '').replace('\\,', '').replace('\\;', '').replace('\\ ', ' ')
    # \boxed{...} → inner
    for _ in range(6):
        i = s.find('\\boxed{')
        if i < 0:
            break
        depth = 0
        for j in range(i + 6, len(s)):
            if s[j] == '{':
                depth += 1
            elif s[j] == '}':
                if depth == 0:
                    s = s[:i] + s[i + 6:j] + s[j + 1:]
                    break
                depth -= 1
    # \text{..}/\mathrm{..} → inner
    for _ in range(6):
        s2 = re.sub(r'\\(?:text|mathrm|textbf)\{([^{}]*)\}', r'\1', s)
        if s2 == s:
            break
        s = s2
    # \frac{a}{b} → (a)/(b)  (nested ke liye loop)
    for _ in range(6):
        s2 = re.sub(r'\\(?:d|t)?frac\{([^{}]*)\}\{([^{}]*)\}', r'(\1)/(\2)', s)
        if s2 == s:
            break
        s = s2
    s = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', s)
    s = s.replace('\\left', '').replace('\\right', '')
    s = s.replace('\\times', '*').replace('\\cdot', '*')
    s = s.replace('\\pi', ' pi ').replace('\\circ', ' deg').replace('^ deg', ' deg')
    s = s.replace('\\%', '%')
    s = re.sub(r'(?<=\d),(?=\d)', '', s)                 # 1,220 → 1220
    s = re.sub(r'\bdegrees?\b', 'deg', s)
    s = s.replace('°', ' deg')
    s = re.sub(r'(\d)\s*(sqrt|pi|\()', r'\1*\2', s)      # implicit multiply
    s = re.sub(r'\s*deg\s*', 'deg', s)
    s = re.sub(r'\s+', ' ', s).strip().rstrip('.').strip()
    return s


def _sp_eq(a, b):
    """sympy equivalence: dono parse ho to simplify(a-b)==0 (ya float close)."""
    try:
        from sympy import sympify, simplify
        ea, eb = sympify(a), sympify(b)
        d = simplify(ea - eb)
        if d == 0:
            return True
        try:
            return abs(float(d)) < 1e-9
        except Exception:
            return False
    except Exception:
        return False


def sympy_eq(a, b):
    a, b = canon(a), canon(b)
    if a == b:
        return True
    if a.startswith('(') and a.endswith(')') and b.startswith('(') and b.endswith(')'):
        pa = a[1:-1].split(',')
        pb = b[1:-1].split(',')
        if len(pa) == len(pb) and len(pa) > 1:
            return all(sympy_eq(x, y) for x, y in zip(pa, pb))
    a2 = a.replace('deg', ' ')
    b2 = b.replace('deg', ' ')
    if _sp_eq(a2, b2):
        return True
    try:
        return abs(float(a2) - float(b2)) < 1e-9
    except Exception:
        return False


def smart_extract(raw):
    """Raw me answer MIlTA hai par clean_llm ne drop kiya? — candidates."""
    out = []
    out += re.findall(r'\\boxed\{([^{}]*)\}', raw)
    lines = [l.strip() for l in str(raw).splitlines() if l.strip()]
    pat = re.compile(r'^(?:answer|final answer|jawab|utara)\s*[:\-=\s]\s*', re.I)
    if lines:
        out.append(pat.sub('', lines[-1]))
        if len(lines) > 1:
            out.append(pat.sub('', lines[-2]))
    for m in re.finditer(r'(?:answer|jawab)\s*(?:is|:|=)\s*([^.\n]{1,60})', str(raw), re.I):
        out.append(m.group(1))
    nums = re.findall(r'[-+]?\d+(?:[.,]\d+)?(?:/\d+)?', str(raw))
    if nums:
        out.append(nums[-1])
    return [c.strip() for c in out if c and c.strip()]


def classify(raw, out, truth):
    if current_scorer(truth, out):
        return 'PASS-verified' if (canon(out) == canon(truth) or sympy_eq(out, truth)) \
            else 'PASS-suspect-FP'
    if not str(out).strip():
        return 'EMPTY'
    if canon(out) == canon(truth):
        return 'FORMAT-SCORABLE'
    for c in smart_extract(raw):
        if canon(c) == canon(truth) or sympy_eq(c, truth):
            return 'EXTRACTION-LOSS'
    if sympy_eq(out, truth):
        return 'EQUIVALENT'
    return 'GENUINE-WRONG'


def main():
    items = []
    with open(os.path.join('eval_sets', BENCH + '.jsonl'), encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    by_id = {it.get('id'): it for it in items}

    failed_ids, passed_ids = [], []
    try:
        hist = json.load(open('eval_results.json', encoding='utf-8'))
        if isinstance(hist, dict):
            hist = hist.get('history', [])
        rounds = [r for r in hist if isinstance(r, dict) and r.get('bench') == BENCH]
        if rounds:
            for d in (rounds[-1].get('detail') or []):
                (passed_ids if d.get('ok') else failed_ids).append(d.get('id'))
    except Exception as e:
        print('history load fail:', e, flush=True)

    sel = [by_id[i] for i in failed_ids if i in by_id][:N_FAIL]
    ctrl = [by_id[i] for i in passed_ids if i in by_id][:N_CTRL]
    if len(sel) < N_FAIL:
        have = {it.get('id') for it in sel}
        sel += [it for it in items if it.get('id') not in have][:N_FAIL - len(sel)]

    lang = engine.lang_hint()
    print('selection: %d failed + %d control | lang_hint=%r' % (len(sel), len(ctrl), lang), flush=True)

    records = []
    for tag, group in (('FAIL', sel), ('CTRL', ctrl)):
        for k, it in enumerate(group):
            q = str(it.get('question', ''))[:600]
            truth = str(it.get('answer', '')).strip()
            prompt = 'SAWAL: ' + q + '\nSIRF final jawab do (short, no explanation). (' + lang + ')'
            t0 = time.time()
            raw = engine.call_llm(prompt, 200) or ''
            out = engine.clean_llm(raw) or ''
            bucket = classify(raw, out, truth)
            rec = {'tag': tag, 'id': it.get('id'), 'truth': truth[:100],
                   'raw': str(raw)[:500], 'out': str(out)[:250],
                   'canon_out': canon(out)[:100], 'canon_truth': canon(truth)[:100],
                   'bucket': bucket, 'ms': int((time.time() - t0) * 1000)}
            records.append(rec)
            print(' [%s %d/%d] %s → %s | truth=%r out=%r'
                  % (tag, k + 1, len(group), it.get('id'), bucket,
                     truth[:36], str(out)[:44]), flush=True)
            time.sleep(0.15)

    fail_c = Counter(r['bucket'] for r in records if r['tag'] == 'FAIL')
    ctrl_c = Counter(r['bucket'] for r in records if r['tag'] == 'CTRL')
    print('\n=== FAIL-buckets (baseline me jo gaye the, n=%d) ===' % len(sel), flush=True)
    for k, v in fail_c.most_common():
        print('  %-18s %2d  (%.0f%%)' % (k, v, 100.0 * v / len(sel)), flush=True)
    print('=== CTRL (jo pass hue the) ===', dict(ctrl_c), flush=True)

    flip = fail_c.get('FORMAT-SCORABLE', 0) + fail_c.get('EQUIVALENT', 0) \
        + fail_c.get('EXTRACTION-LOSS', 0)
    proj = 2 + round(flip * 48.0 / len(sel))   # baseline passed=2 of50 → failed=48
    print('\nPROJECTED math500 (agar scorer fix ho jaye): %d/50 → %d%% (abhi4%%)'
          % (proj, proj * 2), flush=True)

    json.dump({'when': time.strftime('%Y-%m-%d %H:%M:%S'),
               'summary': dict(fail_c), 'ctrl_summary': dict(ctrl_c),
               'projected': {'passed_now': 2, 'n': 50, 'flip_rate': flip,
                             'proj_passed': proj, 'proj_score': proj * 2},
               'records': records},
              open('diag_math_results.json', 'w', encoding='utf-8'),
              indent=1, ensure_ascii=False)
    print('saved → diag_math_results.json', flush=True)


if __name__ == '__main__':
    main()
