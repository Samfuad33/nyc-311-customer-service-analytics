"""Customer Service Demand Forecasting, version 3.

Data: NYC 311 service requests, NYC Open Data, Jun 1 to Aug 31, 2026.
Source file: weekly_frozen_citywide.csv in the NYC 311 capstone folder.
I use the frozen file only, because it reconciles exactly to the
verified total of 1,006,899 requests.

What v3 adds to v1 and v2:
1. Spike-robust forecasts. V2 showed the plain 4-week moving average
   is fragile after a one-week spike: it averaged MAE 3,530 across
   four rolling splits, worst of the three methods, because the peak
   week Jun 29 (87,511 requests) stayed in its training window and
   pulled the forecast up for 4 weeks. V3 tests two methods that
   should handle a spike better:
   - Median of the last 4 training weeks.
   - Trimmed moving average: mean of the last 4 training weeks after
     dropping the highest week in that window (mean of the lowest 3).
   Both are run on the same four rolling-origin splits as v2, with
   naive, plain 4-week moving average and linear trend kept for
   comparison. The question is whether either new method beats the
   naive average MAE of 1,725.
2. Staffing scenario model, clearly labeled as scenarios, not real
   Netflix AHT. I show staff-hours needed under three stated AHT
   assumptions, 5, 8 and 10 minutes per request, for the baseline
   week (74,679 requests) and the peak week (87,511 requests).
   Formula: staff-hours = requests x AHT minutes / 60. The
   percentage increase from baseline to peak is 17.2% under every
   AHT assumption, because AHT cancels out. These AHT values are
   assumptions for illustration only. They are not measured. No
   headcount is claimed, because headcount also needs shrinkage and
   service-level targets, which are not in the data.
3. Anomaly vs fluctuation check. Using the 13 full weekly values, I
   calculate the mean and standard deviation, and show how many
   standard deviations the Jun 29 peak (87,511) is above the mean,
   and whether the other 12 weeks are within normal range. I do not
   claim a cause for the peak.

Design, stated plainly:
- I use the 13 full 7-day weeks only. Aug 31 is a single partial day
  (11,208 requests) and is left out of every weekly forecast.
- Rolling splits, all 4 test weeks long, same as v2:
  Split A: train weeks 1 to 6, test weeks 7 to 10.
  Split B: train weeks 1 to 7, test weeks 8 to 11.
  Split C: train weeks 1 to 8, test weeks 9 to 12.
  Split D: train weeks 1 to 9, test weeks 10 to 13 (this is v1).
  The four test windows overlap, so they cover only 7 distinct
  calendar weeks. I do not describe them as 16 independent test weeks.
- Every forecast is a constant value for its 4 test weeks, made only
  from the training weeks before them, so no test week is ever used
  to make its own forecast.
- Nothing here is deployed. This is a test on past data, not a live
  forecast for a real contact center.
"""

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


def all_forecasts(y_train):
    """Return constant 4-week forecasts for 5 methods, from training weeks only."""
    y_train = np.asarray(y_train, dtype=float)
    last4 = y_train[-4:]
    naive = np.full(4, y_train[-1])
    ma4 = np.full(4, last4.mean())
    median4 = np.full(4, np.median(last4))
    trimmed = np.full(4, np.sort(last4)[:3].mean())
    x_train = np.arange(len(y_train), dtype=float)
    slope, intercept = np.polyfit(x_train, y_train, 1)
    trend = intercept + slope * np.arange(len(y_train), len(y_train) + 4, dtype=float)
    return {
        "naive": naive,
        "ma4": ma4,
        "median4": median4,
        "trimmed_ma": trimmed,
        "trend": trend,
    }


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

# ------------------------------------------- 1. spike-robust backtest
splits = [
    ("A", 6, list(range(6, 10))),
    ("B", 7, list(range(7, 11))),
    ("C", 8, list(range(8, 12))),
    ("D (v1)", 9, list(range(9, 13))),
]
methods = ["naive", "ma4", "median4", "trimmed_ma", "trend"]
labels = {
    "naive": "Naive",
    "ma4": "4-week moving average",
    "median4": "Median of last 4 weeks",
    "trimmed_ma": "Trimmed MA (drop highest)",
    "trend": "Linear trend",
}
rows = []
for name, n_train, test_idx in splits:
    y_train = y[:n_train]
    y_test = y[test_idx]
    fc = all_forecasts(y_train)
    row = {
        "split": name,
        "train_weeks": f"1-{n_train}",
        "test_weeks": f"{weeks[test_idx[0]]} to {weeks[test_idx[-1]]}",
        "test_mean": float(y_test.mean()),
    }
    for m in methods:
        row[f"{m}_MAE"] = mae(y_test, fc[m])
        row[f"{m}_RMSE"] = rmse(y_test, fc[m])
        row[f"{m}_forecast"] = float(fc[m][0])
    rows.append(row)
rolling = pd.DataFrame(rows)

avg_row = {"split": "Average across 4 splits", "train_weeks": "", "test_weeks": "",
           "test_mean": float(rolling["test_mean"].mean())}
