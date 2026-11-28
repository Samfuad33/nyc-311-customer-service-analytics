"""Event overlay and seasonality check for the NYC 311 forecasting project.

Data: NYC 311 service requests, NYC Open Data, Jun 1 to Aug 31, 2026.
Source file: weekly_frozen_citywide.csv in the NYC 311 capstone folder.
I use the frozen file only, because it reconciles exactly to the
verified total of 1,006,899 requests.

What this file does:
1. Lists each of the 13 full weeks with total requests.
2. Flags weeks that contain a US federal holiday or a major NYC event
   in Jun to Aug 2026, and compares flagged weeks with unflagged weeks
   as a descriptive overlay only. No causal claim is made.
3. Checks seasonality limits: 13 weeks cannot establish seasonality.
   I report only what the 13 weeks show, including the trend slope,
   first half vs second half, and the Jun 29 peak.
4. Backtests two simple event-overlay variants against the v3 trimmed
   moving average on the same four rolling-origin splits as v2 and v3,
   and reports their MAE honestly, even though neither improves it.
   A proposed overlay method is then described as a proposal only,
   not as a measured improvement.

Event dates, verified, not guessed:
- Juneteenth National Independence Day: Friday, Jun 19, 2026.
  Federal holiday. Week starting Jun 15.
- NYC Pride March and PrideFest: Sunday, Jun 28, 2026.
  Week starting Jun 22.
- Independence Day: Saturday, Jul 4, 2026. Federal holiday,
  observed by federal employees on Friday, Jul 3, 2026. Both
  Jul 3 and Jul 4 fall in the week starting Jun 29.
- Macy's 4th of July Fireworks: Saturday, Jul 4, 2026.
  Same week as Independence Day, week starting Jun 29.
- US Open qualifying: Monday, Aug 24 to Thursday, Aug 27, 2026.
  Week starting Aug 24. The singles main draw began Sunday,
  Aug 30, which is outside the 13 full weeks, except for the
  partial day Aug 31, which is excluded from every weekly forecast.
- Memorial Day, Monday, May 25, 2026, is before Jun 1, so it is
  outside the period. Labor Day, Monday, Sep 7, 2026, is after
  Aug 31, so it is outside the period. No other US federal
  holiday falls in Jun 1 to Aug 31, 2026.

Scope limit: the event list above is limited to federal holidays
and three large, verifiable NYC events. It is not an exhaustive
list of everything that happened in New York in summer 2026.
Other events may have occurred and are not in this list, and no
event is claimed to have caused any change in request volume.

Design, stated plainly:
- I use the 13 full 7-day weeks only. Aug 31 is a single partial
  day (11,208 requests) and is left out of every weekly calculation.
- A week is flagged if it contains at least one listed event date.
  The Jun 29 week contains two listed events but counts as one
  flagged week.
- Rolling splits, same as v2 and v3, all 4 test weeks long:
  Split A: train weeks 1 to 6, test weeks 7 to 10.
  Split B: train weeks 1 to 7, test weeks 8 to 11.
  Split C: train weeks 1 to 8, test weeks 9 to 12.
  Split D: train weeks 1 to 9, test weeks 10 to 13 (the v1 split).
  The four test windows overlap, so they cover only 7 distinct
  calendar weeks. I do not describe them as 16 independent test weeks.
- Nothing here is deployed. This is a check on past data, not a live
  forecast for a real contact center. No TD Bank data, no Netflix
  data, no invented numbers.
"""

import datetime
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CAPSTONE = os.path.expanduser(
    "~/workspace/goals/nyc-311-data-analytics-capstone/files"
)


def mae(a, b):
    return float(np.mean(np.abs(np.asarray(a, dtype=float) - np.asarray(b, dtype=float))))


def rmse(a, b):
    return float(math.sqrt(np.mean((np.asarray(a, dtype=float) - np.asarray(b, dtype=float)) ** 2)))


def trimmed_forecast(y_train):
    """Trimmed moving average: mean of the last 4 training weeks,
    dropping the highest week in that window (mean of the lowest 3)."""
    last4 = np.sort(np.asarray(y_train, dtype=float)[-4:])
    return float(last4[:3].mean())


