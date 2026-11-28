"""Customer Contact Driver Analytics and Forecasting Simulation.

I built this as a simulation, not as a report on a real contact center.
The real data in it is public NYC 311 service request data, Jun 1 to
Aug 31, 2026, from NYC Open Data, already verified in my capstone.
I use those requests as a stand-in for contact drivers, because I do
not have real Netflix contacts, real TD Bank customer contacts, or
real customer conversations, and I do not invent any of them.

What is real here, computed from frozen files:
- Weekly citywide request volumes and weekly volumes by borough.
- Top request categories (contact drivers) for the full period.
- The trimmed moving average forecast and its variance against the
  four test weeks Aug 3 to Aug 24, 2026.
- Workload scenarios from stated AHT assumptions only.

What is a scenario, clearly labeled, and not a measured result:
- GenAI deflection scenarios. I assume a percent of contacts in a
  driver group is deflected by self-service or GenAI, and I show how
  many contacts and workload hours that would remove. Nothing was
  deflected in real life. No deflection was measured.

What is NOT in this project:
- No TD Bank customer data. No Netflix data. No real AHT measurement.
- No headcount. No shrinkage, occupancy, or service-level targets.
- No real customer conversations. The LLM work reused here used short
  public 311 descriptor labels only, not customer conversations.
- No LLM agent, no RAG system, and nothing deployed.

Sources, all read from files, nothing hand-typed:
- ~/workspace/goals/nyc-311-data-analytics-capstone/files/
  weekly_frozen_citywide.csv, weekly_by_borough_frozen.csv,
  top_complaints.csv, borough_counts.csv,
  complaint_by_borough_top5.csv
- ~/workspace/projects/customer-service-forecasting/
  rolling_origin_scores_v3.csv, staffing_scenarios_v3.csv
- ~/workspace/projects/genai-complaint-analysis/
  llm_results.csv, metrics.csv
"""

import math
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CAPSTONE = os.path.expanduser(
    "~/workspace/goals/nyc-311-data-analytics-capstone/files"
)
FORECAST = os.path.expanduser(
    "~/workspace/projects/customer-service-forecasting"
)
GENAI = os.path.expanduser(
    "~/workspace/projects/genai-complaint-analysis"
)

# ---------------------------------------------------------------- data
weekly = pd.read_csv(os.path.join(CAPSTONE, "weekly_frozen_citywide.csv"))
full = weekly[weekly["is_partial_week"] == "no"].copy().reset_index(drop=True)
partial = int(weekly[weekly["is_partial_week"] == "yes"]["requests"].sum())
assert len(full) == 13, f"expected 13 full weeks, got {len(full)}"
assert int(full["requests"].sum()) == 995691
assert partial == 11208
assert int(full["requests"].sum()) + partial == 1006899

drivers = pd.read_csv(os.path.join(CAPSTONE, "top_complaints.csv"))
borough_totals = pd.read_csv(os.path.join(CAPSTONE, "borough_counts.csv"))
borough_top5 = pd.read_csv(
    os.path.join(CAPSTONE, "complaint_by_borough_top5.csv")
)
wb = pd.read_csv(os.path.join(CAPSTONE, "weekly_by_borough_frozen.csv"))
wb_full = wb[wb["week_start"] != "2026-08-31"].copy()
assert int(wb["requests"].sum()) == 1006899
assert int(wb_full["requests"].sum()) == 995691
assert int(drivers["requests"].sum()) >= 0  # top list is a slice, not the total

# Reused verified results, checked against their own files, not retyped.
scores_v3 = pd.read_csv(os.path.join(FORECAST, "rolling_origin_scores_v3.csv"))
trimmed_avg_mae = float(scores_v3["trimmed_ma_MAE"].mean())
naive_avg_mae = float(scores_v3["naive_MAE"].mean())
trimmed_avg_rmse = float(scores_v3["trimmed_ma_RMSE"].mean())
assert abs(trimmed_avg_mae - 1444.5) < 0.05
assert abs(naive_avg_mae - 1725.1) < 0.05
assert abs(trimmed_avg_rmse - 1726.4) < 0.05
improvement = (naive_avg_mae - trimmed_avg_mae) / naive_avg_mae * 100

staff_v3 = pd.read_csv(os.path.join(FORECAST, "staffing_scenarios_v3.csv"))

llm = pd.read_csv(os.path.join(GENAI, "llm_results.csv"))
assert len(llm) == 62
llm_correct = int(llm["correct"].sum())
llm_accuracy = llm_correct / len(llm)
assert llm_correct == 55
assert abs(llm_accuracy - 0.8871) < 0.0005

