# Event overlay and seasonality check: findings

Data: NYC 311 service requests, NYC Open Data, Jun 1 to Aug 31, 2026.
Source file: weekly_frozen_citywide.csv in the NYC 311 capstone folder.
I used the frozen file only.

## Reconciliation

- 13 full weeks: 995,691 requests.
- Partial day, Aug 31: 11,208 requests.
- Total: 995,691 + 11,208 = 1,006,899. This matches the verified total.
- The partial day was left out of every weekly calculation, same as in v1, v2 and v3.
- All v1, v2 and v3 numbers are unchanged. This check adds an event
  overlay and a seasonality check on the same 13 weeks. It does not
  change any earlier forecast.

## 1. The 13 full weeks

| Week starting | Requests | Change vs prior week | % change | z-score |
| --- | --- | --- | --- | --- |
| Jun 1 | 80,941 | - | - | 1.10 |
| Jun 8 | 78,308 | minus 2,633 | minus 3.25% | 0.44 |
| Jun 15 | 76,342 | minus 1,966 | minus 2.51% | minus 0.06 |
| Jun 22 | 75,982 | minus 360 | minus 0.47% | minus 0.15 |
| Jun 29 | 87,511 | plus 11,529 | plus 15.17% | 2.77 |
| Jul 6 | 75,874 | minus 11,637 | minus 13.30% | minus 0.18 |
| Jul 13 | 74,237 | minus 1,637 | minus 2.16% | minus 0.60 |
| Jul 20 | 76,111 | plus 1,874 | plus 2.52% | minus 0.12 |
| Jul 27 | 72,495 | minus 3,616 | minus 4.75% | minus 1.04 |
| Aug 3 | 74,506 | plus 2,011 | plus 2.77% | minus 0.53 |
| Aug 10 | 73,269 | minus 1,237 | minus 1.66% | minus 0.84 |
| Aug 17 | 75,957 | plus 2,688 | plus 3.67% | minus 0.16 |
| Aug 24 | 74,158 | minus 1,799 | minus 2.37% | minus 0.62 |

Mean: 76,591.6 requests per week. Sample standard deviation: 3,940.4.
Lowest week: Jul 27, 72,495. Highest week: Jun 29, 87,511.
Range: 15,016 requests. Mean absolute week-to-week change: 3,582.2.
Largest week-to-week rise: plus 11,529, Jun 22 to Jun 29.
Largest week-to-week fall: minus 11,637, Jun 29 to Jul 6, the week
after the peak.

## 2. Event weeks, verified dates

I checked the dates instead of guessing them. The script asserts
each weekday, so a wrong date would fail the run.

- Juneteenth National Independence Day, Friday, Jun 19, 2026,
  a US federal holiday. Week starting Jun 15.
- NYC Pride March and PrideFest, Sunday, Jun 28, 2026.
  Week starting Jun 22.
- Independence Day, Saturday, Jul 4, 2026, a US federal holiday,
  observed by federal employees on Friday, Jul 3, 2026. Both
  Jul 3 and Jul 4 fall in the week starting Jun 29.
- Macy's 4th of July Fireworks, Saturday, Jul 4, 2026.
  Same week as Independence Day, week starting Jun 29.
- US Open qualifying, Monday, Aug 24 to Thursday, Aug 27, 2026.
  Week starting Aug 24. The singles main draw began Sunday,
  Aug 30, which is outside the 13 full weeks, except for the
  partial day Aug 31, which is excluded from every weekly forecast.
- Memorial Day, Monday, May 25, 2026, is before Jun 1, so it is
  outside the period. Labor Day, Monday, Sep 7, 2026, is after
  Aug 31, so it is outside the period. No other US federal
  holiday falls in Jun 1 to Aug 31, 2026.

Flagged weeks, 4 of 13: Jun 15, Jun 22, Jun 29 and Aug 24.
The Jun 29 week contains two listed events but counts as one
flagged week.

Scope limit: this list is limited to federal holidays and three
large, verifiable NYC events. It is not an exhaustive list of
everything that happened in New York in summer 2026. Other
events may have occurred and are not in this list.

## 3. Flagged weeks vs unflagged weeks, descriptive only

| Group | Weeks | Mean requests per week | Median |
| --- | --- | --- | --- |
| Flagged event weeks | 4 | 78,498.2 | 76,162 |
| Unflagged weeks | 9 | 75,744.2 | 75,874 |
| Difference, flagged minus unflagged | - | plus 2,754.0 | - |

Federal-holiday weeks only, Jun 15 and Jun 29 (n=2):
mean 81,926.5, vs 75,621.6 for the other 11 weeks, a difference
of plus 6,304.9.

