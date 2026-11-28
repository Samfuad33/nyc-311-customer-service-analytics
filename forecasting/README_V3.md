# Customer Service Demand Forecasting, version 3

This is version 3 of my demand forecasting project. Version 1 is in
README.md and forecast.py. Version 2 is in README_V2.md and
forecast_v2.py. I did not change those files. This version adds three
things: spike-robust forecasts, staffing scenarios, and an anomaly
check. I ran all of it on the same public NYC 311 data. Nothing here
is deployed. This is a test on past data.

## My data

I used public NYC 311 service requests, NYC Open Data, Jun 1 to
Aug 31, 2026. The total is 1,006,899 requests. The forecast uses the
13 full weeks only, 995,691 requests. Aug 31 is one partial day,
11,208 requests, and I left it out of every forecast, same as in
versions 1 and 2.

My TD Bank teller-line experience is the reason I built this project.
At the teller line I saw why customers contact a service desk, and I
saw demand rise and fall across the day and the week. I used public
311 data only. No TD Bank customer data was used.

## What I did in version 3

First, I fixed the problem version 2 found. Version 2 showed the
plain 4-week moving average is fragile after a one-week spike. It
averaged MAE 3,530 across four rolling splits, worst of the three
methods, because the peak week Jun 29, with 87,511 requests, stayed
in its training window and pulled the forecast up for 4 weeks. So I
tested two methods that should handle a spike better: the median of
the last 4 weeks, and a trimmed moving average, which is the mean of
the last 4 weeks after dropping the highest week. I ran both on the
same four rolling splits as version 2, with naive, plain moving
average and linear trend kept for comparison.

Second, I turned the staffing buffer into staff-hours, but only as
scenarios. I used three stated AHT assumptions, 5, 8 and 10 minutes
per request, and showed the staff-hours for the baseline week and
the peak week under each one. The AHT values are assumptions for
illustration only. They are not measured, and I do not claim a
headcount, because headcount also needs shrinkage and service-level
targets, which are not in the data.

Third, I checked whether the Jun 29 peak is a real anomaly or a
normal fluctuation. I calculated the mean and standard deviation of
the 13 weekly values, and the z-score of the peak week. I do not
claim a cause for the peak.

## What I found

Spike-robust forecasts, average test MAE across the four rolling
splits:

- Trimmed moving average (drop highest): 1,444.5. Best overall.
- Median of last 4 weeks: 1,679.6.
- Naive: 1,725.1.
- Linear trend: 2,587.2.
- Plain 4-week moving average: 3,529.5. Worst overall.

Yes, both new methods beat naive on average. The trimmed method
beats naive by 280.5, or 16.3% lower, and beats the plain moving
average by 2,085.0, or 59.1% lower. The median beats naive by only
45.4, or 2.6% lower. On the final split, the trimmed method had
MAE 759.0, better than the plain moving average at 845.6 and naive
at 1,977.5.

Test RMSE, requests per week. Each average is the simple arithmetic
mean of the four per-split RMSE values, not a pooled RMSE across
all test weeks together.

| Split | Naive | Plain 4-week MA | Trimmed MA (drop highest) |
| --- | --- | --- | --- |
| A | 2,001.6 | 4,765.8 | 2,152.5 |
| B | 1,374.4 | 4,517.6 | 1,865.3 |
| C | 2,436.8 | 4,568.6 | 1,882.1 |
| D (v1) | 2,201.9 | 990.3 | 1,005.6 |
| Average | 2,003.7 | 3,710.6 | 1,726.4 |

For the trimmed moving average, the trace is (2,152.5 + 1,865.3 +
1,882.1 + 1,005.6) / 4 = 1,726.4, which rounds to 1,726. That is
the resume claim of trimmed average RMSE 1,726, from average MAE
1,444.5. The trimmed method is also the best method by average
RMSE, not only by average MAE.

Why it works: in the first three splits the peak week sits inside
the last 4 training weeks, and dropping the highest week removes
it from the average. The trimmed method is also the most stable
after naive: its MAE range across splits is 759.0 to 1,751.3.

What I would recommend to a workforce planner, from this test
alone: use the trimmed moving average, not the plain moving
average, for the weekly baseline, and keep naive as the benchmark
any new method must beat. I would not claim this settles the
question. It is 13 weeks and 4 overlapping test windows.

Staffing scenarios, staff-hours per week. Formula: staff-hours
equals requests times AHT minutes divided by 60.

- At 5 minutes per request: baseline 6,223.3 hours, peak 7,292.6
  hours, extra 1,069.3 hours.
- At 8 minutes per request: baseline 9,957.2 hours, peak 11,668.1
  hours, extra 1,710.9 hours.
- At 10 minutes per request: baseline 12,446.5 hours, peak
  14,585.2 hours, extra 2,138.6 hours.

The increase from baseline to peak is 17.2% under every AHT
assumption, because AHT cancels out. The baseline is 74,679
requests per week and the peak is 87,511.

Anomaly check: the mean of the 13 weeks is 76,591.6 requests per
week, and the sample standard deviation is 3,940.4. The peak week,
Jun 29, is 87,511 requests, which is 2.77 standard deviations above
the mean. It is the only week above mean plus 2 SD, which is
84,472.3. Every other week sits between -1.04 and 1.10 standard
deviations from the mean. The June 29 week was a statistical outlier relative to the 13-week sample, exceeding the sample mean by 2.77 standard deviations. The cause and recurrence of the spike were not established. Demand
returned to near 75,000 the next week and stayed there, so a planner
should treat it as a spike to plan around, not as a new normal level.

## What I would do next

I would test the trimmed moving average on a longer history, so I
can see if it still beats naive when there are more spikes and more
normal weeks. Thirteen weeks is too short to settle that. I would
also test it by borough, because version 2 showed the Bronx is the
hardest borough to forecast. And I would forecast by complaint type,
but only if I can get a real weekly split by complaint type first.
I will not invent one.

## Files

- forecast_v3.py: the full analysis. Run it with python3
  forecast_v3.py. It re-runs to the same numbers.
- FINDINGS_V3.md: every number, with its exact calculation.
- rolling_origin_scores_v3.csv and rolling_origin_average_v3.csv:
  the backtest scores for all five methods.
- staffing_scenarios_v3.csv: the staffing scenario numbers.
- anomaly_check_v3.csv: weekly requests and z-scores.
- v3_average_mae.png: average test MAE by method.
- v3_rolling_mae.png: test MAE by split, naive vs the two new
  methods.
- staffing_scenarios_v3.png: staff-hours, baseline vs peak, under
  the three AHT assumptions.
- anomaly_v3.png: weekly demand vs the mean and standard deviation
  bands, with the peak week marked.

Version 1 and version 2 files were not changed: README.md,
FINDINGS.md, forecast.py, forecast_vs_actual.csv,
forecast_scores.csv, forecast_vs_actual.png, weekly_by_borough.png,
README_V2.md, FINDINGS_V2.md, forecast_v2.py,
rolling_origin_scores_v2.csv, rolling_origin_average_v2.csv,
borough_forecast_v2.csv, staffing_index_v2.csv,
holiday_weeks_v2.csv, rolling_origin_mae_v2.png,
borough_mae_v2.png, staffing_index_v2.png.
