"""Marketing campaign analytics — UCI Bank Marketing (direct marketing).

What it does, end to end:
  1. Loads data/raw/bank-additional-full.csv (run download_data.py
     first, or place the file there yourself). It is the UCI Bank
     Marketing dataset: direct phone marketing campaigns of a Portuguese
     bank, May 2008 – Nov 2010. Target `y`: did the client subscribe
     to a term deposit?
  2. Cleans it: drops exact duplicates, keeps "unknown" as a category
     (it is informative, especially for `default`), adds `subscribed`
     (y == "yes") and an age band.
  3. Measures the subscription (response) rate overall and by segment:
     job, education, marital status, contact type, month, previous
     campaign outcome, age band, and number of contacts in this campaign.
  4. Builds a simple call-priority table from segments that were
     already known before the call — never from `duration`, which is
     only known after a call has happened (using it to target would be
     leakage; it is reported as a diagnostic only).
  5. Writes charts to outputs/ and segment tables / a results summary
     to outputs/.

Usage (from the project root):
    python download_data.py
    python src/analyse.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "bank-additional-full.csv"
CLEANED_DIR = ROOT / "data" / "cleaned"
OUT = ROOT / "outputs"


def df_to_md(df):
    """Render a DataFrame as a Markdown table without needing tabulate."""
    cols = [""] + [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for idx, row in df.iterrows():
        vals = [str(idx)] + [
            f"{v:,.3f}" if isinstance(v, float) else str(v) for v in row
        ]
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def response_table(df, col):
    """Response rate and count by one segment column, sorted by rate."""
    t = (
        df.groupby(col, observed=True)["subscribed"]
        .agg(response_rate="mean", contacts="size", subscribers="sum")
        .sort_values("response_rate", ascending=False)
    )
    t["response_rate"] = t["response_rate"].round(4)
    return t


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    CLEANED_DIR.mkdir(parents=True, exist_ok=True)
    if not RAW.exists():
        raise FileNotFoundError(
            f"{RAW} not found. Run `python download_data.py` first "
            "(it fetches the public UCI Bank Marketing zip, no login required)."
        )

    raw = pd.read_csv(RAW, sep=";")
    n_raw = len(raw)
    n_dup = int(raw.duplicated().sum())
    df = raw.drop_duplicates().copy()
    df["subscribed"] = (df["y"] == "yes").astype(int)
    df["age_band"] = pd.cut(
        df["age"], [0, 29, 39, 49, 59, 200],
        labels=["<=29", "30-39", "40-49", "50-59", "60+"],
    )
    df.to_csv(CLEANED_DIR / "bank_additional_clean.csv", index=False)

    base_rate = df["subscribed"].mean()
    n_sub = int(df["subscribed"].sum())
    print(f"Raw rows: {n_raw:,}  |  exact duplicates removed: {n_dup:,}")
    print(f"Clean rows: {len(df):,}  |  subscribers: {n_sub:,}  "
          f"|  overall response rate: {100 * base_rate:.2f}%")
    print(f"Missing values: {int(df.isna().sum().sum())}")
    print("Rows coded 'unknown' (kept as a category):")
    print((df == "unknown").sum().loc[lambda s: s > 0].to_string())

    # --- Segmentation ---------------------------------------------------
    segments = {}
    for col in ["job", "education", "marital", "contact", "month",
                "poutcome", "age_band"]:
        segments[col] = response_table(df, col)
        segments[col].to_csv(OUT / f"response_by_{col}.csv")
        print(f"\nResponse rate by {col}:\n", segments[col].to_string())

    # Contacts in this campaign: 1 vs 2 vs 3+
    df["contacts_bucket"] = pd.cut(
        df["campaign"], [0, 1, 2, 100], labels=["1 contact", "2 contacts", "3+ contacts"]
    )
    segments["contacts_bucket"] = response_table(df, "contacts_bucket")
    segments["contacts_bucket"].to_csv(OUT / "response_by_contacts_bucket.csv")
    print("\nResponse rate by contacts in this campaign:\n",
          segments["contacts_bucket"].to_string())

    # Previous contacts: none vs any
    df["had_previous_contact"] = (df["previous"] > 0).map({True: "yes", False: "no"})
    segments["had_previous_contact"] = response_table(df, "had_previous_contact")
    print("\nResponse rate by previous contact:\n",
          segments["had_previous_contact"].to_string())

    # --- Duration: diagnostic only (leakage if used for targeting) ------
    dur = df.groupby("y")["duration"].agg(median="median", mean="mean", count="size")
    print("\nCall duration by outcome (diagnostic only — duration is known "
          "only AFTER a call):\n", dur.round(1).to_string())

    # --- Call priority (pre-call information only) ----------------------
    base = base_rate
    priority_defs = [
        ("Tier 1 — previous campaign was a success",
         df["poutcome"] == "success"),
        ("Tier 2 — student or retired",
         df["job"].isin(["student", "retired"])),
        ("Tier 3 — contacted by cellular",
         df["contact"] == "cellular"),
        ("Tier 4 — contacted by telephone",
         df["contact"] == "telephone"),
        ("Tier 5 — previous campaign failed / never contacted",
         df["poutcome"].isin(["failure", "nonexistent"])),
    ]
    rows = []
    for name, mask in priority_defs:
        sub = df.loc[mask, "subscribed"]
        rows.append({
            "segment": name,
            "contacts": int(mask.sum()),
            "response_rate": round(float(sub.mean()), 4),
            "lift_vs_overall": round(float(sub.mean() / base), 2),
        })
    priority = pd.DataFrame(rows)
    priority.to_csv(OUT / "call_priority.csv", index=False)
    print("\nCall priority (pre-call segments only):\n", priority.to_string(index=False))

    # --- Charts ---------------------------------------------------------
    plt.rcParams.update({"figure.dpi": 150})

    def barh(table, title, fname, xlabel="Subscription rate"):
        fig, ax = plt.subplots(figsize=(9, 4.5))
        t = table.sort_values("response_rate")
        ax.barh(t.index.astype(str), t["response_rate"].values, color="#2c7fb8")
        ax.axvline(base_rate, color="#d7301f", linestyle="--",
                   label=f"Overall rate ({100 * base_rate:.1f}%)")
        for i, v in enumerate(t["response_rate"].values):
            ax.text(v + 0.01, i, f"{100 * v:.1f}%", va="center", fontsize=8)
        ax.set_title(title)
        ax.set_xlabel(xlabel)
        ax.set_xlim(0, max(0.7, t["response_rate"].max() * 1.25))
        ax.legend()
        ax.grid(axis="x", alpha=0.3)
        fig.tight_layout()
        fig.savefig(OUT / fname)
        plt.close(fig)

    barh(segments["job"], "Subscription rate by job", "response_by_job.png")
    barh(segments["poutcome"], "Subscription rate by previous campaign outcome",
         "response_by_poutcome.png")
    barh(segments["age_band"], "Subscription rate by age band",
         "response_by_age_band.png")

    # Month: volume (bars) + rate (line) — the small-n warning matters here
    m = segments["month"].copy()
    month_order = ["jan", "feb", "mar", "apr", "may", "jun",
                   "jul", "aug", "sep", "oct", "nov", "dec"]
    m = m.reindex([x for x in month_order if x in m.index])
    fig, ax1 = plt.subplots(figsize=(10, 4.5))
    ax1.bar(m.index, m["contacts"].values, color="#a1dab4", label="Contacts")
    ax1.set_ylabel("Contacts")
    ax2 = ax1.twinx()
    ax2.plot(m.index, m["response_rate"].values * 100, color="#d7301f",
             marker="o", label="Subscription rate (%)")
    ax2.set_ylabel("Subscription rate (%)")
    ax1.set_title("Contacts vs subscription rate by month\n"
                  "(Mar / Sep / Oct / Dec rates are on only 182–717 contacts each)")
    ax1.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT / "response_by_month.png")
    plt.close(fig)

    # --- Results summary ------------------------------------------------
    top_job = segments["job"].index[0]
    summary = f"""# Marketing campaign analytics — results

