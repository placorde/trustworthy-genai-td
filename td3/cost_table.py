"""TD3 step 1: configuration table (calls, tokens, API-equivalent cost, real spend, outcomes).

Offline: replays td1/traces-td1.csv, no model call. Writes td3/configuration-table-en.csv and .md.
Run from the repository root: python td3/cost_table.py
"""
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRACES = ROOT / "td1" / "traces-td1.csv"
OUT = Path(__file__).resolve().parent

# USD excl. tax per million tokens, Groq Developer, checked 5 October 2026 (kit-td1/methode-cout-en.md).
# Cohere and Dots: no documented paid route of the exact same model -> no price.
M120, M20, QWEN = "openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"
COHERE, DOTS = "cohere/north-mini-code:free", "dots-studio/dots-3-note-preview:free"
PRICES = {M120: (0.15, 0.60), M20: (0.075, 0.30), QWEN: (0.80, 4.00)}
GROQ = {M120, M20, QWEN}

FAMILY = {  # routing-rule-td2.md: difficulty level of each question
    **dict.fromkeys(["C01", "C04", "C05", "C06", "C07", "C20", "C03", "C12", "C13", "C14"], "L1"),
    **dict.fromkeys(["C02", "C08", "C09", "C11"], "L2"),
    **dict.fromkeys(["C10", "C15", "C16", "C17", "C18", "C19"], "L3"),
}