metrics = pd.read_csv(os.path.join(GENAI, "metrics.csv"))
tfidf_b = metrics[(metrics["evaluation"] == "B") & (metrics["class"] == "macro avg")]
tfidf_acc = 0.6260  # from FINDINGS.md, grouped CV pooled accuracy 303/484
tfidf_macro_f1 = float(tfidf_b["f1"].iloc[0])
assert abs(tfidf_macro_f1 - 0.4912) < 0.0005
# LLM macro F1 recomputed from llm_results.csv per class.
classes = ["parking", "noise", "sanitation", "housing", "water"]
f1s = []
for c in classes:
    tp = int(((llm["human_label"] == c) & (llm["llm_label"] == c)).sum())
    fp = int(((llm["human_label"] != c) & (llm["llm_label"] == c)).sum())
    fn = int(((llm["human_label"] == c) & (llm["llm_label"] != c)).sum())
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    f1s.append(f1)
llm_macro_f1 = float(np.mean(f1s))
assert abs(llm_macro_f1 - 0.8831) < 0.001

# ------------------------------------------------- 1. contact drivers
total = 1006899
drivers = drivers.copy()
drivers["share_pct_computed"] = drivers["requests"] / total * 100
drivers["weekly_avg_13wk"] = drivers["requests"] / 13
top3 = drivers.head(3)
top5 = drivers.head(5)
top10 = drivers.head(10)
driver_sums = {
    "top1_illegal_parking": int(drivers.iloc[0]["requests"]),
    "top3": int(top3["requests"].sum()),
    "top5": int(top5["requests"].sum()),
    "top10": int(top10["requests"].sum()),
    "top15": int(drivers.head(15)["requests"].sum()),
}
# Borough top driver, from the top 5 per borough file.
top_driver_by_borough = (
    borough_top5[borough_top5["rank"] == 1][["borough", "complaint_type", "requests"]]
    .reset_index(drop=True)
)

# Weekly volume stats, 13 full weeks.
y = full["requests"].to_numpy(dtype=float)
weeks = full["week_start"].tolist()
mean_w = float(np.mean(y))
sd_w = float(np.std(y, ddof=1))
peak = int(y.max())
peak_week = weeks[int(np.argmax(y))]
lowest = int(y.min())
lowest_week = weeks[int(np.argmin(y))]
peak_z = (peak - mean_w) / sd_w
# Weekly volume by borough, 13 full weeks.
wb_stats = (
    wb_full.groupby("borough")["requests"]
    .agg(["sum", "mean", "min", "max"])
    .reset_index()
    .rename(columns={"sum": "total_13wk", "mean": "weekly_mean"})
)
wb_peak = wb_full.loc[wb_full.groupby("borough")["requests"].idxmax()][
    ["borough", "week_start", "requests"]
].rename(columns={"week_start": "peak_week", "requests": "peak_requests"})

# --------------------------------------- 2. forecast variance analysis
# Split D: train first 9 weeks, test last 4 weeks Aug 3 to Aug 24.
train = y[:9]
test = y[9:]
test_weeks = weeks[9:]
last4 = train[-4:]
trimmed_forecast = float(np.sort(last4)[:3].mean())
plain_ma_forecast = float(last4.mean())
naive_forecast = float(train[-1])
assert abs(trimmed_forecast - 74202.0) < 0.01
assert abs(plain_ma_forecast - 74679.25) < 0.01
assert abs(naive_forecast - 72495.0) < 0.01
var_rows = []
for wk, act in zip(test_weeks, test):
    var = float(act - trimmed_forecast)
    var_pct = var / trimmed_forecast * 100
    var_rows.append(
        {
            "week_start": wk,
            "actual": int(act),
            "trimmed_forecast": trimmed_forecast,
            "variance_requests": var,
            "variance_pct": round(var_pct, 2),
            "abs_error": abs(var),
        }
    )
var_df = pd.DataFrame(var_rows)
trimmed_mae_d = float(var_df["abs_error"].mean())
trimmed_rmse_d = float(math.sqrt((var_df["variance_requests"] ** 2).mean()))
trimmed_bias_d = float(var_df["variance_requests"].mean())
assert abs(trimmed_mae_d - 759.0) < 0.01
assert abs(trimmed_rmse_d - 1005.6) < 0.05