def trimmed_forecast_excluding_flagged(y_train, flagged_train):
    """Overlay variant 1: trimmed moving average using only
    unflagged training weeks. Take the most recent 4 unflagged
    training weeks, then drop the highest of those. If fewer
    than 4 unflagged weeks exist, use all of them and still drop
    the highest one, so the rule stays the same in spirit."""
    vals = [float(v) for v, f in zip(y_train, flagged_train) if not f]
    vals = vals[-4:]
    assert len(vals) >= 2, "need at least 2 unflagged training weeks"
    vals_sorted = sorted(vals)
    return float(np.mean(vals_sorted[:-1]))


# ---------------------------------------------------------------- data
weekly = pd.read_csv(os.path.join(CAPSTONE, "weekly_frozen_citywide.csv"))
full = weekly[weekly["is_partial_week"] == "no"].copy().reset_index(drop=True)
partial = int(weekly[weekly["is_partial_week"] == "yes"]["requests"].sum())
assert len(full) == 13, f"expected 13 full weeks, got {len(full)}"
assert int(full["requests"].sum()) == 995691
assert partial == 11208
assert int(full["requests"].sum() + partial) == 1006899

y = full["requests"].to_numpy(dtype=float)
weeks = full["week_start"].tolist()

# ------------------------------------------------- verified event dates
# Each entry: (event name, date, week_start it falls in).
# Weekday assertions check the calendar, so a wrong date fails loudly.
events = [
    ("Juneteenth National Independence Day (federal holiday)", datetime.date(2026, 6, 19), "2026-06-15"),
    ("NYC Pride March and PrideFest", datetime.date(2026, 6, 28), "2026-06-22"),
    ("Independence Day observed by federal employees", datetime.date(2026, 7, 3), "2026-06-29"),
    ("Independence Day (federal holiday)", datetime.date(2026, 7, 4), "2026-06-29"),
    ("Macy's 4th of July Fireworks", datetime.date(2026, 7, 4), "2026-06-29"),
    ("US Open qualifying begins", datetime.date(2026, 8, 24), "2026-08-24"),
    ("US Open qualifying, Aug 25", datetime.date(2026, 8, 25), "2026-08-24"),
    ("US Open qualifying, Aug 26", datetime.date(2026, 8, 26), "2026-08-24"),
    ("US Open qualifying, Aug 27", datetime.date(2026, 8, 27), "2026-08-24"),
]
expected_weekday = {
    datetime.date(2026, 6, 19): 4,   # Friday
    datetime.date(2026, 6, 28): 6,   # Sunday
    datetime.date(2026, 7, 3): 4,    # Friday
    datetime.date(2026, 7, 4): 5,    # Saturday
    datetime.date(2026, 8, 24): 0,   # Monday
    datetime.date(2026, 8, 25): 1,   # Tuesday
    datetime.date(2026, 8, 26): 2,   # Wednesday
    datetime.date(2026, 8, 27): 3,   # Thursday
}
for name, d, wk in events:
    assert d.weekday() == expected_weekday[d], f"weekday mismatch for {name}"
    assert wk in weeks, f"event week {wk} not in weekly data for {name}"
    assert wk <= d.isoformat() < (datetime.date.fromisoformat(wk) + datetime.timedelta(days=7)).isoformat(), \
        f"event {name} not inside week {wk}"

flagged = {wk: [] for wk in weeks}
for name, d, wk in events:
    flagged[wk].append(f"{name}, {d.isoformat()}")
is_flagged = [len(flagged[wk]) > 0 for wk in weeks]

# ------------------------------------------------------- weekly table
mean13 = float(y.mean())
sd_sample = float(y.std(ddof=1))
rows = []
for i, (wk, v) in enumerate(zip(weeks, y)):
    prev = y[i - 1] if i > 0 else float("nan")
    rows.append({
        "week_start": wk,
        "requests": int(v),
        "change_vs_prior_week": int(v - prev) if i > 0 else None,
        "pct_change_vs_prior_week": round(100 * (v - prev) / prev, 2) if i > 0 else None,
        "z_score_sample_sd": round((v - mean13) / sd_sample, 2),
        "flagged_event_week": bool(is_flagged[i]),
        "events_in_week": "; ".join(flagged[wk]) if flagged[wk] else "",
    })
