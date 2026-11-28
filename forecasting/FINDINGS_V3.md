# Customer Service Demand Forecasting, version 3: findings

Data: NYC 311 service requests, NYC Open Data, Jun 1 to Aug 31, 2026.
Source file: weekly_frozen_citywide.csv in the NYC 311 capstone folder.
I used the frozen file only.

## Reconciliation

- 13 full weeks: 995,691 requests.
- Partial day, Aug 31: 11,208 requests.
- Total: 995,691 + 11,208 = 1,006,899. This matches the verified total.
- All v1 and v2 numbers are unchanged. V3 adds new methods, staffing
  scenarios and an anomaly check on the same 13 weeks.
- The four rolling test windows overlap, so they cover only 7 distinct
  calendar weeks. I do not describe them as 16 independent test weeks.

## 1. Spike-robust forecasts

V2 found the plain 4-week moving average is fragile after a one-week
spike. It averaged MAE 3,530 across four rolling splits, worst of the
three methods, because the peak week Jun 29 (87,511 requests) stayed
in its training window and pulled the forecast up for 4 weeks. V3
tests two methods that should handle a spike better, on the same four
rolling-origin splits as v2:

- Median of the last 4 training weeks.
- Trimmed moving average: mean of the last 4 training weeks after
  dropping the highest week in that window (mean of the lowest 3).

Naive, plain 4-week moving average and linear trend are kept for
comparison. Every forecast is a constant value for its 4 test weeks,
made only from the training weeks before them.

Splits, same as v2:
- Split A: train weeks 1 to 6, test Jul 13 to Aug 3.
- Split B: train weeks 1 to 7, test Jul 20 to Aug 10.
- Split C: train weeks 1 to 8, test Jul 27 to Aug 17.
- Split D: train weeks 1 to 9, test Aug 3 to Aug 24 (the v1 split).

Test MAE, requests per week:

| Split | Naive | 4-week MA | Median of last 4 | Trimmed MA | Linear trend |
| --- | --- | --- | --- | --- | --- |
| A | 1,655.3 | 4,590.0 | 1,824.8 | 1,751.3 | 5,095.8 |
| B | 1,213.3 | 4,305.8 | 1,924.3 | 1,642.4 | 1,648.3 |
| C | 2,054.3 | 4,376.5 | 1,935.8 | 1,625.4 | 1,823.7 |
| D (v1) | 1,977.5 | 845.6 | 1,033.8 | 759.0 | 1,780.8 |
| Average | 1,725.1 | 3,529.5 | 1,679.6 | 1,444.5 | 2,587.2 |

Test RMSE, requests per week:

| Split | Naive | 4-week MA | Median of last 4 | Trimmed MA | Linear trend |
| --- | --- | --- | --- | --- | --- |
| A | 2,001.6 | 4,765.8 | 2,230.3 | 2,152.5 | 5,258.7 |
| B | 1,374.4 | 4,517.6 | 2,286.4 | 1,865.3 | 2,021.5 |
| C | 2,436.8 | 4,568.6 | 2,337.8 | 1,882.1 | 2,045.5 |
| D (v1) | 2,201.9 | 990.3 | 1,130.5 | 1,005.6 | 2,260.3 |
| Average | 2,003.7 | 3,710.6 | 1,996.3 | 1,726.4 | 2,896.5 |

Exact averages: naive MAE 1,725.1, RMSE 2,003.7. Plain 4-week moving
average MAE 3,529.5, RMSE 3,710.6. Median of last 4 MAE 1,679.6,
RMSE 1,996.3. Trimmed moving average MAE 1,444.5, RMSE 1,726.4.
Linear trend MAE 2,587.2, RMSE 2,896.5.

How the averages are calculated: each "Average" RMSE and MAE is the
simple arithmetic mean of the four per-split values, not a pooled
RMSE or MAE calculated across all test weeks together. For the
trimmed moving average, the trace is (2,152.5 + 1,865.3 + 1,882.1 +
1,005.6) / 4 = 1,726.4, which rounds to 1,726. That matches the
resume claim of trimmed average RMSE 1,726, from average MAE
1,444.5. The same check for the comparison methods: naive
(2,001.6 + 1,374.4 + 2,436.8 + 2,201.9) / 4 = 2,003.7, and plain
4-week moving average (4,765.8 + 4,517.6 + 4,568.6 + 990.3) / 4 =
3,710.6.

Answer to the v3 question: yes, both new methods beat naive on
average MAE.
- Trimmed moving average, 1,444.5, beats naive, 1,725.1, by 280.5,
  or 16.3% lower. It is the best method by average MAE and by
  average RMSE (1,726.4, also the lowest).
- Median of last 4, 1,679.6, beats naive by 45.4, or 2.6% lower.
  That is a small win, not a big one.
- Trimmed moving average beats the plain 4-week moving average by
  2,085.0 on average MAE, or 59.1% lower.
- On the final split D, trimmed, 759.0, also beats the plain moving
  average, 845.6, by 86.6, and beats naive, 1,977.5, by 1,218.5.

Trimmed forecasts by split: A 76,066.0, B 75,364.3, C 75,407.3,
D 74,202.0. Median forecasts by split: A 76,162.0, B 75,928.0,
C 75,992.5, D 75,055.5.