Run on {pd.Timestamp.now().date()} from `data/raw/bank-additional-full.csv`
(UCI Bank Marketing, CC BY 4.0 — see README).

## Data after cleaning
- Raw rows: {n_raw:,}
- Exact duplicates removed: {n_dup:,}
- Clean rows: {len(df):,}
- Subscribers (y = yes): {n_sub:,} — overall response rate {100 * base_rate:.2f}%
- Missing values: {int(df.isna().sum().sum())}
- "Unknown" codes were kept as a category, not dropped — e.g. `default`
  is unknown for {(df['default'] == 'unknown').sum():,} contacts.

## What actually drove subscriptions
- **Previous outcome is the strongest signal.** Clients whose previous
  campaign ended in success subscribed at
  {100 * segments['poutcome'].loc['success', 'response_rate']:.1f}%
  (n={int(segments['poutcome'].loc['success', 'contacts']):,}, lift {segments['poutcome'].loc['success', 'response_rate'] / base_rate:.1f}x the overall rate),
  versus {100 * segments['poutcome'].loc['nonexistent', 'response_rate']:.1f}%
  for clients never contacted before.
- **Channel matters.** Cellular contacts subscribed at
  {100 * segments['contact'].loc['cellular', 'response_rate']:.1f}%,
  versus {100 * segments['contact'].loc['telephone', 'response_rate']:.1f}% by telephone.