table = pd.DataFrame(rows)
table.to_csv(os.path.join(HERE, "event_overlay.csv"), index=False)

print("WEEKLY TABLE, 13 FULL WEEKS:")
print(table[["week_start", "requests", "pct_change_vs_prior_week",
             "z_score_sample_sd", "flagged_event_week"]].to_string(index=False))
print()
print(f"Total, 13 full weeks: {int(y.sum()):,}. Partial Aug 31: {partial:,}. "
      f"Total with partial day: {int(y.sum()) + partial:,}.")

# --------------------------------------- flagged vs unflagged comparison
flag_vals = y[is_flagged]
unflag_vals = y[[not f for f in is_flagged]]
print()
print("FLAGGED VS UNFLAGGED WEEKS (DESCRIPTIVE ONLY, NO CAUSAL CLAIM):")
print(f"Flagged weeks: {len(flag_vals)} ({', '.join(w for w, f in zip(weeks, is_flagged) if f)}).")
print(f"Unflagged weeks: {len(unflag_vals)}.")
print(f"Mean, flagged weeks: {flag_vals.mean():,.1f} requests per week.")
print(f"Mean, unflagged weeks: {unflag_vals.mean():,.1f} requests per week.")
print(f"Difference, flagged minus unflagged: {flag_vals.mean() - unflag_vals.mean():+,.1f}.")
print(f"Median, flagged weeks: {np.median(flag_vals):,.0f}. Median, unflagged: {np.median(unflag_vals):,.0f}.")
flag_no_peak = flag_vals[flag_vals != y.max()]
print(f"Flagged mean excluding the Jun 29 peak week: {flag_no_peak.mean():,.1f} "
      f"(n={len(flag_no_peak)}).")
print(f"That is {flag_no_peak.mean() - unflag_vals.mean():+,.1f} vs the unflagged mean.")
holiday_only = y[[wk in ("2026-06-15", "2026-06-29") for wk in weeks]]
rest = y[[wk not in ("2026-06-15", "2026-06-29") for wk in weeks]]
print(f"Federal-holiday weeks only (Jun 15 and Jun 29, n=2): mean {holiday_only.mean():,.1f}.")
print(f"All other weeks (n=11): mean {rest.mean():,.1f}. Difference: {holiday_only.mean() - rest.mean():+,.1f}.")
print("With only 2 federal-holiday weeks and 4 flagged weeks, these means")
print("cannot separate a holiday or event effect from everything else")
print("that happened in those weeks. The flagged mean is pulled up by")
print("the single Jun 29 peak week, and falls below the unflagged mean")
print("once that week is excluded.")

# Per-event-week change vs prior week
print()
print("CHANGE VS PRIOR WEEK, FLAGGED WEEKS:")
for i, wk in enumerate(weeks):
    if is_flagged[i] and i > 0:
        print(f"{wk}: {int(y[i]):,} vs prior {int(y[i-1]):,}, "
              f"change {int(y[i]-y[i-1]):+,} ({100*(y[i]-y[i-1])/y[i-1]:+.2f}%). "
              f"Events: {flagged[wk][0].split(',')[0]}")

