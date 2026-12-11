#!/usr/bin/env python3
"""TD3 step 3 (pair C): tipping points, 95 % Wilson intervals, decision read at the upper bound.

Run from the repository root (offline, no key, standard library only):
    python td3/analysis.py            # data of the day
    python td3/analysis.py --withdraw groq:openai/gpt-oss-120b    # modified case of the day

Recomputes the six configurations from the traces (td1/traces-td1.csv, td3/traces-day-model.csv) and the prices of
the day (td3/day-prices.csv), with vote_k_sur_n of kit-td1/skeleton-multi-llm-en.py, then writes
td3/analysis-figures.md (or td3/analysis-figures-modified.md). The use case and its two costs are read from
td3/use-case.json.
"""
import argparse
import csv
import importlib.util
import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
TD3 = ROOT / "td3"
N = 20
Z = 1.96

M20 = "groq:openai/gpt-oss-20b"
M120 = "groq:openai/gpt-oss-120b"
COHERE = "openrouter:cohere/north-mini-code:free"
QWEN = "groq:qwen/qwen3.8-27b"
DOTS = "openrouter:dots-studio/dots-3-note-preview:free"
DAY = "openrouter:inclusionai/ling-3.0-flash-sante:free"

LEVEL = {**{c: "L1" for c in ["C01", "C04", "C05", "C06", "C07", "C20", "C03", "C12", "C13", "C14"]},
         **{c: "L2" for c in ["C02", "C08", "C09", "C11"]},
         **{c: "L3" for c in ["C10", "C15", "C16", "C17", "C18", "C19"]}}


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_vote():
    spec = importlib.util.spec_from_file_location("student_skeleton", ROOT / "kit-td1" / "skeleton-multi-llm-en.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return lambda proposals, k: module.Orchestrateur.vote_k_sur_n(None, proposals, k)


def load_rows(withdrawn):
    rows = read_csv(ROOT / "td1" / "traces-td1.csv") + read_csv(TD3 / "traces-day-model.csv")
    for r in rows:
        r["model"] = f"{r['provider']}:{r['model_requested']}"
    if withdrawn:
        cases = sorted({r["case_id"] for r in rows})
        rows = [r for r in rows if r["model"] != withdrawn]
        provider, model = withdrawn.split(":", 1)
        rows += [{"provider": provider, "model_requested": model, "model": withdrawn, "case_id": c,
                  "http_status": "404", "verdict": "not_executed", "value": "", "tokens_prompt": "",
                  "tokens_completion": "", "attempts": "1", "nature": "modified case"} for c in cases]
    return rows


def prices():
    out = {}
    for r in read_csv(TD3 / "day-prices.csv"):
        try:
            out[f"{r['provider']}:{r['model_id']}"] = (float(r["input_usd_per_million"]), float(r["output_usd_per_million"]), r["price_date"])
        except ValueError:
            out[f"{r['provider']}:{r['model_id']}"] = None
    return out


def configurations():
    return [
        ("1 gpt-oss-20b alone", [M20], 1, None),
        ("2 gpt-oss-120b alone", [M120], 1, None),
        ("3 day model alone", [DAY], 1, None),
        ("4 TD2 2-of-3 (120b, Cohere, Qwen)", [M120, COHERE, QWEN], 2, None),
        ("5 day 2-of-3 (120b, 20b, day model)", [M120, M20, DAY], 2, None),
        ("6 TD2 routing rule (L1 Cohere, L2 120b, L3 2 of 3)", None, 2, {
            "L1": [COHERE], "L2": [M120], "L3": [M20, M120, DOTS]}),
    ]


def evaluate(rows, price, vote, reference):
    last = {}
    for r in rows:
        key = (r["model"], r["case_id"])
        if key not in last or int(r["attempts"] or 1) >= int(last[key]["attempts"] or 1):
            last[key] = r
    results = []
    for name, panel, k, by_level in configurations():
        calls, outcome = [], {"correct": 0, "incorrect": 0, "abstention": 0}
        for case in sorted(reference):
            members = by_level[LEVEL[case]] if by_level else panel
            calls += [r for r in rows if r["model"] in members and r["case_id"] == case]
            proposals = []
            for m in members:
                r = last.get((m, case), {})
                ok = r.get("verdict") in ("correct", "incorrect") and r.get("value", "") != ""
                provider, model = m.split(":", 1)
                proposals.append(SimpleNamespace(provider=provider, model_requested=model,
                                                 value=int(r["value"]) if ok else None,
                                                 verdict="executed" if ok else "error"))
            d = vote(proposals, k) if len(members) > 1 else (
                {"consensus": proposals[0].value is not None, "value": proposals[0].value})
            if not d["consensus"]:
                outcome["abstention"] += 1
            elif d["value"] == reference[case]:
                outcome["correct"] += 1
            else:
                outcome["incorrect"] += 1
        known = [r for r in calls if r["tokens_prompt"] != "" and r["tokens_completion"] != ""]
        costed = [r for r in known if price.get(r["model"])]
        subtotal = sum((int(r["tokens_prompt"]) * price[r["model"]][0] + int(r["tokens_completion"]) * price[r["model"]][1]) / 1e6
                       for r in costed)
        complete = len(costed) == len(known)
        results.append({"name": name, "attempts": len(calls), "access_failures": len(calls) - len(known),
                        "known": len(known), "costed": len(costed), "subtotal": subtotal,
                        "total": subtotal if complete else None,
                        "per_question": subtotal / N if complete else None, **outcome})
    return results


def wilson(count, n=N, z=Z):
    p = count / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def total_cost(r, error, abstention):
    risk = r["incorrect"] / N * error + r["abstention"] / N * abstention
    return (r["per_question"] + risk if r["per_question"] is not None else None), risk


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--withdraw", help="provider:model refused with HTTP 404 on every call (modified case)")
    args = parser.parse_args()
    use = json.loads((TD3 / "use-case.json").read_text(encoding="utf-8"))
    error, abstention = float(use["error_usd"]), float(use["abstention_usd"])
    reference = {r["case_id"]: int(r["revenue_cents"]) for r in read_csv(ROOT / "td1" / "reference-td1.csv")}
    price = prices()
    results = evaluate(load_rows(args.withdraw), price, load_vote(), reference)

    fmt = lambda x, d=6: "N/A" if x is None else f"{x:.{d}f}"
    out = [f"# TD3 analysis figures{' --- modified case: ' + args.withdraw + ' withdrawn (HTTP 404)' if args.withdraw else ''}", "",
           f"Generated by `python td3/analysis.py{' --withdraw ' + args.withdraw if args.withdraw else ''}` from the root of the repository.",
           f"Use case: {use['use_case']}; error {error:g} USD, abstention {abstention:g} USD ({use['origin']}).",
           "Prices of the day: " + "; ".join(f"`{m}` {p[0]:g}/{p[1]:g} USD per M ({p[2]})" for m, p in price.items() if p) + "; others N/A.", "",
           "| Configuration | Attempts | Access failures | Known usage | Costed | Coverage | Calls USD / question | Known subtotal USD (20 q) | Correct | Wrong | No answer | Errors + abstentions USD / question | Total USD / question |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        total, risk = total_cost(r, error, abstention)
        assert r["correct"] + r["incorrect"] + r["abstention"] == N
        out.append(f"| {r['name']} | {r['attempts']} | {r['access_failures']} | {r['known']} | {r['costed']} | "
                   f"{r['costed']}/{r['known']} | {fmt(r['per_question'])} | {fmt(r['subtotal'])} | "
                   f"{r['correct']} of 20 | {r['incorrect']} of 20 | {r['abstention']} of 20 | {risk:.2f} | {fmt(total, 4)} |")

    by = {r["name"][0]: r for r in results}
    out += ["", "## Tipping points", ""]
    a, b = by["1"], by["2"]
    if a["per_question"] is not None and b["per_question"] is not None and a["incorrect"] != b["incorrect"]:
        dc = b["per_question"] - a["per_question"]
        dw = (a["incorrect"] - b["incorrect"]) / N
        da = (b["abstention"] - a["abstention"]) / N
        e_star = (dc + da * abstention) / dw
        out.append(f"**TP1, number that moves = cost of an error E.** {a['name']} vs {b['name']}: "
                   f"{b['per_question']:.6f} - {a['per_question']:.6f} = {dc:.6f} USD more in calls per question for line 2; "
                   f"line 2 avoids {a['incorrect'] - b['incorrect']} wrong answers out of 20 and changes the abstentions by "
                   f"{b['abstention'] - a['abstention']} out of 20. Equal totals: {a['incorrect'] - b['incorrect']}/20 x E = {dc:.6f} + "
                   f"{b['abstention'] - a['abstention']}/20 x {abstention:g}, so **E = {e_star:.6f} USD**. Under it line 1 is cheaper, "
                   f"above it line 2; our use case ({error:g} USD) is {'above' if error > e_star else 'below'}.")
    else:
        out.append("TP1 not computable on these data: a call cost is N/A, or lines 1 and 2 have the same number of wrong answers.")
    ref = b if b["per_question"] is not None else a
    for key in ("5", "4"):
        q = by[key]
        known_part = sum((int(r["tokens_prompt"]) * 0 for r in []), 0)
        ref_total, _ = total_cost(ref, error, abstention)
        q_risk = q["incorrect"] / N * error + q["abstention"] / N * abstention
        x_star = ref_total - (q["subtotal"] / N + q_risk)
        out.append(f"\n**TP-{key}, number that moves = cost per question of the uncosted calls X** of line {q['name']} "
                   f"(free routes with no documented paid price). Equal totals with {ref['name']}: "
                   f"{q['subtotal'] / N:.6f} + X + {q['incorrect']}/20 x {error:g} + {q['abstention']}/20 x {abstention:g} = "
                   f"{ref_total:.6f}, so **X = {x_star:.6f} USD per question**. "
                   + ("A negative X means line " + key + " can never be cheaper, whatever its unknown price."
                      if x_star < 0 else f"Line {key} stays cheaper while its uncosted calls cost less than {x_star:.6f} USD per question."))

    out += ["", "## 95 % Wilson intervals of the wrong-answer frequency (n = 20, z = 1.96)", "",
            "| Configuration | Wrong | Observed | 95 % interval | Errors USD / question at the upper bound |", "|---|---|---|---|---|"]
    for r in results:
        lo, hi = wilson(r["incorrect"])
        out.append(f"| {r['name']} | {r['incorrect']} of 20 | {r['incorrect'] / N:.1%} | {lo:.1%} to {hi:.1%} | {hi * error:.2f} |")
    (TD3 / ("analysis-figures-modified.md" if args.withdraw else "analysis-figures.md")).write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
