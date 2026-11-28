# Customer Contact Driver Analytics and Forecasting Simulation

I built this as a simulation, not as a report on a real contact center.

## What this project is

I use public NYC 311 service requests as a stand-in for contact
drivers. I study which request types drive volume, how a weekly
forecast performed against actuals, how workload changes between a
baseline week and a peak week, and how much work a GenAI deflection
scenario would remove if it happened. Nothing in the deflection
section happened in real life. It is a scenario, and I label it as
one everywhere it appears.

## Data

Public NYC 311 service requests, NYC Open Data, Jun 1 to Aug 31,
2026. Total 1,006,899 requests. That is 13 complete weeks with
995,691 requests, plus one partial day, Aug 31, with 11,208
requests. I used the frozen capstone files only.

No TD Bank customer data. No Netflix data. No real customer
conversations. No real AHT measurement. No headcount.

## Headline results, all computed by simulation.py

- Top contact driver: Illegal Parking, 156,987 requests, 15.59%.
- Top 3 drivers: 324,458 requests, 32.22%.
- Top 5 drivers: 409,910 requests, 40.71%.
- Peak week: Jun 29, 87,511 requests, 2.77 standard deviations
  above the weekly mean of 76,591.6. No cause is claimed.
- Trimmed moving average forecast, 4 rolling splits: average MAE
  1,445, against naive 1,725, a 16.3% improvement.
- Final test, Aug 3 to Aug 24: trimmed forecast 74,202 each week.
  Actuals were 74,506, 73,269, 75,957, and 74,158. MAE 759.
- Workload, assumptions only: baseline week 74,679 requests,
  peak week 87,511 requests, 17.2% higher. At an assumed 8 minute
  AHT, that is 9,957.2 staff hours against 11,668.1 staff hours.
  No headcount is claimed.
- Deflection scenario, assumed only: if 25% of Illegal Parking
  contacts were deflected, that would remove 39,246.8 contacts
  over the full period, or 5,232.9 hours at an assumed 8 minute
  AHT. If 25% of the top 3 drivers were deflected, that would
  remove 81,114.5 contacts, or 10,815.3 hours at 8 minutes.
- LLM classification, reused from my earlier project: ChatGPT
  GPT-6.2 got 55 of 62 descriptors correct, accuracy 0.887,
  macro F1 0.883. The TF-IDF baseline got accuracy 0.626 and
  macro F1 0.491 on unseen wording.

## Files

- simulation.py: every number in this project. Run it with
  python3 simulation.py. It checks its own totals and stops if
  a check fails.
- contact_drivers.csv: top 15 drivers, requests, share, weekly
  average. Tableau ready.
- weekly_volume_by_borough.csv: weekly requests by borough,
  13 full weeks plus the Aug 31 partial day. Tableau ready.
- weekly_citywide.csv: citywide weekly requests, 13 full weeks.
- borough_weekly_stats.csv and borough_peak_week.csv: weekly
  mean, min, max, and peak week by borough, 13 full weeks.
- top_driver_by_borough.csv: top driver in each borough.
- forecast_variance.csv: trimmed forecast against actuals,
  Aug 3 to Aug 24, with variance in requests and percent.
- workload_scenarios.csv: staff hours at 5, 8, and 10 minute
  AHT, baseline against peak.
- deflection_scenarios.csv: GenAI deflection scenarios for
  the full period, at 10%, 25%, and 50%, for the top driver,
  top 3, and top 5 drivers.
- deflection_baseline_week.csv: the same deflection idea
  applied to one baseline week, if the driver share held.
- summary.json: the headline numbers, as computed.
- FINDINGS.md: the full method, results, and limitations.

## Limitations, in short

13 weeks is short. There is no annual or multi-season history.
Weekly splits by driver do not exist in the data, so I do not
estimate them. Short public labels are not customer
conversations. Nothing here was deployed. No LLM agent or RAG
system was built. AHT values are assumptions, not measurements.