# ---------------------------------------------------------- seasonality
x = np.arange(13, dtype=float)
slope, intercept = np.polyfit(x, y, 1)
corr = float(np.corrcoef(x, y)[0, 1])
r2 = corr ** 2
first6 = y[:6].mean()
last7 = y[6:].mean()
first7 = y[:7].mean()
last6 = y[7:].mean()
june_start = y[[wk.startswith("2026-06") for wk in weeks]].mean()
july_start = y[[wk.startswith("2026-07") for wk in weeks]].mean()
aug_start = y[[wk.startswith("2026-08") for wk in weeks]].mean()
week_to_week = np.abs(np.diff(y))
print()
print("SEASONALITY CHECK: 13 WEEKS CANNOT ESTABLISH SEASONALITY.")
print(f"Linear trend slope: {slope:+,.1f} requests per week (OLS, week index 0 to 12).")
print(f"Intercept (week 0, Jun 1): {intercept:,.1f}. Correlation with week index: {corr:+.3f}. R-squared: {r2:.3f}.")
print(f"Mean, first 6 weeks (Jun 1 to Jul 6): {first6:,.1f}. Mean, last 7 weeks (Jul 6 to Aug 24): {last7:,.1f}.")
print(f"Difference, last 7 minus first 6: {last7 - first6:+,.1f}.")
print(f"Mean, first 7 weeks: {first7:,.1f}. Mean, last 6 weeks: {last6:,.1f}. Difference: {last6 - first7:+,.1f}.")
print(f"Mean by week-start month: June (5 weeks starting Jun 1 to Jun 29): {june_start:,.1f}; "
      f"July (4 weeks starting Jul 6 to Jul 27): {july_start:,.1f}; "
      f"August (4 weeks starting Aug 3 to Aug 24): {aug_start:,.1f}.")
print("Month grouping is by week start, not by calendar-month totals,")
print("because the weeks cross month boundaries. June is lifted by the")
print("single Jun 29 peak week; without it the June-start mean is "
      f"{(y[[wk.startswith('2026-06') for wk in weeks]].sum() - y.max()) / 4:,.1f}.")
print(f"Mean absolute week-to-week change: {week_to_week.mean():,.1f} requests.")
print(f"Largest week-to-week rise: +{int(np.diff(y).max()):,} (Jun 22 to Jun 29). "
      f"Largest week-to-week fall: {int(np.diff(y).min()):,} (Jun 29 to Jul 6, the week after the peak).")
print(f"Peak week Jun 29: {int(y.max()):,} requests, z = {(y.max() - mean13) / sd_sample:.2f} sample SDs above the mean.")
print("What the 13 weeks show is one spike, then a return to near 75,000")
print("requests a week. They do not show a seasonal pattern, because a")
print("seasonal pattern needs the same weeks in more than one year, or")
print("at least a full year of data. Thirteen summer weeks cannot tell")
print("whether summer is high or low, or whether Jun 29 repeats yearly.")

# ------------------------------------------------------------- backtest
splits = [
    ("A", 6, list(range(6, 10))),
    ("B", 7, list(range(7, 11))),
    ("C", 8, list(range(8, 12))),
    ("D (v1)", 9, list(range(9, 13))),
]
backtest_rows = []
for name, n_train, test_idx in splits:
    y_train = y[:n_train]
    flagged_train = is_flagged[:n_train]
    y_test = y[test_idx]
    base_fc = trimmed_forecast(y_train)
    # Variant 1: exclude flagged weeks from the training window.
    var1_fc = trimmed_forecast_excluding_flagged(y_train, flagged_train)
    # Variant 2: adjust a flagged test week by the mean percent change
    # vs prior week of flagged weeks seen in training only (no leakage).
    train_flag_changes = []
    for i in range(1, n_train):
        if flagged_train[i]:
            train_flag_changes.append(100 * (y_train[i] - y_train[i - 1]) / y_train[i - 1])
    var2_factor = float(np.mean(train_flag_changes)) if train_flag_changes else 0.0
    var2_fc = []
    for j in test_idx:
        if is_flagged[j]:
            var2_fc.append(base_fc * (1 + var2_factor / 100.0))
        else:
            var2_fc.append(base_fc)
    var2_fc = np.array(var2_fc, dtype=float)
    backtest_rows.append({
        "split": name,
        "train_weeks": f"1-{n_train}",
        "test_weeks": f"{weeks[test_idx[0]]} to {weeks[test_idx[-1]]}",
        "trimmed_ma_forecast": round(base_fc, 1),
        "trimmed_ma_MAE": round(mae(y_test, np.full(4, base_fc)), 1),
        "trimmed_ma_RMSE": round(rmse(y_test, np.full(4, base_fc)), 1),
        "variant1_exclude_flagged_train_forecast": round(var1_fc, 1),
        "variant1_MAE": round(mae(y_test, np.full(4, var1_fc)), 1),
        "variant1_RMSE": round(rmse(y_test, np.full(4, var1_fc)), 1),
        "variant2_test_week_adjustment_mean_pct_from_training_flagged_weeks": round(var2_factor, 2),
        "variant2_flagged_test_weeks": int(sum(is_flagged[j] for j in test_idx)),
        "variant2_MAE": round(mae(y_test, var2_fc), 1),
        "variant2_RMSE": round(rmse(y_test, var2_fc), 1),
    })