for m in methods:
    avg_row[f"{m}_MAE"] = float(rolling[f"{m}_MAE"].mean())
    avg_row[f"{m}_RMSE"] = float(rolling[f"{m}_RMSE"].mean())
    avg_row[f"{m}_forecast"] = float("nan")
avg = pd.DataFrame([avg_row])

print("ROLLING-ORIGIN BACKTEST V3, CITYWIDE, 4-WEEK TEST WINDOWS:")
print(rolling[["split", "test_weeks"] + [f"{m}_MAE" for m in methods]].to_string(index=False))
print()
print("AVERAGES ACROSS THE 4 SPLITS:")
print(avg[[f"{m}_MAE" for m in methods] + [f"{m}_RMSE" for m in methods]].to_string(index=False))
print()
for m in methods:
    print(f"{labels[m]}: average MAE {avg[f'{m}_MAE'].iloc[0]:.1f}, "
          f"average RMSE {avg[f'{m}_RMSE'].iloc[0]:.1f}, "
          f"MAE by split {', '.join(f'{v:.1f}' for v in rolling[f'{m}_MAE'])}")
best_avg = min(methods, key=lambda m: avg[f"{m}_MAE"].iloc[0])
print(f"Best method by average test MAE: {labels[best_avg]} at {avg[f'{best_avg}_MAE'].iloc[0]:.1f}")
print(f"Median of last 4 beats naive average MAE 1,725.1? "
      f"{avg['median4_MAE'].iloc[0] < 1725.1} "
      f"({avg['median4_MAE'].iloc[0]:.1f} vs 1,725.1)")
print(f"Trimmed MA beats naive average MAE 1,725.1? "
      f"{avg['trimmed_ma_MAE'].iloc[0] < 1725.1} "
      f"({avg['trimmed_ma_MAE'].iloc[0]:.1f} vs 1,725.1)")
print(f"V1 final split (D): median4 MAE {rolling.loc[3, 'median4_MAE']:.1f}, "
      f"trimmed MAE {rolling.loc[3, 'trimmed_ma_MAE']:.1f}, "
      f"plain MA4 MAE {rolling.loc[3, 'ma4_MAE']:.1f}")

rolling.to_csv(os.path.join(HERE, "rolling_origin_scores_v3.csv"), index=False)
avg.to_csv(os.path.join(HERE, "rolling_origin_average_v3.csv"), index=False)

# ------------------------------------------- 2. staffing scenarios
baseline = float(np.mean(y[:9][-4:]))  # 74,679, same as v1/v2
peak = float(y.max())
peak_week = weeks[int(np.argmax(y))]
pct_increase = 100 * (peak - baseline) / baseline
print()
print("STAFFING SCENARIOS (ASSUMPTIONS ONLY, NOT MEASURED AHT):")
print(f"Baseline week: {baseline:.0f} requests. Peak week {peak_week}: {peak:.0f} requests.")
print(f"Peak is {pct_increase:.1f}% above baseline.")
staff_rows = []
for aht in (5, 8, 10):
    base_hours = baseline * aht / 60.0
    peak_hours = peak * aht / 60.0
    staff_rows.append({
        "aht_minutes": aht,
        "baseline_requests": int(round(baseline)),
        "peak_requests": int(peak),
        "baseline_staff_hours": round(base_hours, 1),
        "peak_staff_hours": round(peak_hours, 1),
        "extra_staff_hours_peak_vs_baseline": round(peak_hours - base_hours, 1),
        "pct_increase_peak_vs_baseline": round(pct_increase, 1),
    })
    print(f"AHT {aht} min: baseline {base_hours:.1f} staff-hours, "
          f"peak {peak_hours:.1f} staff-hours, extra {peak_hours - base_hours:.1f}, "
          f"increase {pct_increase:.1f}%")
staff_df = pd.DataFrame(staff_rows)
staff_df.to_csv(os.path.join(HERE, "staffing_scenarios_v3.csv"), index=False)

# ------------------------------------------- 3. anomaly vs fluctuation
mean13 = float(y.mean())
sd_sample = float(y.std(ddof=1))
sd_pop = float(y.std(ddof=0))
z_sample = (peak - mean13) / sd_sample
z_pop = (peak - mean13) / sd_pop
print()
print("ANOMALY CHECK, 13 FULL WEEKS:")
print(f"Mean: {mean13:.1f} requests per week.")
print(f"Sample standard deviation (ddof=1): {sd_sample:.1f}.")
print(f"Population standard deviation (ddof=0): {sd_pop:.1f}.")
print(f"Peak week {peak_week}: {peak:.0f} requests, "
      f"z = {z_sample:.2f} sample SDs above the mean, {z_pop:.2f} population SDs.")
print(f"Mean + 1 SD: {mean13 + sd_sample:.1f}. Mean + 2 SD: {mean13 + 2 * sd_sample:.1f}.")
print(f"Weeks above mean + 2 SD: {int((y > mean13 + 2 * sd_sample).sum())} "
      f"(peak week only).")