Why the trimmed method works here: in splits A, B and C the peak
week sits inside the last 4 training weeks, and dropping the
highest week removes it from the average. The median does the same
job less cleanly, because with 4 values the median is the average
of the middle two, and the peak still lifts the upper middle value.
The trimmed method is also the most stable: its MAE range across
splits is 759.0 to 1,751.3, a range of 992.3, while naive ranges
1,213.3 to 2,054.3 (range 841.0) and the plain moving average
ranges 845.6 to 4,590.0 (range 3,744.4).

What I would recommend to a workforce planner, from this test
alone: use the trimmed moving average, not the plain moving
average, for the weekly baseline, and keep naive as the benchmark
any new method must beat. I would not claim this settles the
question. It is 13 weeks and 4 overlapping test windows, and a
method that wins here could lose on a longer history.

## 2. Staffing scenarios, assumptions only

Formula: staff-hours = requests x AHT minutes / 60.
Baseline week: 74,679 requests (unrounded baseline 74,679.25, the
mean of the last 4 training weeks, Jul 6 to Jul 27). Peak week,
Jun 29: 87,511 requests. Peak is 17.2% above baseline:
(87,511 minus 74,679) divided by 74,679, times 100, equals 17.2%.

| AHT assumption | Baseline staff-hours | Peak staff-hours | Extra hours, peak vs baseline | Increase |
| --- | --- | --- | --- | --- |
| 5 minutes | 6,223.3 | 7,292.6 | 1,069.3 | 17.2% |
| 8 minutes | 9,957.2 | 11,668.1 | 1,710.9 | 17.2% |
| 10 minutes | 12,446.5 | 14,585.2 | 2,138.6 | 17.2% |

The percentage increase is the same 17.2% under every AHT
assumption, because AHT cancels out: peak staff-hours divided by
baseline staff-hours equals peak requests divided by baseline
requests, whatever AHT is used.

Rounding note: the extra-hours figures use the unrounded baseline
74,679.25. Recomputing from the rounded baseline 74,679 gives
2,138.7 instead of 2,138.6 at 10 minutes, a 0.1 hour rounding
difference. The other two rows are the same either way.

These AHT values are assumptions for illustration only. They are
not measured. No Netflix or TD Bank AHT was used, because I do not
have one. No headcount is claimed. Headcount also needs shrinkage
and service-level targets, which are not in the data. What the
scenarios do show is the size of the workload swing in staff-hours:
at 8 minutes per request, the peak week needs about 1,711 more
staff-hours than the baseline week.

## 3. Anomaly vs fluctuation check

Weekly values, 13 full weeks: 80,941; 78,308; 76,342; 75,982;
87,511; 75,874; 74,237; 76,111; 72,495; 74,506; 73,269; 75,957;
74,158.

- Mean: 76,591.6 requests per week (995,691 divided by 13).
- Sample standard deviation (ddof=1): 3,940.4.
- Population standard deviation (ddof=0): 3,785.8.
- Mean + 1 SD: 80,532.0. Mean + 2 SD: 84,472.3.
  Mean - 1 SD: 72,651.2.
- Peak week, Jun 29: 87,511 requests. That is 10,919.4 above the
  mean. Z-score: 2.77 sample SDs above the mean, 2.88 population
  SDs above the mean.
- Weeks above mean + 2 SD: 1, the peak week only.
- Weeks above mean + 1 SD: 2, Jun 1 (z = 1.10) and Jun 29
  (z = 2.77).
- Weeks below mean - 1 SD: 1, Jul 27 (z = -1.04).
- Lowest week, Jul 27: 72,495 requests, z = -1.04.
- Range: 87,511 minus 72,495 equals 15,016 requests.
- Every week except the peak has a z-score between -1.04 and 1.10.
  The peak is the only week outside that range, and it is the only
  week above mean + 2 SD.

What this shows: The June 29 week was a statistical outlier relative to the 13-week sample, exceeding the sample mean by 2.77 standard deviations. The cause and recurrence of the spike were not established. What it does not show: a cause. I do not claim one. It also does not prove a separate regime: with only 13 weeks the standard deviation itself is estimated from a short run, and one spike in 13 weeks is not enough to test that properly. A planner should treat it as a spike to plan around, not as a new normal level, because demand returned to near 75,000 the next week and stayed there.

Z-scores by week: Jun 1, 1.10; Jun 8, 0.44; Jun 15, -0.06;
Jun 22, -0.15; Jun 29, 2.77; Jul 6, -0.18; Jul 13, -0.60;
Jul 20, -0.12; Jul 27, -1.04; Aug 3, -0.53; Aug 10, -0.84;
Aug 17, -0.16; Aug 24, -0.62.

## 4. What v3 changes about v1 and v2

- V1 said the 4-week moving average was best on one split, MAE 846.
  V2 showed it was worst on average, MAE 3,530, and naive was best
  on average, MAE 1,725. V3 adds a method that beats naive on
  average: the trimmed moving average, MAE 1,444.5. The median of
  the last 4 weeks also beats naive on average, MAE 1,679.6, but
  only just.
- V2 gave a staffing buffer in percentage terms only, at least
  17.2% above baseline. V3 turns that into staff-hours under three
  stated AHT assumptions, and shows the 17.2% increase is the same
  under all three. The AHT values are assumptions, not measurements,
  and no headcount is claimed.
- V2 showed the peak week and the Bronx driving it, with no cause
  claimed. V3 adds the numbers behind that judgment: the peak is
  2.77 standard deviations above the mean, and it is the only week
  above mean + 2 SD.
- No new data was invented. No TD Bank data, no Netflix data, no
  AHT measurement, no headcount, no SARIMA, no event cause, no
  weekly complaint split.
