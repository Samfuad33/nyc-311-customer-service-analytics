# Customer Contact Driver Analytics and Forecasting Simulation: findings

I wrote this in my own words. Every number below was computed by
running simulation.py on the frozen files. No number here was
hand-typed from memory. The script checks its own totals and stops
if a check fails. All checks passed.

## Data and reconciliation

- Source: public NYC 311 service requests, NYC Open Data,
  Jun 1 to Aug 31, 2026.
- Total: 1,006,899 requests.
- 13 complete weeks: 995,691 requests.
- Partial day, Aug 31: 11,208 requests.
- Check: 995,691 + 11,208 = 1,006,899. Pass.
- Weekly volumes by borough sum to the same total. Pass.
- Borough totals for the full period: Brooklyn 313,340, Queens
  261,161, Bronx 202,455, Manhattan 188,263, Staten Island
  40,454, Unspecified 1,226. Sum: 1,006,899. Pass.
- Shares: Brooklyn 31.12%, Queens 25.94%, Bronx 20.11%,
  Manhattan 18.70%, Staten Island 4.02%, Unspecified 0.12%.

What these requests are: I use them as a stand-in for contact
drivers. They are public service requests, not real Netflix
contacts and not real TD Bank customer contacts. I do not have
either of those, and I do not invent them.

One note on weekly averages by driver: driver totals cover the
full period, including the Aug 31 partial day. The weekly average
in contact_drivers.csv is the driver total divided by 13, so it
is approximate. The driver totals and shares are exact.

## 1. Contact-driver analysis

Top drivers, full period Jun 1 to Aug 31, 2026:

| Rank | Driver | Requests | Share | Weekly average, approx |
| --- | --- | --- | --- | --- |
| 1 | Illegal Parking | 156,987 | 15.59% | 12,075.9 |
| 2 | Noise - Residential | 94,632 | 9.40% | 7,279.4 |
| 3 | Noise - Street/Sidewalk | 72,839 | 7.23% | 5,603.0 |
| 4 | Blocked Driveway | 46,010 | 4.57% | 3,539.2 |
| 5 | UNSANITARY CONDITION | 39,442 | 3.92% | 3,034.0 |
| 6 | Street Condition | 30,549 | 3.03% | 2,349.9 |
| 7 | Water System | 24,723 | 2.46% | 1,901.8 |
| 8 | PLUMBING | 20,860 | 2.07% | 1,604.6 |
| 9 | Abandoned Vehicle | 20,611 | 2.05% | 1,585.5 |
| 10 | Dirty Condition | 20,584 | 2.04% | 1,583.4 |

- Top 3 drivers: 324,458 requests, 32.22% of the total.
- Top 5 drivers: 409,910 requests, 40.71%.
- Top 10 drivers: 527,237 requests, 52.36%.
- Top 15 drivers: 611,105 requests, 60.70%.

Top driver by borough, full period:

| Borough | Top driver | Requests |
| --- | --- | --- |
| Bronx | Noise - Street/Sidewalk | 27,543 |
| Brooklyn | Illegal Parking | 59,796 |
| Manhattan | Illegal Parking | 18,806 |
| Queens | Illegal Parking | 50,485 |
| Staten Island | Illegal Parking | 4,352 |

Illegal Parking is the top driver in 4 of the 5 boroughs. The
Bronx is the exception, where Noise - Street/Sidewalk leads.
Manhattan also has Encampment at rank 4 with 10,438 requests.

Weekly volume, citywide, 13 full weeks:

| Week starting | Requests |
| --- | --- |
| 2026-06-01 | 80,941 |
| 2026-06-08 | 78,308 |
| 2026-06-15 | 76,342 |
| 2026-06-22 | 75,982 |
| 2026-06-29 | 87,511 |
| 2026-07-06 | 75,874 |
| 2026-07-13 | 74,237 |
| 2026-07-20 | 76,111 |
| 2026-07-27 | 72,495 |
| 2026-08-03 | 74,506 |
| 2026-08-10 | 73,269 |
| 2026-08-17 | 75,957 |
| 2026-08-24 | 74,158 |

