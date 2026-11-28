# Live build: eval suite for a support agent (25 min)

Agent: Kiran Mart support bot (Claude Haiku, 3 tools). Judge: Claude Sonnet. Needs `pip install anthropic` and `ANTHROPIC_API_KEY`.

## Before the session
1. `python run_evals.py` - confirm cases 4, 5, 7 FAIL on the real model (the planted bug). If the model asks anyway and they pass, tell me; the prompt needs a nudge.
2. `APPLY_FIX=1 python run_evals.py` - confirm everything goes green, `echo $?` prints 0.
3. `python run_evals.py --mock` - offline backup, no wifi or API needed (simulates the same red-to-green).
4. Record a backup screen capture of steps 1-2.

## Cue sheet
| Min | Do | Files on screen |
|---|---|---|
| 0-8 | Read `failures.md`, convert 2-3 tickets to cases live, paste the rest | `failures.md`, `cases.jsonl` |
| 8-15 | Walk through `graders.py`; run `python run_evals.py --no-judge` (code graders only) | `graders.py`, terminal |
| 15-20 | Write/read `judge_rubric.md`; `python run_evals.py --calibrate` shows judge vs 5 human labels | `judge_rubric.md`, `judge.py` |
| 20-25 | Show the red run, set `APPLY_FIX = True` in `agent.py`, re-run, `echo $?` | `agent.py`, terminal |

## Files
agent.py (planted bug + fix) | tools.py (fake store) | policy.md | cases.jsonl | graders.py | judge.py + judge_rubric.md | human_labels.json | run_evals.py (exit 1 when a metric drops below the gate, default 90%)

Tunables: `AGENT_MODEL`, `JUDGE_MODEL` env vars; latency/token budgets in `graders.py`.