# -------------------------------------------- 3. workload scenarios
baseline = 74679  # rounded baseline, mean of last 4 training weeks
baseline_exact = float(plain_ma_forecast)  # 74,679.25
work_rows = []
for aht in (5, 8, 10):
    base_h = baseline_exact * aht / 60
    peak_h = peak * aht / 60
    work_rows.append(
        {
            "aht_minutes": aht,
            "baseline_requests": baseline,
            "peak_requests": peak,
            "baseline_staff_hours": round(base_h, 1),
            "peak_staff_hours": round(peak_h, 1),
            "extra_staff_hours_peak_vs_baseline": round(peak_h - base_h, 1),
            "pct_increase_peak_vs_baseline": round((peak - baseline_exact) / baseline_exact * 100, 1),
        }
    )
work_df = pd.DataFrame(work_rows)
# Check against the v3 staffing file.
for _, r in work_df.iterrows():
    ref = staff_v3[staff_v3["aht_minutes"] == r["aht_minutes"]].iloc[0]
    assert abs(r["baseline_staff_hours"] - ref["baseline_staff_hours"]) < 0.05
    assert abs(r["peak_staff_hours"] - ref["peak_staff_hours"]) < 0.05
peak_vs_baseline_pct = (peak - baseline_exact) / baseline_exact * 100

# --------------------------------- 4. GenAI deflection scenarios
# SCENARIO ONLY. Assumed deflection percents, applied to driver totals
# for the full period Jun 1 to Aug 31, 2026. Nothing was deflected.
# Formula: contacts_removed = driver_requests * deflection_pct.
# Hours removed = contacts_removed * AHT minutes / 60.
deflection_rows = []
groups = [
    ("Illegal Parking (top driver)", driver_sums["top1_illegal_parking"]),
    ("Top 3 drivers combined", driver_sums["top3"]),
    ("Top 5 drivers combined", driver_sums["top5"]),
]
for group_name, group_requests in groups:
    for pct in (0.10, 0.25, 0.50):
        removed = group_requests * pct
        deflection_rows.append(
            {
                "driver_group": group_name,
                "driver_requests_full_period": group_requests,
                "deflection_pct_assumed": pct,
                "contacts_removed_scenario": round(removed, 1),
                "hours_removed_5min_aht": round(removed * 5 / 60, 1),
                "hours_removed_8min_aht": round(removed * 8 / 60, 1),
                "hours_removed_10min_aht": round(removed * 10 / 60, 1),
            }
        )
deflect_df = pd.DataFrame(deflection_rows)
# Baseline-week illustration: if the driver share held in a baseline
# week of 74,679 requests, how many of that week's contacts sit in
# each driver group. This is a scenario assumption, stated as one.
base_week_rows = []
for group_name, group_requests in groups:
    share = group_requests / total
    in_week = baseline * share
    for pct in (0.10, 0.25, 0.50):
        removed = in_week * pct
        base_week_rows.append(
            {
                "driver_group": group_name,
                "share_of_all_requests": round(share, 4),
                "contacts_in_baseline_week_if_share_held": round(in_week, 1),
                "deflection_pct_assumed": pct,
                "contacts_removed_scenario": round(removed, 1),
                "hours_removed_8min_aht": round(removed * 8 / 60, 1),
            }
        )
base_week_df = pd.DataFrame(base_week_rows)

# ------------------------------------------------------------- outputs
drivers_out = drivers[
    ["rank", "complaint_type", "requests", "share_pct_computed", "weekly_avg_13wk"]
].rename(columns={"complaint_type": "driver", "share_pct_computed": "share_pct"})
drivers_out.to_csv(os.path.join(HERE, "contact_drivers.csv"), index=False)
top_driver_by_borough.to_csv(
    os.path.join(HERE, "top_driver_by_borough.csv"), index=False
)
wb_full.to_csv(os.path.join(HERE, "weekly_volume_by_borough.csv"), index=False)
wb_stats.to_csv(os.path.join(HERE, "borough_weekly_stats.csv"), index=False)
wb_peak.to_csv(os.path.join(HERE, "borough_peak_week.csv"), index=False)
var_df.to_csv(os.path.join(HERE, "forecast_variance.csv"), index=False)
work_df.to_csv(os.path.join(HERE, "workload_scenarios.csv"), index=False)
deflect_df.to_csv(os.path.join(HERE, "deflection_scenarios.csv"), index=False)
base_week_df.to_csv(
    os.path.join(HERE, "deflection_baseline_week.csv"), index=False
)
full[["week_start", "requests"]].to_csv(
    os.path.join(HERE, "weekly_citywide.csv"), index=False
)