- Weekly mean: 76,591.6 requests.
- Sample standard deviation: 3,940.4.
- Peak week: Jun 29, 87,511 requests.
- Lowest week: Jul 27, 72,495 requests.
- Full-week range: 15,016 requests.

Weekly volume by borough, 13 full weeks, weekly mean:

| Borough | Total, 13 weeks | Weekly mean | Min | Max | Peak week |
| --- | --- | --- | --- | --- | --- |
| Brooklyn | 309,511 | 23,808.5 | 22,492 | 25,605 | Jun 1 |
| Queens | 258,411 | 19,877.8 | 18,868 | 22,082 | Jun 1 |
| Bronx | 200,381 | 15,413.9 | 14,060 | 22,935 | Jun 29 |
| Manhattan | 186,146 | 14,318.9 | 13,597 | 15,633 | Jun 1 |
| Staten Island | 40,034 | 3,079.5 | 2,863 | 3,669 | Jun 29 |
| Unspecified | 1,208 | 92.9 | 78 | 113 | Jul 6 |

The Bronx drove the peak week. Bronx rose from 14,814 in the
week starting Jun 22 to 22,935 in the week starting Jun 29, a
jump of 8,121. The citywide jump that week was 11,529, so the
Bronx was 70.4% of it. The cause is not in the data. I do not
claim one.

What I could not do: the frozen files have no weekly split by
complaint type, so I cannot show weekly volume for each driver.
I do not estimate it. Driver shares in this project are for the
full period only.

## 2. Forecast variance analysis

Method, reused from my forecasting project, version 3: the
trimmed moving average. I take the last 4 training weeks, drop
the highest week, and average the lowest 3. Train weeks are the
first 9 full weeks, Jun 1 to Jul 27. Test weeks are the last 4
full weeks, Aug 3 to Aug 24. The forecast is one constant value
for all 4 test weeks: 74,202 requests per week.

Across 4 rolling splits, the trimmed moving average averaged
MAE 1,445 and RMSE 1,726. Naive averaged MAE 1,725 and RMSE
2,004. The trimmed method beats naive by 280.5 on average MAE,
or 16.3% lower. Those averages are simple means of the 4
per-split values, read from rolling_origin_scores_v3.csv and
checked by the script.

Variance against actuals, test weeks Aug 3 to Aug 24:

| Week starting | Actual | Forecast | Variance, requests | Variance, percent | Absolute error |
| --- | --- | --- | --- | --- | --- |
| 2026-08-03 | 74,506 | 74,202 | +304 | +0.41% | 304 |
| 2026-08-10 | 73,269 | 74,202 | -933 | -1.26% | 933 |
| 2026-08-17 | 75,957 | 74,202 | +1,755 | +2.37% | 1,755 |
| 2026-08-24 | 74,158 | 74,202 | -44 | -0.06% | 44 |

- MAE for these 4 weeks: 759.0.
- RMSE for these 4 weeks: 1,005.6.
- Bias, mean signed error: +270.5. The forecast ran a little
  low on average over these 4 weeks, but the largest single miss
  was an over-forecast in the week starting Aug 10.
- Largest miss: Aug 17, actual 1,755 above forecast, +2.37%.
  Smallest miss: Aug 24, actual 44 below forecast, -0.06%.
- All 4 variances are within 2.4% of the forecast. That is a
  tight test window, and it is also a calm one: none of the 4
  test weeks is a spike week.

Root-cause style note, what the data can and cannot explain:

- What the data can explain: the forecast missed most in the
  week starting Aug 17, and the miss was an under-forecast.
  Actuals in the test window ranged from 73,269 to 75,957, a
  spread of 2,688, so week to week movement of this size is
  normal for this series. The trimmed method is a flat baseline,
  so it cannot catch a single-week rise like Aug 17.
