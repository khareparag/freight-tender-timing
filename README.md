# EU Freight Rate Risk Monitor - Category Manager Edition

This is the category-manager audience edition of my EU Freight Rate Risk Monitor: the same
analysis, presented for tender-timing and budget decisions. Canonical study repo:
[freight-rate-risk-monitor](https://github.com/khareparag/freight-rate-risk-monitor)
(analysis synced 28 December 2026, issues and contributions go there). Pricing edition:
[freight-pricing-volatility](https://github.com/khareparag/freight-pricing-volatility).
Streaming extension: [freight-rate-stream](https://github.com/khareparag/freight-rate-stream).

Every freight category plan answers two questions, usually by habit: when do we go to
market, and how much room does the budget leave? This study answers both with twenty
years of official EU rate data: air versus road across six EU markets (Germany, Italy,
Spain, Netherlands, Poland, France), built on open Eurostat and INSEE series covering
2005 to 2024. Every claim below is backed by a statistical test in the repo.

## Budget air as a band, not a point
In a typical year air rates move inside a 7.0% band; road moves 2.6%. On 10 million euro
of air spend that band is roughly 703,000 euro of rate movement a budget owner either
plans for or explains later. Road's narrow band is why it holds longer fixed terms
comfortably; air wants shorter agreements, indexation, or both.

## Tender into the trough
Air peaks in Q2, climbing about 3.2% into the spring quarter. Across 85 backtested
market-years, locking air at trough-season levels (Q4 to Q1) beat peak-season locks in
75% of years, average edge 1.8% - in Germany, 8 years of 9. On the same 10 million euro,
timing alone is worth roughly 180,000 euro. Out of sample, the Q2 climb repeated in
10 of 12 market-years across 2024 and 2025, and in 5 of 6 markets in 2026.

## Respect the exceptions
The rule is not uniform, and this is the point. In Poland road is the volatile mode, not
air. In France the timing rule fails (44% hit rate on the freight-only series). The study
therefore ships with per-lane validation: segment by market, validate the lane, then
contract.

## The working tool
A ten-sheet Power BI monitor, verdict to actions.

Open it live, no sign-in needed: https://app.powerbi.com/view?r=eyJrIjoiMjMxOTdkMjEtOTRiYi00MjJlLTgzNWQtNDQxNGQ4NDlmZDU5IiwidCI6IjYzNWM3N2Y5LTkxM2ItNDU5YS1hMmU5LWEzYTY3ZDFkNTIxMiJ9&pageName=ReportSectiond6382b440339abaec5beae51

Power BI Desktop file: [dashboard/Rate_Risk_Monitor.pbix](dashboard/Rate_Risk_Monitor.pbix).
Full write-up: [dashboard/Freight_Rate_Risk_Monitor_Report.pdf](dashboard/Freight_Rate_Risk_Monitor_Report.pdf).
Presentation: [dashboard/Freight_Rate_Risk_Monitor_Presentation.pdf](dashboard/Freight_Rate_Risk_Monitor_Presentation.pdf).
A self-built live monitor carries the same tests.
Live monitor: https://khareparag.github.io/freight-rate-risk-monitor/
Full write-up for category managers: https://rfq.ch/projects/tender-timing/

## Now live as well
Since July 2026 the study also runs in motion: a streaming extension watches the same
bands live and fires a rate-shock alert the moment a market breaks its pattern. Replayed
over 2019-2022, the 2020 air spike fires alerts exactly where the study's charts show it.
The story: https://rfq.ch/projects/freight-rate-stream/

## Reproduce it
```
pip install -r requirements.txt
python code/analysis_fr.py        # six-state pipeline, writes results_6.json
python code/analysis_upgrades.py  # backtest, robustness, out-of-sample
python code/check_results.py      # headline figures and committed results still hold
```
The inputs are stored in data/. The notebook in code/ is the original executed version, kept as
a record. The Power BI file, report and presentation were not rebuilt in the December 2026 sync.
results/ holds the machine-readable outputs. Code and documentation are MIT, the data keeps the
Eurostat and INSEE terms: [data/DATA_SOURCES.md](data/DATA_SOURCES.md).

## Author
Parag Khare. Twelve-plus years in freight pricing, tendering and procurement, seller and
buyer side, including tender platform work for 68+ enterprise shippers. Built to be
reused by freight category managers.

- Site: https://rfq.ch/
- LinkedIn: https://www.linkedin.com/in/khareparag/
- Email: pk@rfq.ch
