# Sample GTM Systems Check

**A read-only RevOps & CRM integrity audit built in zero-dependency Python — demonstrated on synthetic data for a fictional SaaS company (*Larkfield*).**

**[View the live interactive report →](https://kevinwilliams-34.github.io/gtm-systems-check-sample/)**

---

## Why This Exists

When stepping into a RevOps or GTM Systems role, the fastest way to build trust isn't guessing—it's running a reproducible, read-only audit across CRM, billing, routing, and deal activity data to produce:
1. **A clear system map** of how revenue tools actually connect (and where they drift),
2. **A ranked, dollar-quantified fix list** distinguishing real revenue leakage from cosmetic noise, and
3. **A dry-run preview of every proposed change** before a single record is touched.

---

## What `check.py` Audits (6 Concrete Checks + Assertion-Checked Bridge)

Every check runs read-only over `data/*.csv` and writes structured findings to `results.json`:

| Check | Operational Failure Mode Detected | Sample Finding (`Larkfield`) |
| --- | --- | --- |
| **1. Lead Routing Hygiene** | Inbound demo requests assigned to departed reps (24h+ old) with no first contact vs. active-rep SLA baseline | **30** misrouted leads (**25** unanswered) vs. **0** unanswered / 5.7h median for active reps |
| **2. CRM vs. Billing MRR Bridge** | Exact dollar-for-dollar reconciliation (`assert crm - duplicates - canceled - price_drift - unbilled == billing`) | **\$10,030/mo gap** explained to the dollar: \$3,220 double-counted, \$5,810 canceled (9 accts), \$1,000 price drift (18 accts) |
| **3. Billing Status Visibility & Drift** | Past-due customers missing from CRM, plus case/whitespace spelling variants a naive exact filter misses | **11** past-due accts (**\$7,190/mo**, 5 over 30 days) across 3 spellings (`Past Due`, `past due`, `past_due`; exact filter catches only 2) |
| **4. AI Overwrite Guardrail Check** | AI notetaker overwriting human-authored deal fields within 48 hours of a rep's edit | **25** of **46** human edits overwritten within 48h |
| **5. Pipeline Stale / Slip Hygiene** | Open deals past close date or quiet for 30+ days inflating forecast coverage | **31** of **68** open deals (**\$219,480** of \$558,240) past close date or 30+ days quiet |
| **6. Domain-Normalized Duplicates** | Duplicate CRM company records hidden by casing or `www.` prefix differences | **19** duplicate groups (exact domain match finds only **10**) |

It also verifies **what is working well** (e.g., 32/32 Closed-Won deals present in billing) so teams don't break healthy handoffs while fixing broken ones.

---

## Guardrails & Engineering Trade-offs

- **Strictly read-only:** `check.py` reads CSV exports and emits `results.json` + a human-reviewable fix preview table (`record_id`, `field`, `current`, `proposed`, `reason`). Nothing is ever mutated automatically.
- **Reconciliation assertion:** The MRR bridge enforces `assert crm - extra - canc - price - unbilled == billed`—if an unexplained dollar appears, the audit fails loudly instead of shipping a silent reporting mismatch.
- **Normalization before matching:** Domains strip whitespace, lowercase, and `www.`; statuses normalize spaces/underscores before counting—catching issues that exact-match CRM views routinely miss.
- **Zero external dependencies:** Pure Python 3.9+ standard library (`csv`, `json`, `statistics`, `datetime`, `pathlib`) so anyone can inspect and reproduce the full pipeline in under a second.

---

## Repo Structure & Local Run

Requires **Python 3.9+** (no `pip install` needed):

```bash
python3 make_data.py && python3 check.py && python3 build.py
```

| File | Role |
| --- | --- |
| `make_data.py` | Generates deterministic synthetic datasets in `data/*.csv` (`crm_companies`, `billing`, `crm_deals`, `demo_requests`, `field_changes`, `users`) |
| `check.py` | Runs all 6 read-only integrity checks, validates the MRR bridge assertion, and writes `results.json` |
| `build.py` | Renders `results.json` into the self-contained static HTML report (`index.html`) published via GitHub Pages |
| `index.html` | Live report hosted at [kevinwilliams-34.github.io/gtm-systems-check-sample](https://kevinwilliams-34.github.io/gtm-systems-check-sample/) |