- What the data cannot explain: why Aug 17 rose, and why the
  Jun 29 peak happened. The Jun 29 week was 87,511 requests,
  2.77 standard deviations above the weekly mean of 76,591.6,
  and the only week above the mean plus 2 standard deviations
  (84,472.3). Every other week had a z-score between -1.04 and
  1.10. The cause and recurrence of the spike were not
  established. I do not claim a holiday, an event, a launch, or
  a policy change caused it, because none of those are in the
  data. A planner should treat the peak as a spike to plan
  around, not as a new normal level, because demand returned
  to near 75,000 the next week and stayed there.
- What I would tell a workforce planner: use the trimmed
  moving average for the weekly baseline, keep naive as the
  benchmark a new method must beat, and hold a buffer for a
  spike week, because a flat forecast cannot predict one.

## 3. Workload scenarios, assumptions only

Formula: staff hours = requests x AHT minutes / 60.
Baseline week: 74,679 requests, the mean of the last 4 training
weeks (unrounded 74,679.25). Peak week: Jun 29, 87,511 requests.
Peak is 17.2% above baseline.

| AHT assumption | Baseline staff hours | Peak staff hours | Extra hours, peak vs baseline | Increase |
| --- | --- | --- | --- | --- |
| 5 minutes | 6,223.3 | 7,292.6 | 1,069.3 | 17.2% |
| 8 minutes | 9,957.2 | 11,668.1 | 1,710.9 | 17.2% |
| 10 minutes | 12,446.5 | 14,585.2 | 2,138.6 | 17.2% |

The 17.2% increase is the same under every AHT assumption,
because AHT cancels out. The script checks these figures
against staffing_scenarios_v3.csv. They match.

These AHT values are assumptions for illustration only. They
are not measured. No Netflix or TD Bank AHT was used, because
I do not have one. No headcount is claimed. Headcount also
needs shrinkage and service-level targets, which are not in
the data. What the scenarios show is the size of the workload
swing in staff hours: at 8 minutes per request, the peak week
needs about 1,711 more staff hours than the baseline week.

## 4. GenAI deflection scenarios, clearly labeled as scenarios

These are not measured results. Nothing was deflected. I assume
a percent of contacts in a driver group is deflected by
self-service or GenAI, and I show how many contacts and workload
hours that would remove. Formula: contacts removed = driver
requests x deflection percent. Hours removed = contacts removed
x AHT minutes / 60. Driver requests are for the full period,
Jun 1 to Aug 31, 2026.

Illegal Parking, 156,987 requests in the full period:

| Deflection assumed | Contacts removed | Hours removed, 5 min AHT | Hours removed, 8 min AHT | Hours removed, 10 min AHT |
| --- | --- | --- | --- | --- |
| 10% | 15,698.7 | 1,308.2 | 2,093.2 | 2,616.4 |
| 25% | 39,246.8 | 3,270.6 | 5,232.9 | 6,541.1 |
| 50% | 78,493.5 | 6,541.1 | 10,465.8 | 13,082.2 |

Top 3 drivers combined, 324,458 requests:

| Deflection assumed | Contacts removed | Hours removed, 5 min AHT | Hours removed, 8 min AHT | Hours removed, 10 min AHT |
| --- | --- | --- | --- | --- |
| 10% | 32,445.8 | 2,703.8 | 4,326.1 | 5,407.6 |
| 25% | 81,114.5 | 6,759.5 | 10,815.3 | 13,519.1 |
| 50% | 162,229.0 | 13,519.1 | 21,630.5 | 27,038.2 |

Top 5 drivers combined, 409,910 requests:

| Deflection assumed | Contacts removed | Hours removed, 5 min AHT | Hours removed, 8 min AHT | Hours removed, 10 min AHT |
| --- | --- | --- | --- | --- |
| 10% | 40,991.0 | 3,415.9 | 5,465.5 | 6,831.8 |
| 25% | 102,477.5 | 8,539.8 | 13,663.7 | 17,079.6 |
| 50% | 204,955.0 | 17,079.6 | 27,327.3 | 34,159.2 |