What this shows, and what it does not show: the flagged mean is
higher, but it is pulled up by a single week, Jun 29, at 87,511.
Excluding that one week, the flagged mean is 75,494.0 (n=3),
which is 250.2 BELOW the unflagged mean. Three of the four
flagged weeks were actually below the overall mean of 76,591.6,
and the fourth was the peak. Change vs prior week in the flagged
weeks: Jun 15, minus 1,966 (minus 2.51%); Jun 22, minus 360
(minus 0.47%); Jun 29, plus 11,529 (plus 15.17%); Aug 24, minus
1,799 (minus 2.37%). So flagged weeks fell in three cases out of
four and rose sharply in one. That is not a consistent event
effect. With only 2 federal-holiday weeks and 4 flagged weeks,
these means cannot separate a holiday or event effect from
everything else that happened in those weeks. I do not claim
Juneteenth lowered demand, I do not claim Pride lowered demand,
I do not claim Independence Day or the fireworks caused the
Jun 29 rise, and I do not claim US Open qualifying lowered
demand in the Aug 24 week. The Jun 29 rise was driven by the
Bronx, which rose by 8,121 that week, 70.4% of the citywide rise
of 11,529, as v2 reported, and its cause was not established.

## 4. Seasonality: 13 weeks cannot establish it

This is the plain limit of the whole forecasting project, and
I state it here instead of working around it.

- Linear trend, ordinary least squares on week index 0 to 12:
  slope minus 543.8 requests per week, intercept 79,854.3 at
  week 0 (Jun 1). Correlation with week index: minus 0.537.
  R-squared: 0.289. The downward slope is driven by the early
  weeks being higher and by the single Jun 29 spike sitting in
  the first half. It is not evidence of a seasonal decline.
- Mean, first 6 weeks (Jun 1 to Jul 6): 79,159.7. Mean, last 7
  weeks (Jul 6 to Aug 24): 74,390.4. Difference: minus 4,769.2.
- Mean, first 7 weeks: 78,456.4. Mean, last 6 weeks: 74,416.0.
  Difference: minus 4,040.4.
- Mean by week-start month: June, 5 weeks starting Jun 1 to
  Jun 29: 79,816.8. July, 4 weeks starting Jul 6 to Jul 27:
  74,679.2. August, 4 weeks starting Aug 3 to Aug 24: 74,472.5.
  Month grouping is by week start, not by calendar-month
  totals, because the weeks cross month boundaries. June is
  lifted by the single Jun 29 peak week; without it the
  June-start mean is 77,893.2, still above July and August,
  but that is four weeks, not a season.
- Peak week, Jun 29: 87,511 requests, z = 2.77 sample
  standard deviations above the mean, the only week above
  mean plus 2 SD, as v3 reported. The cause and recurrence
  of the spike were not established.

What the 13 weeks show is one spike, then a return to near
75,000 requests a week. They do not show a seasonal pattern,
because a seasonal pattern needs the same weeks in more than
one year, or at least a full year of data. Thirteen summer
weeks cannot tell whether summer is high or low, whether
demand falls in autumn, or whether Jun 29 repeats yearly.
Any seasonal claim from this sample would be invented.
What would be needed: at least one full year of weekly data,
ideally two or more years, so the same calendar weeks can be
compared across years and a holiday can be seen more than once.

## 5. Backtest: two event-overlay variants, both worse

Same four rolling-origin splits as v2 and v3. Baseline is the
v3 trimmed moving average: mean of the last 4 training weeks
after dropping the highest week in that window. Every forecast
is made only from training weeks before its test weeks.

Variant 1, exclude flagged weeks from training: take the most
recent 4 unflagged training weeks, then drop the highest of
those. In split A only 3 unflagged training weeks exist, so
the rule uses all 3 and drops the highest, leaving the mean
of the lowest 2. Variant 1 is a training-window overlay.

Variant 2, adjust flagged test weeks: for each test week that
contains a listed event, multiply the trimmed forecast by
1 plus the mean percent change vs prior week of the flagged
weeks seen in training only, so there is no leakage from the
test weeks. In every split that mean is plus 4.06%, from the
three training flagged weeks: Jun 15, minus 2.51%; Jun 22,
minus 0.47%; Jun 29, plus 15.17%. The plus 4.06% is dominated
by the Jun 29 peak. Variant 2 is a test-week overlay.

Test MAE, requests per week:

| Split | Trimmed MA | Variant 1, exclude flagged training | Variant 2, adjust flagged test weeks |
| --- | --- | --- | --- |
| A | 1,751.2 | 2,753.8 | 1,751.2 |
| B | 1,642.4 | 2,044.4 | 1,642.4 |
| C | 1,625.4 | 1,625.4 | 1,625.4 |
| D (v1) | 759.0 | 759.0 | 1,512.8 |
| Average | 1,444.5 | 1,795.6 | 1,633.0 |

Test RMSE, requests per week:

| Split | Trimmed MA | Variant 1 | Variant 2 |
| --- | --- | --- | --- |
| A | 2,152.5 | 3,037.7 | 2,152.5 |
| B | 1,865.3 | 2,459.4 | 1,865.3 |
| C | 1,882.1 | 1,882.1 | 1,882.1 |
| D (v1) | 1,005.6 | 1,005.6 | 1,830.5 |
| Average | 1,726.4 | 2,096.2 | 1,932.6 |