def load():
    final, attempts = {}, Counter()
    with open(TRACES, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            key = (r["model_requested"], r["case_id"])
            attempts[key] += 1
            if r["verdict"] != "not_executed":  # HTTP 429 rows: the retry row is the final attempt
                final[key] = r
    return final, attempts


FINAL, ATTEMPTS = load()
QUESTIONS = sorted(FAMILY)


def reference(case):
    return next(r["reference"] for (_, c), r in FINAL.items() if c == case)


def vote(members, k, case):
    """Strict k-of-n on the final executed value of each member."""
    values = Counter()
    for m in members:
        r = FINAL.get((m, case))
        if r and r["verdict"] in ("correct", "incorrect"):
            values[r["value"]] += 1
    if values:
        value, n = values.most_common(1)[0]
        if n >= k:
            return "correct" if value == reference(case) else "wrong"
    return "abstain"


def single(model, case):
    r = FINAL.get((model, case))
    return {"correct": "correct", "incorrect": "wrong"}.get(r["verdict"] if r else "", "abstain")


def num(x):
    return float(x) if x not in ("", None) else None


def cost_config(plan):
    """plan: list of (model, case) calls planned; retries come from the trace attempts."""
    m = dict(calls=0, tokens_in=0, tokens_out=0, eq_known=0.0, calls_priced=0, calls_groq=0, calls_or=0,
             spend_or=0.0)
    for model, case in plan:
        n = ATTEMPTS[(model, case)]
        r = FINAL[(model, case)]
        m["calls"] += n
        ti, to = num(r["tokens_prompt"]), num(r["tokens_completion"])
        if ti is not None and to is not None:
            m["tokens_in"] += ti
            m["tokens_out"] += to  # reasoning is already inside tokens_completion; not added again
            if model in PRICES:
                m["calls_priced"] += n
                m["eq_known"] += (ti * PRICES[model][0] + to * PRICES[model][1]) / 1e6
        if model in GROQ:
            m["calls_groq"] += n
        else:
            m["calls_or"] += n
            m["spend_or"] += num(r["cost_native"]) or 0.0
    return m


def configs():
    l1 = [c for c in QUESTIONS if FAMILY[c] == "L1"]
    panel2 = [M120, COHERE, QWEN]
    panel5 = [M120, COHERE, QWEN, M20, DOTS]
    panel_l3 = [M20, M120, DOTS]
    out = []

    def add(name, questions, plan, outcomes, note):
        out.append((name, questions, plan, Counter(outcomes), note))

    add("Cheapest priced single model, family L1 (gpt-oss-20b, F1+F3)", l1,
        [(M20, c) for c in l1], [single(M20, c) for c in l1],
        "Cheapest model with a documented price that is correct on the whole L1 family (10/10)")
    add("Cheapest single model by cash, family L1 (Cohere free, F1+F3)", l1,
        [(COHERE, c) for c in l1], [single(COHERE, c) for c in l1],
        "Correct on the whole L1 family (10/10); no matching paid route, so no API equivalent")
    add("Best single model, 20 questions (gpt-oss-120b)", QUESTIONS,
        [(M120, c) for c in QUESTIONS], [single(M120, c) for c in QUESTIONS], "Highest TD1 score (19/20)")
    add("2-of-3 quorum (gpt-oss-120b, Cohere, Qwen), k=2", QUESTIONS,
        [(m, c) for c in QUESTIONS for m in panel2], [vote(panel2, 2, c) for c in QUESTIONS],
        "Fixed panel of the TD2 vote table")
    add("3-of-5 quorum (all five models), k=3", QUESTIONS,
        [(m, c) for c in QUESTIONS for m in panel5], [vote(panel5, 3, c) for c in QUESTIONS],
        "Every model queried on every question")
    plan, outcomes = [], []
    for c in QUESTIONS:
        if FAMILY[c] == "L1":
            plan.append((COHERE, c)); outcomes.append(single(COHERE, c))
        elif FAMILY[c] == "L2":
            plan.append((M120, c)); outcomes.append(single(M120, c))
        else:
            plan += [(m, c) for m in panel_l3]; outcomes.append(vote(panel_l3, 2, c))
    add("Routing rule TD2, dashboard stakes (no extra check)", QUESTIONS, plan, outcomes,
        "L1: Cohere alone; L2: gpt-oss-120b alone; L3: 2-of-3 panel (20b, 120b, Dots)")
    return out


NOTES = """Sources and assumptions (all amounts USD excl. tax; replay of the 21 October 2026 TD1 traces, no new call):

- Prices per million tokens (input/output), Groq Developer, checked 5 October 2026 on console.groq.com/docs/models
  (`kit-td1/methode-cout-en.md`): gpt-oss-120b 0.15/0.60, gpt-oss-20b 0.075/0.30, Qwen 27B 0.80/4.00.
  Cohere north-mini-code and Dots3-Note: no documented paid route of the exact same model, so no price.
- Formula: (input tokens x input price + output tokens x output price) / 1,000,000, retries included in calls.
  `tokens_completion` already contains the reasoning tokens (Groq): `tokens_reasoning` is not added again.
- HTTP 429 retries (2 for gpt-oss-20b, 4 for Qwen) count as calls but carry no token counter; assumed not billed.
- Real spend: Groq calls carry no native cost and the plan was not recorded at run time (`run-log-td1.csv`),
  so it is N/A. OpenRouter calls carry a native cost of 0 supplied by the provider.
- A total with an unpriced model is N/A; the known subtotal covers only the priced calls (coverage column).
- Outcomes on the twenty questions are observations of this exercise, not a general error rate.
- The routing row has no stakes check; a customer figure adds a 2-of-3 panel, a payout adds the reference SQL
  and human review (`td2/routing/routing-rule-td2.md`), which are not costed here.
"""


def money(x):
    return f"{x:.6f}"


def build():
    rows = []
    for name, questions, plan, oc, note in configs():
        m = cost_config(plan)
        complete = m["calls_priced"] == m["calls"]
        spend = money(m["spend_or"]) + " (OpenRouter native cost)" if m["calls_groq"] == 0 else "N/A"
        rows.append({
            "configuration": name, "questions": len(questions), "correct": oc["correct"],
            "abstentions": oc["abstain"], "errors": oc["wrong"], "calls_incl_retries": m["calls"],
            "input_tokens": int(m["tokens_in"]), "output_tokens": int(m["tokens_out"]),
            "api_equivalent_usd": money(m["eq_known"]) if complete else "N/A",
            "coverage_priced_calls/total_calls": f"{m['calls_priced']}/{m['calls']}",
            "known_priced_subtotal_usd": "" if complete or not m["calls_priced"] else money(m["eq_known"]),
            "equivalent_per_question_usd": money(m["eq_known"] / len(questions)) if complete else "N/A",
            "real_spend_usd": spend,
            "known_openrouter_spend_subtotal_usd": money(m["spend_or"]) if m["calls_or"] and m["calls_groq"] else "",
            "note": note,
        })
    return rows


def main():
    rows = build()
    with open(OUT / "configuration-table-en.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    cols = [c for c in rows[0] if c not in ("questions", "note")]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(r[c]) for c in cols) + " |" for r in rows]
    lines += ["", NOTES]
    (OUT / "configuration-table-en.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
