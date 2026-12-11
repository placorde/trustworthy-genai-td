#!/usr/bin/env python3
"""TD3 (DIA3-G5) - quantify and decide. Offline, standard library only, run from the repository root:

    python td3/build_td3.py                       # base case: prices and model of the day
    python td3/build_td3.py --tag modified ...    # modified case of the day (options below)

Inputs : td1/traces-td1.csv, td1/reference-td1.csv, td3/day-prices.csv, td3/traces-day-model.csv,
         vote_k_sur_n of kit-td1/skeleton-multi-llm-en.py, td2/routing/routing-rule.json.
Outputs: td3/configuration-comparison[-TAG].csv, td3/cost-detail[-TAG].csv, td3/results[-TAG].json,
         and, for the base case, td3/decision.md, td3/analysis.md, td3/slides.md, td3/slide3-sources.md,
         td3/README.md.
"""
import argparse, csv, importlib.util, json, math, sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
TD3 = ROOT / "td3"
CASES = [f"C{i:02d}" for i in range(1, 21)]
N = 20

# ---- Decision inputs (Step 2) ------------------------------------------------------------------
USE_CASE = "figure shown to the customer (revenue amount displayed to a customer)"
E = 200.0  # USD, cost of one wrong answer
A = 2.0    # USD, cost of one abstention (a person answers by hand)
COST_ORIGIN = ("No business owner gives us these costs in the course, so we take the values of Lecture 3, slide 33: "
               "a wrong figure shown to a customer costs 200 USD, an abstention answered by hand costs 2 USD. "
               "They are assumptions, not measured costs.")
FREE_EVIDENCE = ("Real calls ran on the Groq Free plan and on OpenRouter ':free' routes with personal keys, no credit "
                 "bought (td1/five-model-summary-en.csv, column access_used); OpenRouter cost_native = 0 in "
                 "td1/traces-td1.csv. Replayed rows are not a consumption of the day.")

G120, G20, QW = "groq:openai/gpt-oss-120b", "groq:openai/gpt-oss-20b", "groq:qwen/qwen3.8-27b"
CO, DO = "openrouter:cohere/north-mini-code:free", "openrouter:dots-studio/dots-3-note-preview:free"


def short(m):
    return m.split(":", 1)[1]


def base_model(s):
    s = s.strip()
    head = s.split(":", 1)
    if len(head) == 2 and "/" not in head[0]:
        s = head[1]
    return s[:-5] if s.endswith(":free") else s


def rel(p):
    try:
        return Path(p).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return Path(p).as_posix()


def fnum(x, d=6):
    return "N/A" if x is None else f"{x:.{d}f}"


# ---- Loading -------------------------------------------------------------------------------------
def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_prices(path, overrides):
    rows = read_csv(path)
    head = {k.strip().lower(): k for k in rows[0]}

    def col(*need, avoid=()):
        for low, k in head.items():
            if all(n in low for n in need) and not any(a in low for a in avoid):
                return k
        return None

    cm = col("model")
    cp = col("provider") or col("route", avoid=("model",))
    ci = col("input")
    co = col("output")
    cd = col("date")
    cs = col("source") or col("url")
    if not (cm and ci and co):
        sys.exit(f"{path}: model / input price / output price columns not found in {list(rows[0])}")
    prices = []
    for line, r in enumerate(rows, start=2):
        try:
            pin, pout = float(r[ci]), float(r[co])
        except ValueError:
            continue
        model = r[cm].strip()
        if model.endswith(":free"):
            continue  # a free route is not a paid route
        prices.append(dict(model=model, provider=(r[cp].strip() if cp else ""), pin=pin, pout=pout,
                           date=(r[cd].strip() if cd else ""), source=(r[cs].strip() if cs else ""),
                           where=f"{rel(path)} line {line}"))
    for ov in overrides:  # --price member=in,out
        m, v = ov.split("=")
        pin, pout = (float(x) for x in v.split(","))
        prices.insert(0, dict(model=m, provider=m.split(":")[0], pin=pin, pout=pout, date="modified case",
                              source="td3/modified-case-en.md", where="td3/modified-case-en.md"))
    return prices


def price_for(member, prices):
    prov, b = member.split(":", 1)[0], base_model(member)
    cand = [p for p in prices if base_model(p["model"]) == b]
    same = [p for p in cand if prov in p["provider"].lower() or p["model"].lower().startswith(prov + ":")]
    return (same or cand or [None])[0]