Rounding note: split A trimmed MAE is 1,751.25 unrounded.
This run rounds it to 1,751.2; v3 reported 1,751.3. It is
the same value, a 0.1 rounding difference, and the average
MAE of 1,444.5 is unchanged.

Why variant 1 is worse: in split A it drops the Jun 29 peak
and the Jun 15 and Jun 22 weeks from training, leaving only
Jun 1, Jun 8 and Jul 6, and its forecast rises to 77,091.0,
vs the baseline 76,066.0, because the low Jul 6 week is
dropped as the highest of the remaining three is removed in
the wrong place in a short window. In split B its forecast
is 76,139.7 vs the baseline 75,364.3, and its MAE rises from
1,642.4 to 2,044.4. In splits C and D it gives exactly the
same forecast as the baseline, 75,407.3 and 74,202.0: in
split C the trimmed method already drops the Jun 29 peak
as the highest week, so excluding flagged weeks changes
nothing, and in split D the last 4 training weeks contain
no flagged week at all. Average MAE rises from 1,444.5 to
1,795.6, up 351.1, or 24.3% worse.

Why variant 2 barely fires, and then hurts: no test week in
splits A, B or C contains a listed event, so variant 2 is
identical to the baseline in those three splits. It only
changes one test week in the whole backtest, Aug 24 in
split D, where the US Open qualifying week is flagged. Its
adjusted forecast for that week is about 77,218, vs the
baseline 74,202.0, an error of about 3,060 vs the actual
74,158, while the baseline error for that week is only 44.
Split D MAE rises from 759.0 to 1,512.8. Average MAE rises
from 1,444.5 to 1,633.0, up 188.5, or 13.0% worse.

Honest conclusion: neither overlay variant improves on the
trimmed moving average on this sample. I am reporting the
worse numbers, not hiding them. The backtest also shows the
deeper problem: with only 4 flagged weeks in 13, and only
1 flagged week in the 7 distinct test weeks, an event
overlay cannot be properly tested here at all. A method
that cannot be tested on the available data is not a
measured improvement, and I do not present either variant
as one.

## 6. Proposed overlay method, not tested, not claimed

This section is a proposal only. It is not a measured
improvement, and none of its numbers below are results.

How an event overlay should work, if a longer history were
available:

1. Flag holiday and event weeks in advance, from a fixed
   calendar, before looking at demand. Do not pick events
   after seeing which weeks were high or low.
2. Keep the trimmed moving average as the baseline, because
   it already drops a one-week spike from the training window.
3. For a flagged test week, do not apply a single average
   factor from 3 flagged weeks. Estimate the factor from a
   longer history: the same holiday in prior years, or
   adjacent-week comparisons for the same event type, with
   the number of observations and the spread reported next
   to the factor.
4. Separate the direction by event type. A holiday that
   closes offices and a large public event that brings
   crowds into the city should not share one factor, and
   the Jun 29 week shows why: it contains both a holiday
   weekend and a fireworks event, and its rise cannot be
   split between them from one observation.
5. Report the overlay as a separate line, baseline vs
   baseline plus overlay, on the same splits, with MAE and
   RMSE for both, and keep it only if it beats the baseline
   on more than one split and on average.
6. For seasonality, the same rule applies: do not fit a
   seasonal factor to 13 summer weeks. Wait for at least a
   full year, ideally two, and compare the same calendar
   weeks across years.

What a planner can use from this check today: flag the
weeks in advance, expect the trimmed moving average to
already handle a one-week spike by dropping it, and do not
add a holiday uplift based on the Jun 29 week alone. The
only event number in this file that is safe to use in
planning is the descriptive one: flagged weeks averaged
78,498.2 and unflagged weeks 75,744.2, a difference of
plus 2,754.0 that disappears, to minus 250.2, once the
single Jun 29 peak week is excluded.

## 7. What this check changes about v1, v2 and v3

- V2 added a two-holiday check. This check extends it to
  four flagged weeks, adds Pride, the fireworks and US Open
  qualifying, and corrects the framing: the earlier check
  listed Independence Day as Saturday Jul 4 in the week
  starting Jun 29, which is right, and this check adds that
  the federal observance was Friday Jul 3, in the same week.
- V3 found the trimmed moving average beats naive on average
  MAE, 1,444.5 vs 1,725.1. This check does not change that.
  Both overlay variants tested here are worse, at 1,795.6
  and 1,633.0 average MAE.
- No new data was invented. No TD Bank data, no Netflix
  data, no AHT, no headcount, no SARIMA, no event cause,
  no seasonal factor, no weekly complaint split.

## Files

- event_overlay.py: the script. It recomputes every number
  in this file from weekly_frozen_citywide.csv, asserts the
  reconciliation to 1,006,899, asserts the event weekdays,
  and writes the two CSV files and the chart.
- event_overlay.csv: one row per full week, with requests,
  change vs prior week, z-score, flagged status and the
  events in that week.
- event_overlay_backtest.csv: per-split forecasts, MAE and
  RMSE for the trimmed moving average and both overlay
  variants, plus the average row.
- event_overlay.png: weekly requests, with flagged event
  weeks in red and the 13-week mean as a dashed line.
