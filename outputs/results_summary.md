# Marketing campaign analytics — results

Run on 2026-12-08 from `data/raw/bank-additional-full.csv`
(UCI Bank Marketing, CC BY 4.0 — see README).

## Data after cleaning
- Raw rows: 41,188
- Exact duplicates removed: 12
- Clean rows: 41,176
- Subscribers (y = yes): 4,639 — overall response rate 11.27%
- Missing values: 0
- "Unknown" codes were kept as a category, not dropped — e.g. `default`
  is unknown for 8,596 contacts.

## What actually drove subscriptions
- **Previous outcome is the strongest signal.** Clients whose previous
  campaign ended in success subscribed at
  65.1%
  (n=1,373, lift 5.8x the overall rate),
  versus 8.8%
  for clients never contacted before.
- **Channel matters.** Cellular contacts subscribed at
  14.7%,
  versus 5.2% by telephone.
- **Job matters.** The highest-response job was student at
  31.4%; students (31.4%)
  and retired clients (25.2%) were far above the overall rate, while
  blue-collar clients were lowest at 6.9%.
- **Age is U-shaped.** Clients aged 60+ subscribed at
  39.6% and under-30s at
  16.3%, versus 7.9% for 40–49.
- **More calls in this campaign did not help.** First contact: 13.0%;
  2 contacts: 11.5%; 3+ contacts: 8.7%. Repeated calling shows
  diminishing returns in this data.
- **Month looks dramatic but is partly small samples.** March (50.5%),
  December (48.9%), September (44.9%) and October (43.9%) look far
  above May (6.4%), but those four months together are only
  2,015 contacts,
  versus 13,767 in May. Treat the month effect as a flag to investigate,
  not a proven cause.
- **Call duration is not a targeting signal.** Median duration was
  449 seconds for subscribers vs
  164 seconds for non-subscribers — but duration is
  only known after a call happens, so using it to choose who to call
  would be leakage.

## Call priority (pre-call information only)
|  | contacts | response_rate | lift_vs_overall |
|---|---|---|---|
| Tier 1 — previous campaign was a success | 1,373.000 | 0.651 | 5.780 |
| Tier 2 — student or retired | 2,593.000 | 0.273 | 2.430 |
| Tier 3 — contacted by cellular | 26,135.000 | 0.147 | 1.310 |
| Tier 4 — contacted by telephone | 15,041.000 | 0.052 | 0.460 |
| Tier 5 — previous campaign failed / never contacted | 39,803.000 | 0.094 | 0.840 |

## Files
- `outputs/response_by_job.png` / `response_by_poutcome.png` /
  `response_by_age_band.png` / `response_by_month.png`
- `outputs/response_by_*.csv` — response rate, contacts and subscribers per segment
- `outputs/call_priority.csv` — the priority table above
- `data/cleaned/bank_additional_clean.csv` — cleaned data (41,176 rows),
  generated when you run the script (git-ignored; a 1,000-row sample is
  committed as `data/cleaned/sample_1000.csv`)