def load_vote():
    path = ROOT / "kit-td1" / "skeleton-multi-llm-en.py"
    spec = importlib.util.spec_from_file_location("student_skeleton", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return lambda proposals, k: mod.Orchestrateur.vote_k_sur_n(None, proposals, k)


# ---- Configurations ------------------------------------------------------------------------------
def configurations(day):
    rule = json.loads((ROOT / "td2/routing/routing-rule.json").read_text(encoding="utf-8"))
    fam = json.loads((ROOT / "td2/routing/family-rates-td1.json").read_text(encoding="utf-8"))["families"]
    level = {c: rule["difficulty"][f] for f, v in fam.items() for c in v["cases"]}
    l3 = rule["panels"]["L3"]["members"]

    def routing(case):  # routing-rule-td2.md, dashboard column: first model of the family, L3 -> panel vote
        return {1: ([CO], None), 2: ([G120], None)}.get(level[case], (l3, 2))
    # "If unavailable" column of routing-rule-td2.md: F1/F3 -> Dots; F2 -> Qwen
    routing.fallback = {CO: DO, G120: QW}

    return [
        dict(name="1 gpt-oss-20b alone", panel=G20, threshold="", plan=lambda c: ([G20], None)),
        dict(name="2 gpt-oss-120b alone", panel=G120, threshold="", plan=lambda c: ([G120], None)),
        dict(name="3 day model alone", panel=day, threshold="", plan=lambda c: ([day], None)),
        dict(name="4 TD2 quorum 2-of-3", panel=f"{G120}; {CO}; {QW}", threshold="2 of 3",
             plan=lambda c: ([G120, CO, QW], 2)),
        dict(name="5 quorum of the day 2-of-3", panel=f"{G120}; {G20}; {day}", threshold="2 of 3",
             plan=lambda c: ([G120, G20, day], 2)),
        dict(name="6 TD2 routing rule", panel=f"L1 {CO}; L2 {G120}; L3 panel {'; '.join(l3)}",
             threshold="2 of 3 on L3 (C10, C15-C19)", plan=routing, fallback=routing.fallback),
    ]


def evaluate(cfg, rows, last, prices, ref, vote, unavailable):
    used, members_all = [], set()
    outcome = {}
    for case in CASES:
        members, k = cfg["plan"](case)
        if k is None and members[0] in unavailable and members[0] in cfg.get("fallback", {}):
            members = [members[0], cfg["fallback"][members[0]]]  # refused call, then the next model of the rule
        members_all.update(members)
        for m in members:
            if m in unavailable:  # modified case: one refused call, HTTP 404, no value, no token counter
                used.append(dict(provider=m.split(":", 1)[0], model_requested=short(m), cell_id=f"{m}:{case}",
                                 attempts="1", http_status="404", tokens_prompt="", tokens_completion="",
                                 nature="modified case", _file="td3/modified-case-en.md (refused call)"))
            else:
                used += [r for r in rows.get((m, case), [])]
        if k is None and len(members) == 2:
            members = members[1:]  # the answer comes from the next model
        props = []
        for m in members:
            r = last.get((m, case))
            ok = r is not None and m not in unavailable and r["http_status"].strip() == "200" and r["value"].strip() != ""
            props.append(SimpleNamespace(provider=m.split(":", 1)[0], model_requested=short(m),
                                         value=int(float(r["value"])) if ok else None,
                                         verdict="executed" if ok else "error"))
        if k is None:
            v = props[0].value
            outcome[case] = ("abstention" if v is None else "correct" if v == ref[case] else "incorrect", v, "")
        else:
            d = vote(props, k)
            v = d["value"] if d["consensus"] else None
            outcome[case] = ("abstention" if v is None else "correct" if v == ref[case] else "incorrect", v,
                             f'{d["votes"]}/{len(members)}')
    detail, att, fail, known, costed, tin, tout, total, na = [], 0, 0, 0, 0, 0, 0, 0.0, False
    for r in used:
        m = f'{r["provider"]}:{r["model_requested"]}'
        att += 1
        p = price_for(m, prices)
        tp, tc = r["tokens_prompt"].strip(), r["tokens_completion"].strip()
        cost = None
        if tp == "" or tc == "":
            fail += 1
            if r["http_status"].strip() in ("", "0"):
                na = True  # network error: no status, no counter -> N/A
            else:
                cost = 0.0  # refused before any answer, HTTP status is the proof
        else:
            known += 1
            tin, tout = tin + int(tp), tout + int(tc)
            if p:
                costed += 1
                cost = (int(tp) * p["pin"] + int(tc) * p["pout"]) / 1_000_000
                total += cost
        detail.append(dict(configuration=cfg["name"], trace_file=r["_file"], cell_id=r["cell_id"],
                           attempt=r["attempts"], http_status=r["http_status"], input_tokens=tp, output_tokens=tc,
                           price_line=(p["where"] if p else "no paid route of the exact same model"),
                           input_usd_per_million=(p["pin"] if p else ""), output_usd_per_million=(p["pout"] if p else ""),
                           cost_usd=fnum(cost, 8)))
    api = None if (na or costed < known) else total
    natures = sorted({r["nature"] for r in used})
    priced = [(m, price_for(m, prices)) for m in sorted(members_all)]
    counts = {s: sum(1 for o in outcome.values() if o[0] == s) for s in ("correct", "incorrect", "abstention")}
    return dict(
        row=dict(
            configuration=cfg["name"], panel=cfg["panel"], threshold=cfg["threshold"],
            nature=" + ".join(natures), attempts=att, access_failures=fail, known_usage_attempts=known,
            costed_attempts=costed, coverage=f"{costed}/{known}" + (f" ({100 * costed / known:.0f} %)" if known else ""),
            input_tokens=tin, output_tokens=tout, api_equivalent_usd_ex_tax=fnum(api, 8),
            known_subtotal_usd_ex_tax=("" if api is not None else fnum(total, 8)),
            api_equivalent_per_question_usd_ex_tax=fnum(None if api is None else api / N, 8),
            actual_spend_usd_ex_tax="0", actual_spend_evidence=FREE_EVIDENCE,
            correct=counts["correct"], incorrect=counts["incorrect"], abstentions=counts["abstention"],
            price_date="; ".join(f"{short(m)}: {p['date']}" if p else f"{short(m)}: N/A" for m, p in priced),
            price_source="; ".join(f"{short(m)}: {p['source']} ({p['where']})" if p
                                   else f"{short(m)}: N/A, no paid route of the exact same model" for m, p in priced),
            trace_file="; ".join(sorted({r["_file"] for r in used})),
            limitations=("20 questions of one test bench; " +
                         ("replayed rows of the day model; " if "replay" in natures else "") +
                         ("modified case: calls to the withdrawn model are refused (HTTP 404, 0 USD); " if "modified case" in natures else "") +
                         ("total N/A: a model has no dated paid price, see coverage; " if api is None else "") +
                         "calls refused before any answer cost 0 and stay in attempts")),
        api=api, subtotal=total, outcome=outcome, detail=detail)


# ---- Decision maths ------------------------------------------------------------------------------
def total_cost(res, e=E, a=A, wrong=None):
    w = res["row"]["incorrect"] / N if wrong is None else wrong
    part = w * e + res["row"]["abstentions"] / N * a
    return part, (None if res["api"] is None else res["api"] / N + part)


def wilson(k, n=N, z=1.96):
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, c - h), min(1.0, c + h)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="td3")
    ap.add_argument("--tag", default="", help="suffix of the output files, e.g. modified")
    ap.add_argument("--prices", default="td3/day-prices.csv")
    ap.add_argument("--day-traces", default="td3/traces-day-model.csv")
    ap.add_argument("--price", action="append", default=[], help="override: provider:model=in,out (USD/M tokens)")
    ap.add_argument("--withdrawn", action="append", default=[], help="member withdrawn: each call refused, HTTP 404, no vote")
    a = ap.parse_args()
    sfx = f"-{a.tag}" if a.tag else ""
    global TD3
    TD3 = ROOT / a.out_dir
    TD3.mkdir(parents=True, exist_ok=True)

    ref = {r["case_id"]: int(r["revenue_cents"]) for r in read_csv(ROOT / "td1/reference-td1.csv")}
    rows_all = []
    for f in ("td1/traces-td1.csv", a.day_traces):
        for r in read_csv(ROOT / f):
            r["_file"] = rel(ROOT / f)
            if f != "td1/traces-td1.csv" and not r.get("nature", "").strip():
                r["nature"] = "replay"
            rows_all.append(r)
    day_members = {f'{r["provider"]}:{r["model_requested"]}' for r in rows_all if r["_file"] == rel(ROOT / a.day_traces)}
    if len(day_members) != 1:
        sys.exit(f"expected one model in {a.day_traces}, found {day_members}")
    day = day_members.pop()
    rows, last = {}, {}
    for r in rows_all:
        k = (f'{r["provider"]}:{r["model_requested"]}', r["case_id"])
        rows.setdefault(k, []).append(r)
        if k not in last or int(r["attempts"] or 1) >= int(last[k]["attempts"] or 1):
            last[k] = r
    prices = load_prices(ROOT / a.prices, a.price)
    vote = load_vote()
    res = [evaluate(c, rows, last, prices, ref, vote, set(a.withdrawn)) for c in configurations(day)]

    out = TD3 / f"configuration-comparison{sfx}.csv"
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]["row"]))
        w.writeheader()
        for r in res:
            w.writerow(r["row"])
    with open(TD3 / f"cost-detail{sfx}.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]["detail"][0]))
        w.writeheader()
        for r in res:
            w.writerows(r["detail"])

    # decision: a customer figure needs a quorum -> candidates are the quorum lines 4 and 5
    for r in res:
        r["part"], r["total"] = total_cost(r)
    quorums = [r for r in res if r["row"]["configuration"][0] in "45"]
    rec = min(quorums, key=lambda r: (r["part"], r["subtotal"]))
    alt = res[1]  # gpt-oss-120b alone, the best single model of TD1
    # tipping point between alt and rec
    da = (rec["api"] or 0) / N - (alt["api"] or 0) / N
    dw = (alt["row"]["incorrect"] - rec["row"]["incorrect"]) / N
    dab = (rec["row"]["abstentions"] - alt["row"]["abstentions"]) / N
    if rec["api"] is None and alt["total"] is not None:
        x = alt["total"] - (rec["subtotal"] / N + rec["part"])
        tip = dict(moves="API-equivalent cost per question of the calls of the recommended configuration that have no dated price (x)",
                   value=x, unit="USD per question",
                   equation=f"{fnum(alt['api'] / N, 8)} + {alt['row']['incorrect']}/20 x {E:g} + {alt['row']['abstentions']}/20 x {A:g}"
                            f" = {fnum(rec['subtotal'] / N, 8)} + x + {rec['row']['incorrect']}/20 x {E:g} + {rec['row']['abstentions']}/20 x {A:g}")
    elif dw != 0:
        tip = dict(moves="cost of an error E", value=(da + dab * A) / dw, unit="USD",
                   equation=f"{alt['row']['incorrect']}/20 x E + {alt['row']['abstentions']}/20 x {A:g} + {fnum((alt['api'] or 0)/N, 8)}"
                            f" = {rec['row']['incorrect']}/20 x E + {rec['row']['abstentions']}/20 x {A:g} + {fnum((rec['api'] or 0)/N, 8)}")
    elif dab != 0:
        tip = dict(moves="cost of an abstention A", value=(-da) / dab, unit="USD",
                   equation=f"same wrong answers ({alt['row']['incorrect']}/20), so E cannot change the decision; "
                            f"{alt['row']['abstentions']}/20 x A + {fnum((alt['api'] or 0)/N, 8)} = {rec['row']['abstentions']}/20 x A + {fnum((rec['api'] or 0)/N, 8)}")
    else:
        tip = dict(moves="price of the calls", value=None, unit="", equation="same wrong answers and abstentions: only the call cost decides")
    kw = rec["row"]["incorrect"]
    lo, hi = wilson(kw)
    part_hi, tot_hi = total_cost(rec, wrong=hi)
    pr = {m: price_for(m, prices) for m in sorted({G120, G20, QW, CO, DO, day})}
    results = dict(rec_subtotal_per_q=rec["subtotal"] / N, prices=pr, configs=[r["row"]["configuration"] for r in res], day_model=day, use_case=USE_CASE, E=E, A=A, recommended=rec["row"]["configuration"],
                   alternative=alt["row"]["configuration"], tipping=tip, wilson=[lo, hi], wrong_of_20=kw,
                   total_at_upper=tot_hi, part_at_upper=part_hi,
                   lines={r["row"]["configuration"]: dict(part=r["part"], total=r["total"], api=r["api"],
                          subtotal=r["subtotal"], **{k: r["row"][k] for k in ("correct", "incorrect", "abstentions")},
                          outcome=r["outcome"]) for r in res})
    (TD3 / f"results{sfx}.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    print(f"day model: {day}")
    for m in sorted({G120, G20, QW, CO, DO, day}):
        p = price_for(m, prices)
        print(f"  price {m}: " + (f"{p['pin']} / {p['pout']} USD/M ({p['where']}, {p['date']})" if p else "N/A"))
    for r in res:
        x = r["row"]
        print(f"{x['configuration']:<28} att={x['attempts']:>3} cov={x['coverage']:<12} api={x['api_equivalent_usd_ex_tax']:<11}"
              f" sub={fnum(r['subtotal'], 6)} C/I/A={x['correct']}/{x['incorrect']}/{x['abstentions']}"
              f" total/q={fnum(r['total'], 4)} (errors+abst {r['part']:.4f})")
    print("recommended:", rec["row"]["configuration"], "| tipping:", tip, "| wilson:", lo, hi, "| total at upper:", tot_hi)
    print("wrote", rel(out))


if __name__ == "__main__":
    main()