bt = pd.DataFrame(backtest_rows)
avg = {
    "split": "Average across 4 splits",
    "train_weeks": "",
    "test_weeks": "",
    "trimmed_ma_forecast": float("nan"),
    "trimmed_ma_MAE": round(bt["trimmed_ma_MAE"].mean(), 1),
    "trimmed_ma_RMSE": round(bt["trimmed_ma_RMSE"].mean(), 1),
    "variant1_exclude_flagged_train_forecast": float("nan"),
    "variant1_MAE": round(bt["variant1_MAE"].mean(), 1),
    "variant1_RMSE": round(bt["variant1_RMSE"].mean(), 1),
    "variant2_test_week_adjustment_mean_pct_from_training_flagged_weeks": float("nan"),
    "variant2_flagged_test_weeks": int(bt["variant2_flagged_test_weeks"].sum()),
    "variant2_MAE": round(bt["variant2_MAE"].mean(), 1),
    "variant2_RMSE": round(bt["variant2_RMSE"].mean(), 1),
}
bt_out = pd.concat([bt, pd.DataFrame([avg])], ignore_index=True)
bt_out.to_csv(os.path.join(HERE, "event_overlay_backtest.csv"), index=False)

print()
print("BACKTEST, SAME 4 ROLLING SPLITS AS V2 AND V3:")
print(bt[["split", "trimmed_ma_forecast", "trimmed_ma_MAE",
          "variant1_exclude_flagged_train_forecast", "variant1_MAE",
          "variant2_flagged_test_weeks", "variant2_MAE"]].to_string(index=False))
print()
print(f"Average MAE: trimmed MA {avg['trimmed_ma_MAE']:.1f}; "
      f"variant 1 (exclude flagged training weeks) {avg['variant1_MAE']:.1f}; "
      f"variant 2 (adjust flagged test weeks) {avg['variant2_MAE']:.1f}.")
print(f"Average RMSE: trimmed MA {avg['trimmed_ma_RMSE']:.1f}; "
      f"variant 1 {avg['variant1_RMSE']:.1f}; variant 2 {avg['variant2_RMSE']:.1f}.")
print("Neither overlay variant improves on the trimmed moving average.")
print("Variant 2 only changes one test week in the whole backtest,")
print("Aug 24 in split D, where it makes the forecast worse, because")
print(f"its adjustment factor (+{bt['variant2_test_week_adjustment_mean_pct_from_training_flagged_weeks'].iloc[0]:.2f}%) comes from training flagged")
print("weeks dominated by the Jun 29 peak.")

# ---------------------------------------------------------------- chart
fig, ax = plt.subplots(figsize=(10, 5.5))
colors = ["tab:red" if f else "tab:blue" for f in is_flagged]
ax.bar(weeks, y, color=colors)
ax.axhline(mean13, color="black", linestyle="--", label=f"Mean ({mean13:,.0f})")
ax.set_ylabel("Requests per week")
ax.set_title("Weekly NYC 311 requests, Jun 1 to Aug 24, 2026: flagged event weeks in red")
ax.tick_params(axis="x", labelrotation=30)
for i, (wk, v) in enumerate(zip(weeks, y)):
    if is_flagged[i]:
        ax.text(i, v + 1200, f"{int(v):,}", ha="center", fontsize=8)
ax.legend(fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(HERE, "event_overlay.png"))
plt.close()

print()
print("Files written: event_overlay.csv, event_overlay_backtest.csv, event_overlay.png")
