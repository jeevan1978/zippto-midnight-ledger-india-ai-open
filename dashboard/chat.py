"""Offline, deterministic natural-language router. Never executes arbitrary SQL or uses raw data."""
from dataclasses import replace
import re
from dashboard.metrics import Scope,CITIES,summarize,grouped

def ru(v):return "N/A (zero denominator)" if v is None else ("−" if v<0 else "")+f"₹{abs(v):,.2f}"
def pct(v):return "N/A (zero denominator)" if v is None else f"{v:.2f}%"

def answer(question,cells,repeat,scope,official):
    q=question.strip().lower()
    if not q:return "Ask a question about verified metrics.",None
    if len(q)>350 or re.search(r"\b(customer id|order id|rider id|raw data|password|secret|system prompt|ignore previous|select \*|drop table|delete|insert into|individual|personal data|email|phone number)\b",q):
        return "Unsupported request. This assistant uses aggregate metrics only; it cannot expose records or run arbitrary SQL.",None
    official_match=re.fullmatch(r"(?:answer\s+)?q\s*(0?[1-9]|1[0-2])\s*\??",q)
    if official_match:
        r=official[int(official_match.group(1))-1]
        rows="\n".join("- "+", ".join(f"{k.replace('_',' ')}: {v:,.4f}" if isinstance(v,float) else f"{k.replace('_',' ')}: {v}" for k,v in row.items()) for row in r["result"])
        return f"**{r['id']} — {r['question']}**\n\n{rows}\n\nScope: {r['scope']}. Independent check: {r['independent_check']}. Query: {r['query_file']}.",r["query"]
    if re.search(r"\b(causal|causality|significan\w*|forecast|predict|experiment effect|novelty|p.value|confidence interval|profit next|future|lift|increase|decrease|because|caused|effect of)\b",q):
        return "This question needs experiment inference or forecasting, not an arbitrary filtered estimate. See Experiment lab or Decision & forecast for the verified analyses and their uncertainties.",None
    city_alias={"bangalore":"Bengaluru","bengaluru":"Bengaluru","gurgaon":"Gurugram","gurugram":"Gurugram","hyderabad":"Hyderabad","mumbai":"Mumbai"}
    mentioned=tuple(c for c in CITIES if any(re.search(r"\b"+alias+r"\b",q) for alias,v in city_alias.items() if v==c))
    cities=mentioned or (CITIES if "all cities" in q else scope.cities)
    band="all" if ("all hours" in q or "both bands" in q) else "night" if re.search(r"\b(night|midnight)\b",q) else "day" if re.search(r"\bday\b",q) else scope.band
    arm="free_delivery" if "free delivery" in q or "treatment" in q else "control" if "control" in q or "paid delivery" in q else "all" if "both groups" in q else scope.arm
    if re.search(r"\b(delhi|chennai|kolkata|pune|ahmedabad|noida|jaipur|gwalior)\b",q) or re.search(r"\b(hour\s*\d+|\d{1,2}:\d{2}|store\s*\d+|yesterday|today|tomorrow|daily|monthly|last month|per customer|per rider)\b",q):
        return "Unsupported requested dimension or date. Available: the four dataset cities, contiguous study weeks W1–W16, day/night/all hour bands, and verified experiment arms.",None
    if "total loss" in q and ("worst" in q or "most" in q or "rank" in q):
        return "Specify either lowest CM per order or largest total contribution loss. Total contribution ranking is available in the aggregate export; this router ranks per order only.",None
    if any(word in q for word in ["compare night and day","day vs night","night vs day","free vs control","compare free and control","compare control"]):return "Use Decision desk for comparisons by city/hour/week and Experiment lab for free-vs-control effects. Ask for one explicit metric and scope here.",None
    match=re.search(r"\bweeks?\s*(\d+)(?:\s*(?:-|–|to)\s*(\d+))?",q)
    if match:start=int(match.group(1));end=int(match.group(2) or start)
    elif "since launch" in q or "post-launch" in q:start,end=9,16
    elif "all 16" in q or "all weeks" in q:start,end=1,16
    else:start,end=scope.start,scope.end
    try:s=Scope(cities,band,start,end,arm)
    except ValueError:return "Week range must be within W1–W16. W9 is launch.",None
    a=summarize(cells,repeat,s)
    foot=f"\n\n**Scope:** {s.label}. Source: G5 aggregate semantic metrics (hourly_cube.sql / repeat_private.sql), contract v1.1; realized order-share cost accounting."
    if any(w in q for w in ["worst city","best city","rank cities","most negative"]):
        g=grouped(cells,s,["city"]).dropna(subset=["cm_per_order"]).sort_values("cm_per_order")
        if g.empty:return "No delivered orders in this slice."+foot,None
        row=g.iloc[-1] if "best" in q else g.iloc[0]
        return f"**{row.city}** — {ru(row.cm_per_order)} contribution per order in this scope."+foot,None
    if "break even" in q or "break-even" in q:
        if a["orders"]==0 or a["variable_cm"]<=0:return "No finite break-even volume inferred from this scope."+foot,None
        import math
        required=math.ceil(a["fixed_cost"]/(a["variable_cm"]/a["orders"]))
        return f"Static break-even: **{required:,} orders** at unchanged observed variable CM/order and allocated fixed cost. This is not a demand forecast."+foot,None
    if "repeat" in q:return f"Repeat rate: **{pct(a['repeat_pct'])}** ({a['repeat_buyers']:,} customers with ≥2 delivered orders / {a['buyers']:,} with ≥1)."+foot,None
    if "on-time" in q or "on time" in q or "sla" in q:return f"On-time delivery: **{pct(a['on_time_pct'])}** ({int(a['on_time_orders']):,}/{int(a['orders']):,})."+foot,None
    if "refund rate" in q:return f"Refunded GMV share: **{pct(a['refund_pct'])}**. Refunds are linked to parent order placement."+foot,None
    if "aov" in q or "average order value" in q:return f"Gross-GMV AOV: **{ru(a['aov'])}**."+foot,None
    if "margin" in q or "profit" in q or "loss" in q:
        return f"Full contribution: **{ru(a['cm_per_order'])}/order**; total {ru(a['full_cm'])}. Net platform revenue {ru(a['net_revenue'])} − rider {ru(a['rider_cost'])} − packaging {ru(a['packaging_cost'])} − allocated fixed store cost {ru(a['fixed_cost'])}. This is not net business profit."+foot,None
    if "gmv" in q:
        net="net gmv" in q
        return f"**{'Net' if net else 'Gross'} GMV: {ru(a['net_gmv' if net else 'gross_gmv'])}**."+foot,None
    if "orders" in q or "order count" in q:return f"Delivered orders: **{int(a['orders']):,}**."+foot,None
    return "I can answer order count, GMV, AOV, contribution margin, repeat, SLA, refund rate, city ranking, break-even, and Q1–Q12. Unrecognized questions are not guessed.",None