print(f"Weeks above mean + 1 SD: {int((y > mean13 + sd_sample).sum())}.")
print(f"Weeks below mean - 1 SD: {int((y < mean13 - sd_sample).sum())}.")
print(f"Lowest week Jul 27: {float(y.min()):.0f}, z = {(float(y.min()) - mean13) / sd_sample:.2f}.")
print(f"Range: {float(y.max() - y.min()):.0f} requests.")
anomaly_rows = []
for w, v in zip(weeks, y):
    anomaly_rows.append({
        "week_start": w,
        "requests": int(v),
        "z_score_sample_sd": round((v - mean13) / sd_sample, 2),
        "above_mean_plus_2sd": bool(v > mean13 + 2 * sd_sample),
    })
anomaly_df = pd.DataFrame(anomaly_rows)
anomaly_df.to_csv(os.path.join(HERE, "anomaly_check_v3.csv"), index=False)

# ---------------------------------------------------------------- charts
plt.rcParams["figure.figsize"] = (10, 5.5)

# Chart 1: average MAE by method
fig, ax = plt.subplots()
avg_mae = [avg[f"{m}_MAE"].iloc[0] for m in methods]
bars = ax.bar([labels[m] for m in methods], avg_mae)
ax.set_ylabel("Average test MAE (requests per week)")
ax.set_title("V3: Average test MAE across 4 rolling splits (lower is better)")
for b, v in zip(bars, avg_mae):
    ax.text(b.get_x() + b.get_width() / 2, v + 80, f"{v:,.0f}", ha="center", fontsize=9)
ax.tick_params(axis="x", labelrotation=18)
plt.tight_layout()
plt.savefig(os.path.join(HERE, "v3_average_mae.png"))
plt.close()

# Chart 2: MAE by split for the two new methods and naive
fig, ax = plt.subplots()
x = np.arange(len(rolling))
w = 0.25
for i, m in enumerate(["naive", "median4", "trimmed_ma"]):
    ax.bar(x + (i - 1) * w, rolling[f"{m}_MAE"], width=w, label=labels[m])
ax.set_xticks(x)
ax.set_xticklabels(rolling["split"])
ax.set_ylabel("Test MAE (requests per week)")
ax.set_title("V3: Test MAE by split, naive vs spike-robust methods")
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(HERE, "v3_rolling_mae.png"))
plt.close()

# Chart 3: staffing scenarios, baseline vs peak
fig, ax = plt.subplots()
x = np.arange(len(staff_df))
w = 0.38
ax.bar(x - w / 2, staff_df["baseline_staff_hours"], width=w, label="Baseline week (74,679 requests)")
ax.bar(x + w / 2, staff_df["peak_staff_hours"], width=w, label="Peak week (87,511 requests)")
ax.set_xticks(x)
ax.set_xticklabels([f"AHT {a} min" for a in staff_df["aht_minutes"]])
ax.set_ylabel("Staff-hours per week")
ax.set_title("V3: Staffing scenarios, staff-hours under stated AHT assumptions only")
ax.legend(fontsize=9)
for i, r in staff_df.iterrows():
    ax.text(i - w / 2, r["baseline_staff_hours"] + 150, f"{r['baseline_staff_hours']:,.0f}", ha="center", fontsize=9)
    ax.text(i + w / 2, r["peak_staff_hours"] + 150, f"{r['peak_staff_hours']:,.0f}", ha="center", fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(HERE, "staffing_scenarios_v3.png"))
plt.close()

# Chart 4: weekly demand with mean and SD bands
fig, ax = plt.subplots()
ax.plot(weeks, y, marker="o", label="Weekly requests")
ax.axhline(mean13, color="black", linestyle="--", label=f"Mean ({mean13:,.0f})")
ax.axhline(mean13 + sd_sample, color="grey", linestyle=":", label="Mean + 1 SD")
ax.axhline(mean13 + 2 * sd_sample, color="grey", linestyle="-.", label="Mean + 2 SD")
ax.axhline(mean13 - sd_sample, color="grey", linestyle=":", label="Mean - 1 SD")
peak_i = int(np.argmax(y))
ax.scatter([weeks[peak_i]], [y[peak_i]], s=90, zorder=5)
ax.annotate(f"Peak {weeks[peak_i]}: {int(y[peak_i]):,} (z = {z_sample:.2f})",
            xy=(peak_i, y[peak_i]), xytext=(peak_i + 1.5, y[peak_i] - 4500),
            fontsize=9, arrowprops=dict(arrowstyle="->"))
ax.set_ylabel("Requests per week")
ax.set_title("V3: Weekly demand vs mean and standard deviation bands")
ax.tick_params(axis="x", labelrotation=30)
ax.legend(fontsize=8, loc="upper left")
plt.tight_layout()
plt.savefig(os.path.join(HERE, "anomaly_v3.png"))
plt.close()

print()
print("Files written: rolling_origin_scores_v3.csv, rolling_origin_average_v3.csv,")
print("staffing_scenarios_v3.csv, anomaly_check_v3.csv, v3_average_mae.png,")
print("v3_rolling_mae.png, staffing_scenarios_v3.png, anomaly_v3.png")