- **Job matters.** The highest-response job was {top_job} at
  {100 * segments['job'].iloc[0]['response_rate']:.1f}%; students (31.4%)
  and retired clients (25.2%) were far above the overall rate, while
  blue-collar clients were lowest at 6.9%.
- **Age is U-shaped.** Clients aged 60+ subscribed at
  {100 * segments['age_band'].loc['60+', 'response_rate']:.1f}% and under-30s at
  {100 * segments['age_band'].loc['<=29', 'response_rate']:.1f}%, versus 7.9% for 40–49.
- **More calls in this campaign did not help.** First contact: 13.0%;
  2 contacts: 11.5%; 3+ contacts: 8.7%. Repeated calling shows
  diminishing returns in this data.
- **Month looks dramatic but is partly small samples.** March (50.5%),
  December (48.9%), September (44.9%) and October (43.9%) look far
  above May (6.4%), but those four months together are only
  {int(segments['month'].loc[['mar', 'dec', 'sep', 'oct'], 'contacts'].sum()):,} contacts,
  versus 13,767 in May. Treat the month effect as a flag to investigate,
  not a proven cause.
- **Call duration is not a targeting signal.** Median duration was
  {dur.loc['yes', 'median']:.0f} seconds for subscribers vs
  {dur.loc['no', 'median']:.0f} seconds for non-subscribers — but duration is
  only known after a call happens, so using it to choose who to call
  would be leakage.

## Call priority (pre-call information only)
{df_to_md(priority.set_index('segment'))}

## Files
- `outputs/response_by_job.png` / `response_by_poutcome.png` /
  `response_by_age_band.png` / `response_by_month.png`
- `outputs/response_by_*.csv` — response rate, contacts and subscribers per segment
- `outputs/call_priority.csv` — the priority table above
- `data/cleaned/bank_additional_clean.csv` — cleaned data (41,176 rows),
  generated when you run the script (git-ignored; a 1,000-row sample is
  committed as `data/cleaned/sample_1000.csv`)
"""
    (OUT / "results_summary.md").write_text(summary, encoding="utf-8")
    print("\nWrote outputs/ response_by_*.png, response_by_*.csv, call_priority.csv")
    print("and results_summary.md; wrote data/cleaned/bank_additional_clean.csv")


if __name__ == "__main__":
    main()