The same idea for one baseline week of 74,679 requests, if the
driver share held in that week. This is a scenario assumption,
stated as one. Illegal Parking is 15.59% of all requests, so
11,643.3 contacts in a baseline week if the share held. Top 3
drivers are 32.22%, so 24,064.2 contacts. Top 5 drivers are
40.71%, so 30,401.9 contacts. At 8 minutes AHT, deflecting 25%
of Illegal Parking in that week would remove 2,910.8 contacts
and 388.1 hours. Deflecting 25% of the top 3 drivers would
remove 6,016.0 contacts and 802.1 hours. Deflecting 25% of the
top 5 drivers would remove 7,600.5 contacts and 1,013.4 hours.

Why I show this: a contact-center planner needs to see the size
of the prize before investing in deflection, and the prize is
biggest where volume concentrates. Illegal Parking alone is
15.59% of all requests, so even a 10% deflection there removes
15,698.7 contacts over the period. The 50% rows are there to
show the upper bound of the arithmetic, not as a target I think
is realistic. A real deflection rate would need a pilot, a
human-labeled sample, and measured results. I do not have those.

How the earlier LLM work fits: in my GenAI complaint project,
ChatGPT GPT-6.2 classified 62 hand-labeled NYC 311 descriptors
using descriptor text only, without the human labels. It got 55
of 62 correct, accuracy 0.887, macro F1 0.883. The TF-IDF and
logistic regression baseline got accuracy 0.626 and macro F1
0.491 on unseen wording in grouped cross-validation. The script
recomputed the LLM accuracy and macro F1 from llm_results.csv
and checked them. They match. That result shows an LLM can
triage short public labels, which is the kind of first step a
deflection flow would need. It does not show an LLM can deflect
real customer contacts, because short public labels are not
customer conversations, and nothing was deployed.

## 5. Tableau-ready files

Each CSV is one tidy table, ready to load into Tableau:

- contact_drivers.csv: rank, driver, requests, share, weekly
  average. Use it for a driver bar chart.
- weekly_volume_by_borough.csv: week_start, borough, requests.
  Use it for a weekly trend by borough. It includes the Aug 31
  partial day row, so filter that row out for full-week views.
- weekly_citywide.csv: week_start, requests, 13 full weeks.
- borough_weekly_stats.csv and borough_peak_week.csv: borough
  weekly mean, min, max, and peak week.
- top_driver_by_borough.csv: top driver per borough.
- forecast_variance.csv: week, actual, trimmed forecast,
  variance in requests and percent. Use it for a forecast
  against actual chart.
- workload_scenarios.csv: AHT, baseline and peak staff hours.
- deflection_scenarios.csv: driver group, assumed deflection
  percent, contacts removed, hours removed at 5, 8, and 10
  minute AHT.
- deflection_baseline_week.csv: the baseline-week version of
  the deflection scenario, at 8 minute AHT.

## Privacy

Only public NYC 311 data was used. No names, no accounts, no
personal data, no TD Bank customer data, no Netflix data. The
deflection scenarios are arithmetic on public totals, not on
any person. The LLM figures reused here came from public 311
descriptor text only.

## Limitations

- 13 weeks only. No annual or multi-season history, so I cannot
  test seasonality.
- Weekly splits by driver do not exist in the data. I do not
  estimate them.
- The 4 rolling test windows overlap, so they cover only 7
  distinct calendar weeks. I do not describe them as 16
  independent test weeks.
- Short public labels are not free-text customer conversations.
  The LLM result does not prove skill at classifying real
  customer conversations.
- AHT values are assumptions, not measurements. No headcount,
  no shrinkage, no occupancy, no service-level targets.
- Deflection percents are assumptions, not measured results.
  No pilot was run.
- Nothing here was deployed. No LLM agent or RAG system was
  built. No production monitoring exists.
- The Jun 29 peak has no established cause. I do not claim one.
