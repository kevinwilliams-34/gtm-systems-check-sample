"""Read-only GTM Systems Check. Reads data/*.csv, writes results.json. Standard library only."""
import csv, json, statistics as st
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
H = Path(__file__).parent; NOW = datetime(2026, 11, 30, 17)
load = lambda n: list(csv.DictReader(open(H / "data" / n)))
ts = lambda s: datetime.strptime(s, "%Y-%m-%d %H:%M"); day = lambda s: datetime.strptime(s, "%Y-%m-%d")
dom = lambda s: s.strip().lower().removeprefix("www.")
status = lambda s: s.strip().lower().replace(" ", "_")
co, bill, deals, leads, chg = map(load, ["crm_companies.csv", "billing.csv", "crm_deals.csv", "demo_requests.csv", "field_changes.csv"])
gone = {u["name"]: day(u["left_on"]) for u in load("users.csv") if u["active"] == "no"}

# 1. Demo requests sent to someone who left, and never answered (a day old or more)
old = [l for l in leads if ts(l["requested"]) <= NOW - timedelta(days=1)]
mis = [l for l in old if l["owner"] in gone and ts(l["requested"]) >= gone[l["owner"]]]
since = [l for l in old if ts(l["requested"]) >= min(gone.values())]
ok = [l for l in since if l not in mis]
hrs = lambda ls: [(ts(l["first_contact"]) - ts(l["requested"])).total_seconds() / 3600 for l in ls if l["first_contact"]]
lead = dict(since=len(since), misrouted=len(mis), unanswered=sum(not l["first_contact"] for l in mis),
            others=len(ok), others_unanswered=sum(not l["first_contact"] for l in ok), others_median_hours=round(st.median(hrs(ok)), 1),
            ids=[l["request_id"] for l in mis if not l["first_contact"]])

# 2. Monthly revenue: CRM vs billing, explained to the dollar
g = defaultdict(list)
for c in co: g[dom(c["domain"])].append(c)
B = {dom(b["domain"]): b for b in bill}
crm = sum(int(c["monthly_revenue"]) for c in co)
paying = {d: b for d, b in B.items() if status(b["status"]) != "canceled"}
billed = sum(int(b["monthly_revenue"]) for b in paying.values())
extra = sum(sum(int(c["monthly_revenue"]) for c in v[1:]) for v in g.values())
first = {d: int(v[0]["monthly_revenue"]) for d, v in g.items()}
canceled = [d for d, b in B.items() if status(b["status"]) == "canceled" and first.get(d, 0)]
canc = sum(first[d] for d in canceled)
diff = {d: first.get(d, 0) - int(b["monthly_revenue"]) for d, b in paying.items()}
price = sum(diff.values())
unbilled = sum(v for d, v in first.items() if d not in B)
assert crm - extra - canc - price - unbilled == billed, "revenue bridge does not add up"
rev = dict(crm=crm, billing=billed, gap=crm - billed, double_counted=extra, canceled=canc, canceled_count=len(canceled),
           price=price, price_count=sum(v != 0 for v in diff.values()), no_billing=unbilled)

# 3. Past-due customers (the CRM has no billing status at all), and spellings a filter would miss
pd = [b for b in bill if status(b["status"]) == "past_due"]
late = dict(count=len(pd), monthly=sum(int(b["monthly_revenue"]) for b in pd), over_30=sum(int(b["days_past_due"]) > 30 for b in pd),
            spellings=sorted({b["status"] for b in pd}), exact_match=sum(b["status"] == "past_due" for b in pd))

# 4. AI notes replacing a person's edit within 48 hours
h = defaultdict(list)
for c in chg: h[c["deal_id"], c["field"]].append(c)
over, human = [], 0
for k, v in h.items():
    v.sort(key=lambda c: ts(c["changed"]))
    human += sum(c["changed_by"] != "AI notetaker" for c in v)
    over += [(a, b) for a, b in zip(v, v[1:]) if b["changed_by"] == "AI notetaker" != a["changed_by"] and ts(b["changed"]) - ts(a["changed"]) <= timedelta(hours=48)]
ai = dict(human_edits=human, overwritten=len(over))

# 5. Open deals that are past their close date or quiet for 30+ days
op = [d for d in deals if d["stage"] != "Closed won"]
past = {d["deal_id"] for d in op if day(d["close_date"]).date() < NOW.date()}
quiet = {d["deal_id"] for d in op if (NOW.date() - day(d["last_activity"]).date()).days > 30}
val = lambda ids: sum(int(d["annual_amount"]) for d in op if d["deal_id"] in ids)
pipe = dict(open=len(op), value=val({d["deal_id"] for d in op}), past=len(past), quiet=len(quiet), either=len(past | quiet), either_value=val(past | quiet), both=len(past & quiet))

# 6. Duplicate companies
dup = dict(groups=sum(len(v) > 1 for v in g.values()), extra=sum(len(v) - 1 for v in g.values()), records=len(co),
           exact_match=len(co) - len({c["domain"] for c in co}))

# Working well: every closed-won deal has a billing account
C = {c["company_id"]: c for c in co}; won = [d for d in deals if d["stage"] == "Closed won"]
good = dict(won=len(won), in_billing=sum(dom(C[d["company_id"]]["domain"]) in B for d in won))

# A preview of fixes. Nothing here is ever applied.
prev = []
l = next(l for l in mis if not l["first_contact"]); prev.append([l["request_id"], "Owner", l["owner"], "Ana Ruiz", "Owner left the company"])
c = g[sorted(canceled)[0]][0]; prev.append([c["company_id"], "Monthly revenue", f"${int(c['monthly_revenue']):,}", "$0", "Canceled in billing"])
d = sorted(d for d, v in diff.items() if v > 0)[0]; c = g[d][0]; prev.append([c["company_id"], "Monthly revenue", f"${int(c['monthly_revenue']):,}", f"${int(B[d]['monthly_revenue']):,}", "Billing owns this number"])
a, b = over[0]; prev.append([a["deal_id"], "Next step", b["new_value"], a["new_value"], f"AI replaced {a['changed_by']}’s note"])
r = dict(leads=lead, revenue=rev, past_due=late, ai=ai, pipeline=pipe, duplicates=dup, healthy=good, preview=prev)
(H / "results.json").write_text(json.dumps(r, indent=1)); print(json.dumps(r))
