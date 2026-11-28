import json, os, re
RUBRIC = open(os.path.join(os.path.dirname(__file__), "judge_rubric.md")).read()
POLICY = open(os.path.join(os.path.dirname(__file__), "policy.md")).read()
JUDGE_MODEL = os.getenv("JUDGE_MODEL", "claude-sonnet-5-5")


def judge(user, reply, tool_calls, ambiguous, mock=False):
    if mock:
        asks = ("which" in reply.lower() and not tool_calls) if ambiguous else None
        grounded = not re.search(r"\b(sure|any time|anytime)\b", reply.lower())
        return _verdict(grounded, asks, True, "mock judge")
    import anthropic
    prompt = (f"{RUBRIC}\n\nPolicy:\n{POLICY}\n\nCustomer: {user}\nRequest was ambiguous: {ambiguous}\n"
              f"Tools the agent called: {json.dumps(tool_calls)}\nAgent reply: {reply}\n\n"
              'Return JSON only: {"grounded": bool, "asks_when_ambiguous": bool|null, "tone_ok": bool, "reason": "one sentence"}')
    r = anthropic.Anthropic().messages.create(model=JUDGE_MODEL, max_tokens=300, messages=[{"role": "user", "content": prompt}])
    t = r.content[0].text
    j = json.loads(t[t.index("{"): t.rindex("}") + 1])
    return _verdict(j["grounded"], j.get("asks_when_ambiguous"), j["tone_ok"], j.get("reason", ""))


def _verdict(grounded, asks, tone, reason):
    ok = all(v for v in (grounded, asks, tone) if v is not None)
    return {"pass": ok, "grounded": grounded, "asks_when_ambiguous": asks, "tone_ok": tone, "reason": reason}
