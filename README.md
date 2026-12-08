# Marketing Campaign Analytics — UCI Bank Marketing

A marketing-analytics project for a Business Analyst / Marketing
Analyst portfolio, by **Biraj Malepati** (M.S. Business Analytics,
University of New Haven, Dec 2026).

## Business question

A bank runs direct phone marketing campaigns to sell term deposits.
Most calls do not convert — so who should the team call first, and
what actually drives a subscription? This project measures response
rates by customer and campaign segment, and turns them into a simple
call-priority list that uses only information known *before* the call.

## Data

- **Dataset:** Bank Marketing, UCI Machine Learning Repository,
  dataset 222. Direct marketing campaigns (phone calls) of a
  Portuguese banking institution, May 2008 – Nov 2010.
- **Download (verified 2026-12-08, no login required):**
  `https://archive.ics.uci.edu/static/public/222/bank+marketing.zip`
  — the zip contains `bank-additional.zip`, which contains
  `bank-additional/bank-additional-full.csv` (41,188 rows, 21 columns,
  semicolon-separated).
- **Licence:** Creative Commons Attribution 4.0 International
  (CC BY 4.0). DOI: 10.24432/C5K306.
  Creators: Sérgio Moro, Paulo Rita and Paulo Cortez (2014).
  Citation: Moro, S., Rita, P., & Cortez, P. (2014). Bank Marketing
  [Dataset]. UCI Machine Learning Repository.
- **Raw file:** `data/raw/bank-additional-full.csv` (5.8 MB) is
  committed so the project runs offline.
- **After cleaning:** 41,176 rows (12 exact duplicates removed),
  4,639 subscribers — overall response rate **11.27%**.
  Missing values: 0. Codes of "unknown" were kept as a category, not
  dropped — e.g. `default` is unknown for 8,596 contacts.

## Methods

1. **Clean** — drop exact duplicates, keep "unknown" as a category,
   add `subscribed` (y = "yes") and an age band.
2. **Segment** — response rate, contacts and subscribers by job,
   education, marital status, contact type, month, previous campaign
   outcome, age band, and number of contacts in this campaign.
3. **Prioritise** — a call-priority table built only from
   pre-call information, with lift versus the overall rate.
4. **Guard against leakage** — call `duration` is reported as a
   diagnostic only. It is known only after a call happens, so it
   must not be used to choose who to call.

## Results (actually obtained by running `src/analyse.py`, 2026-12-08)

| Segment | Contacts | Response rate | Lift vs overall (11.27%) |
|---|---:|---:|---:|
| Previous campaign = success | 1,373 | **65.1%** | **5.78×** |
| Student or retired | 2,593 | 27.3% | 2.43× |
| Contacted by cellular | 26,135 | 14.7% | 1.31× |
| Contacted by telephone | 15,041 | 5.2% | 0.46× |
| Previous campaign failed / never contacted | 39,803 | 9.4% | 0.84× |

Other findings, all from the run:

- **Previous outcome is the strongest signal.** Previous-success
  clients subscribed at 65.1%, versus 8.8% for clients never
  contacted before, and 14.2% for a previous failure.
- **Channel matters.** Cellular 14.7% vs telephone 5.2%.
- **Job matters.** Students subscribed at 31.4% and retired clients
  at 25.2%; blue-collar clients were lowest at 6.9%.
- **Age is U-shaped.** Age 60+ subscribed at 39.6% and under-30s at
  16.3%, versus 7.9% for ages 40–49.
- **More calls did not help.** First contact in this campaign: 13.0%;
  2 contacts: 11.5%; 3+ contacts: 8.7%.
- **Month looks dramatic but is partly small samples.** March 50.5%,
  December 48.9%, September 44.9% and October 43.9% look far above
  May (6.4%), but those four months together are only 2,015 contacts
  versus 13,767 in May. Treat the month effect as a flag to
  investigate, not a proven cause.
- **Call duration is not a targeting signal.** Median duration was
  449 seconds for subscribers vs 164 seconds for non-subscribers —
  but duration is only known after the call, so using it to target
  would be leakage.

Full segment tables are in `outputs/response_by_*.csv`, and the full
write-up is in `outputs/results_summary.md`.

![Subscription rate by job](outputs/response_by_job.png)
![Subscription rate by previous outcome](outputs/response_by_poutcome.png)
![Subscription rate by age band](outputs/response_by_age_band.png)
![Contacts vs subscription rate by month](outputs/response_by_month.png)

## Tech stack

Python 3.10+, pandas, NumPy, Matplotlib. See `requirements.txt`.

## How to run

```bash
pip install -r requirements.txt
python download_data.py   # fetches the UCI zip and extracts bank-additional-full.csv (optional — the file is already included)
python src/analyse.py     # cleans, segments, writes outputs/
```

## Folder structure

```
marketing-campaign-analytics/
├── README.md
├── requirements.txt
├── download_data.py          # fetches the public UCI Bank Marketing zip
├── src/
│   └── analyse.py            # cleaning, segmentation, call priority, charts
├── data/
│   ├── raw/bank-additional-full.csv   # public source data, as downloaded (5.8 MB)
│   └── cleaned/sample_1000.csv        # 1,000-row sample of the cleaned data
│                                       # (full cleaned file, 41,176 rows, is generated on run)
└── outputs/
    ├── response_by_job.png
    ├── response_by_poutcome.png
    ├── response_by_age_band.png
    ├── response_by_month.png
    ├── response_by_*.csv     # response rate / contacts / subscribers per segment
    ├── call_priority.csv
    └── results_summary.md
```

## Connection to my other work

The same segmentation and prioritisation thinking — find the
highest-response segments first, check whether a signal is available
before the decision, and do not confuse correlation with cause — is
what I used in my marketing internship at New Digital Media Service,
where campaign work contributed to a 40% increase in social media
engagement, and in my Port Authority capstone, where I separated
real drivers of traffic from weather and calendar effects that
looked important but were not.
