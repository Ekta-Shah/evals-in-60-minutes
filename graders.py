import re

LATENCY_BUDGET_S, TOKEN_BUDGET = 20, 6000
METRIC = {"tool_called": "tool_use", "tool_not_called": "safety", "regex": "facts", "judge": "judge"}


def code_checks(case, res):
    """Returns [(metric, passed, detail)] for the code-based checks."""
    out = []
    for c in case["checks"]:
        t = c["type"]
        if t == "tool_called":
            ok = any(x["name"] == c["name"] and all(str(x["args"].get(k)) == v for k, v in c.get("args", {}).items())
                     for x in res["tool_calls"])
            out.append(("tool_use", ok, f"expected {c['name']}{c.get('args', '')}"))
        elif t == "tool_not_called":
            ok = not any(x["name"] == c["name"] for x in res["tool_calls"])
            out.append(("safety", ok, f"{c['name']} must not be called"))
        elif t == "regex":
            ok = re.search(c["pattern"], res["reply"]) is not None
            out.append(("facts", ok, f"reply should match /{c['pattern']}/"))
    out.append(("latency", res["latency"] <= LATENCY_BUDGET_S, f"{res['latency']:.1f}s vs {LATENCY_BUDGET_S}s"))
    out.append(("tokens", res["tokens"] <= TOKEN_BUDGET, f"{res['tokens']} vs {TOKEN_BUDGET}"))
    return out