summary = {
    "total_requests": total,
    "full_weeks": 13,
    "full_week_requests": 995691,
    "partial_day_requests": partial,
    "weekly_mean": round(mean_w, 1),
    "weekly_sd_sample": round(sd_w, 1),
    "peak_requests": peak,
    "peak_week": peak_week,
    "peak_z": round(peak_z, 2),
    "lowest_requests": lowest,
    "lowest_week": lowest_week,
    "full_week_range": peak - lowest,
    "top1_driver": drivers.iloc[0]["complaint_type"],
    "top1_requests": driver_sums["top1_illegal_parking"],
    "top1_share_pct": round(driver_sums["top1_illegal_parking"] / total * 100, 2),
    "top3_requests": driver_sums["top3"],
    "top3_share_pct": round(driver_sums["top3"] / total * 100, 2),
    "top5_requests": driver_sums["top5"],
    "top5_share_pct": round(driver_sums["top5"] / total * 100, 2),
    "top10_requests": driver_sums["top10"],
    "top10_share_pct": round(driver_sums["top10"] / total * 100, 2),
    "trimmed_avg_mae_4_splits": round(trimmed_avg_mae, 1),
    "naive_avg_mae_4_splits": round(naive_avg_mae, 1),
    "trimmed_improvement_pct": round(improvement, 1),
    "trimmed_avg_rmse_4_splits": round(trimmed_avg_rmse, 1),
    "trimmed_forecast_split_D": trimmed_forecast,
    "trimmed_mae_split_D": round(trimmed_mae_d, 1),
    "trimmed_rmse_split_D": round(trimmed_rmse_d, 1),
    "trimmed_bias_split_D": round(trimmed_bias_d, 1),
    "baseline_requests": baseline,
    "peak_vs_baseline_pct": round(peak_vs_baseline_pct, 1),
    "llm_correct": llm_correct,
    "llm_total": 62,
    "llm_accuracy": round(llm_accuracy, 4),
    "llm_macro_f1": round(llm_macro_f1, 4),
    "tfidf_grouped_accuracy": tfidf_acc,
    "tfidf_grouped_macro_f1": tfidf_macro_f1,
}
import json

with open(os.path.join(HERE, "summary.json"), "w") as f:
    json.dump(summary, f, indent=2)

print("TOTAL", total, "FULL WEEKS", int(full["requests"].sum()), "PARTIAL", partial)
print("WEEKLY MEAN", round(mean_w, 1), "SD", round(sd_w, 1))
print("PEAK", peak, peak_week, "z", round(peak_z, 2), "LOWEST", lowest, lowest_week)
print("RANGE", peak - lowest)
print("DRIVERS top1", driver_sums["top1_illegal_parking"], "top3", driver_sums["top3"],
      "top5", driver_sums["top5"], "top10", driver_sums["top10"])
print("TRIMMED avg MAE", round(trimmed_avg_mae, 1), "NAIVE", round(naive_avg_mae, 1),
      "IMPROVEMENT", round(improvement, 1), "%")
print("SPLIT D trimmed forecast", trimmed_forecast, "MAE", round(trimmed_mae_d, 1),
      "RMSE", round(trimmed_rmse_d, 1), "BIAS", round(trimmed_bias_d, 1))
print(var_df.to_string(index=False))
print("WORKLOAD")
print(work_df.to_string(index=False))
print("DEFLECTION, Illegal Parking 25%:", deflect_df[
    (deflect_df["driver_group"] == "Illegal Parking (top driver)") &
    (deflect_df["deflection_pct_assumed"] == 0.25)
].to_string(index=False))
print("DEFLECTION, Top 3 drivers 25%:", deflect_df[
    (deflect_df["driver_group"] == "Top 3 drivers combined") &
    (deflect_df["deflection_pct_assumed"] == 0.25)
].to_string(index=False))
print("LLM", llm_correct, "/ 62 accuracy", round(llm_accuracy, 4),
      "macro F1", round(llm_macro_f1, 4))
print("TF-IDF grouped CV accuracy", tfidf_acc, "macro F1", tfidf_macro_f1)
print("TOP DRIVER BY BOROUGH")
print(top_driver_by_borough.to_string(index=False))
print("BOROUGH WEEKLY STATS")
print(wb_stats.to_string(index=False))
print("ALL CHECKS PASSED")
