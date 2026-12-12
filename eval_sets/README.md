# 🔬 HELD-OUT EVAL SETS (eval_only — TRAINING SEEDHA ALAG!)

- Format: JSONL, har line `{"id": "...", "question": "...", "answer": "..."}`
- File ka naam = bench id (e.g. `sample_logic.jsonl` → `POST /api/benchmarks/eval {"id": "sample_logic"}`)
- **RULE**: ye items kabhi `bench_train` (practice) me use NAHI hote — isliye score = honest held-out signal!
- Answer check = normalized exact/contain match (numeric ke liye sirf number likho).
- `sample_logic.jsonl` = mera likha SAMPLE (official benchmark NAHI — honesty!).

---

## 🌙 PUBLIC BENCHMARKS (u58 — roadmap #2, REAL official sets)

| file | source | n | type | scoring |
|---|---|---|---|---|
| `gpqa_diamond.jsonl` | HF `ankner/gpqa` (official GPQA fields) | 100 | MCQ a–d | exact letter |
| `math500.jsonl` | HF `HuggingFaceH4/MATH-500` (rows API) | 100 | math | numeric/answer match |
| `livecodebench.jsonl` | HF `livecodebench/code_generation` test.jsonl (streamed first120MB) | 6 | code stdin/stdout | **real run** pass@1/pass@4 |
| `arcagi2/*.json` | GitHub `arcprize/ARC-AGI-2` data/training (full) | **1000** | grids | program-synthesis: train100% → test pixel-match |
| `sample_logic.jsonl` | mera sample (sanity) | 5 | logic | exact match |

- **Honesty notes**: AIME = sab HF mirrors GATED (401) → **MATH-500** swap (competition math cousin). GPQA official zip = password-encrypted → public mirror use kiya. LCB = sirf first120MB (lines5.8MB badi!) →6 items.
- **Run**: `python3 nightly_eval.py` → `eval_results.json` (history50 rounds).
- **Auto**: engine `training_campaign` loop → `eval_nightly_tick()` har2h EK bench round-robin (bg).
- ARC synth loop = `engine.arc_synthesize()` (M3); code bench = `engine.eval_code_run()`.
