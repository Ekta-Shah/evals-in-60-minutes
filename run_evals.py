import argparse, json, sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from agent import run_agent
from graders import code_checks
from judge import judge

ap = argparse.ArgumentParser()
ap.add_argument("--mock", action="store_true", help="offline dry run, no API calls")
ap.add_argument("--cases", default="cases.jsonl")
ap.add_argument("--gate", type=float, default=0.9, help="min pass rate per metric")
ap.add_argument("--no-judge", action="store_true", help="skip LLM-judge checks (code graders only)")
ap.add_argument("--calibrate", action="store_true", help="check the judge against human labels")
a = ap.parse_args()

if a.calibrate:
    labels = json.load(open("human_labels.json"))
    agree = 0
    for l in labels:
        v = judge(l["input"], l["reply"], l["tool_calls"], l["ambiguous"], a.mock)["pass"]
        agree += v == l["human_pass"]
        print(f"human={'pass' if l['human_pass'] else 'fail'}  judge={'pass' if v else 'fail'}  | {l['input'][:50]}")
    print(f"\njudge agrees with humans on {agree}/{len(labels)}")
    sys.exit(0)

cases = [json.loads(l) for l in open(a.cases) if l.strip()]

def run(case):
    res = run_agent(case["input"], a.mock)
    checks = code_checks(case, res)
    if not a.no_judge and any(c["type"] == "judge" for c in case["checks"]):
        j = judge(case["input"], res["reply"], res["tool_calls"], "ambiguous" in case["tags"], a.mock)
        checks.append(("judge", j["pass"], j["reason"]))
    return case, res, checks

with ThreadPoolExecutor(5) as ex:
    results = list(ex.map(run, cases))

metric, failed = defaultdict(list), []
for case, res, checks in results:
    bad = [c for c in checks if not c[1]]
    for m, ok, _ in checks: metric[m].append(ok)
    print(f"{'PASS' if not bad else 'FAIL'}  #{case['id']:<2} {case['input'][:52]}")
    if bad: failed.append((case, res, bad))

print("\nMetric       pass rate")
gate_ok = True
for m, v in metric.items():
    r = sum(v) / len(v); gate_ok &= r >= a.gate
    print(f"{m:<12} {r:>5.0%}  ({sum(v)}/{len(v)})" + ("" if r >= a.gate else "   <-- below gate"))

for case, res, bad in failed:
    print(f"\n--- FAILED #{case['id']}: {case['input']}")
    print(f"expected : {case['expect']}")
    print(f"agent    : {res['reply'][:160]}")
    print(f"tools    : {[(c['name'], c['args']) for c in res['tool_calls']]}")
    for m, _, d in bad: print(f"  x {m}: {d}")

print("\nGATE:", "PASS" if gate_ok else "BLOCKED")
sys.exit(0 if gate_ok else 1)
