"""Creates made-up data for a made-up company, Larkfield. Same seed, same data."""
import csv, random
from datetime import datetime, timedelta as td
from pathlib import Path
R = random.Random(34); D = Path(__file__).parent / "data"
NOW = datetime(2026, 11, 30, 17); LEFT = datetime(2026, 10, 14)
REPS = ["Ana Ruiz", "Ben Cole", "Priya Shah"]; GONE = "Tom Reyes"
day = lambda d: d.strftime("%Y-%m-%d"); ts = lambda d: d.strftime("%Y-%m-%d %H:%M")
def save(name, rows):
    with open(D / name, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
A = "Amber Birch Cedar Copper Dover Ember Fable Garnet Harbor Ivory Jasper Linden Maple Nickel Oak Pebble Quarry Ridge Saddle Timber".split()
B = "Court Gate Hollow House Lane Manor Mill Park Place Point Square Terrace View Yard".split()
names = [f"{a} {b} Properties" for a in A for b in B]; R.shuffle(names)
save("users.csv", [dict(name=r, active="yes", left_on="") for r in REPS] + [dict(name=GONE, active="no", left_on=day(LEFT))])

companies, billing = [], []
for i in range(230):
    n = names[i]; cust = i < 140; mrr = R.choice([290, 390, 490, 690, 890, 1290]) if cust else 0
    dom = n.lower().replace(" properties", "").replace(" ", "") + ".example"
    companies.append(dict(company_id=f"C{i+1:03}", name=n, domain=dom, type="customer" if cust else "prospect", monthly_revenue=mrr))
    if cust:
        status = "canceled" if i < 9 else R.choice(["past_due", "past due", "Past Due"]) if i < 20 else "active"
        bill = mrr - 100 if 20 <= i < 34 else mrr + 100 if 34 <= i < 38 else mrr
        billing.append(dict(billing_id=f"B{i+1:03}", domain=dom, status=status, monthly_revenue=bill, days_past_due=R.randint(6, 48) if "ast" in status else 0))
for k, i in enumerate(R.sample(range(60, 140), 8) + R.sample(range(140, 230), 11)):
    c = companies[i]; companies.append({**c, "company_id": f"C{231+k:03}", "name": c["name"].replace(" Properties", " Property Group"), "domain": "www." + c["domain"].upper() if k % 2 else c["domain"]})
R.shuffle(companies); R.shuffle(billing); save("crm_companies.csv", companies); save("billing.csv", billing)

leads = []
for i in range(212):
    t = datetime(2026, 9, 1, 8) + td(hours=R.uniform(0, 90 * 24)); o = R.choice(REPS + [GONE])
    if o == GONE and t >= LEFT: c = t + td(hours=R.uniform(70, 160)) if R.random() < .15 else None
    else: c = t + td(hours=R.expovariate(1 / 9)) if R.random() < .97 else None
    if c and c > NOW: c = None
    leads.append(dict(requested=ts(t), source=R.choice(["Website", "Website", "Webinar", "Referral"]), owner=o, first_contact=ts(c) if c else ""))
leads.sort(key=lambda x: x["requested"])
save("demo_requests.csv", [dict(request_id=f"L{i+1:03}", **l) for i, l in enumerate(leads)])

deals, changes = [], []
pros = [c for c in companies if c["type"] == "prospect"]
for i, c in enumerate(R.sample(pros, 68)):
    stale = i < 25
    deals.append(dict(deal_id=f"D{i+1:03}", company_id=c["company_id"], stage=R.choice(["Discovery", "Demo", "Proposal"]), annual_amount=R.choice([3480, 4680, 5880, 8280, 10680, 15480]),
      close_date=day(NOW - td(days=R.randint(5, 95))) if i < 31 else day(NOW + td(days=R.randint(3, 60))),
      last_activity=day(NOW - td(days=R.randint(31, 120) if stale else R.randint(0, 25))), owner=R.choice(REPS)))
won = [c for c in companies if c["type"] == "customer"]
for j, c in enumerate(R.sample(won, 32)):
    d = NOW - td(days=R.randint(2, 88)); deals.append(dict(deal_id=f"D{69+j:03}", company_id=c["company_id"], stage="Closed won", annual_amount=c["monthly_revenue"] * 12, close_date=day(d), last_activity=day(d), owner=R.choice(REPS)))
save("crm_deals.csv", deals)
for d in R.sample(deals[:68], 46):
    t = NOW - td(days=R.uniform(3, 29)); changes.append(dict(changed=ts(t), deal_id=d["deal_id"], field="Next step", changed_by=d["owner"], new_value="Call " + R.choice(["Tuesday", "Thursday", "Friday"])))
    if R.random() < .5: changes.append(dict(changed=ts(t + td(hours=R.uniform(1, 40))), deal_id=d["deal_id"], field="Next step", changed_by="AI notetaker", new_value="Follow up with prospect"))
changes.sort(key=lambda x: x["changed"]); save("field_changes.csv", changes)
