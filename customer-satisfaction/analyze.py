"""Analyze the NYC 311 Customer Satisfaction Survey (kizp-4dfk).
Reads raw_csat.json (28,816 rows fetched from the Socrata API).
Writes summary.json and CSV tables. No invented data.
"""
import json, csv, os
from collections import Counter, defaultdict
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(os.path.join(BASE, "raw_csat.json")))
N = len(rows)
print("rows:", N)

LIKERT = ["Strongly Agree", "Agree", "Neither Agree nor Disagree",
          "Disagree", "Strongly Disagree"]
ITEMS = {
    "overall_satisfaction": "Overall Satisfaction",
    "wait_time": "Wait Time",
    "agent_customer_service": "Agent - Customer Service",
    "agent_job_knowledge": "Agent - Job Knowledge",
    "answer_satisfaction": "Answer Satisfaction",
}


def dist(field):
    c = Counter(r.get(field) for r in rows)
    total = sum(c.values())
    out = []
    for k in LIKERT:
        out.append((k, c.get(k, 0), round(100 * c.get(k, 0) / total, 2)))
    other = [(k, v) for k, v in c.items() if k not in LIKERT]
    return out, other, total


def top2(field):
    c = Counter(r.get(field) for r in rows)
    return round(100 * (c.get("Strongly Agree", 0) + c.get("Agree", 0)) / N, 2)


def write_csv(name, header, data):
    with open(os.path.join(BASE, name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(data)


summary = {"n": N, "dataset_id": "kizp-4dfk"}

# date range
dates = [r["completion_time"][:10] for r in rows if r.get("completion_time")]
summary["completion_date_min"] = min(dates)
summary["completion_date_max"] = max(dates)
starts = [r["start_time"][:10] for r in rows if r.get("start_time")]
summary["start_date_min"] = min(starts)
summary["start_date_max"] = max(starts)
print("completion range:", summary["completion_date_min"], "to", summary["completion_date_max"])

# missing values
missing = {f: sum(1 for r in rows if not r.get(f)) for f in
           ["year", "campaign", "channel", "survey_type", "start_time",
            "completion_time", "survey_language", "overall_satisfaction",
            "wait_time", "agent_customer_service", "agent_job_knowledge",
            "answer_satisfaction", "nps"]}
summary["missing_per_field"] = missing
print("missing:", missing)

# Likert distributions
summary["likert"] = {}
for field, label in ITEMS.items():
    d, other, total = dist(field)
    summary["likert"][field] = {
        "label": label,
        "top2_pct": top2(field),
        "distribution": [{"value": k, "count": v, "pct": p} for k, v, p in d],
        "other_values": other,
    }
    write_csv(f"dist_{field}.csv", ["value", "count", "pct"],
              [(k, v, p) for k, v, p in d])
    print(label, "top2:", top2(field), "dist:", d, "other:", other)

# NPS
nps_vals = [int(r["nps"]) for r in rows if r.get("nps") not in (None, "")]
summary["nps_n"] = len(nps_vals)
summary["nps_mean"] = round(sum(nps_vals) / len(nps_vals), 2)
srt = sorted(nps_vals)
summary["nps_median"] = srt[len(srt) // 2]
prom = sum(1 for v in nps_vals if v >= 9)
pasv = sum(1 for v in nps_vals if 7 <= v <= 8)
detr = sum(1 for v in nps_vals if v <= 6)
summary["nps_promoters"] = prom
summary["nps_promoters_pct"] = round(100 * prom / len(nps_vals), 2)
summary["nps_passives"] = pasv
summary["nps_passives_pct"] = round(100 * pasv / len(nps_vals), 2)
summary["nps_detractors"] = detr
summary["nps_detractors_pct"] = round(100 * detr / len(nps_vals), 2)
summary["nps_score"] = round(100 * prom / len(nps_vals) - 100 * detr / len(nps_vals), 2)
print("NPS mean:", summary["nps_mean"], "median:", summary["nps_median"],
      "score:", summary["nps_score"],
      "prom/pass/det:", prom, pasv, detr)
nps_dist = Counter(nps_vals)
write_csv("dist_nps.csv", ["nps_score", "count"],
          sorted(nps_dist.items()))

# NPS by overall satisfaction level
by_sat = defaultdict(list)
for r in rows:
    if r.get("nps") not in (None, "") and r.get("overall_satisfaction"):
        by_sat[r["overall_satisfaction"]].append(int(r["nps"]))
nps_by_sat = []
for k in LIKERT:
    v = by_sat.get(k, [])
    nps_by_sat.append((k, len(v),
                       round(sum(v) / len(v), 2) if v else None))
summary["nps_by_overall_satisfaction"] = nps_by_sat
write_csv("nps_by_overall_satisfaction.csv",
          ["overall_satisfaction", "n", "mean_nps"], nps_by_sat)
print("NPS by overall satisfaction:", nps_by_sat)

# breakdowns by year, campaign, channel, survey_type, language
def breakdown(field):
    groups = defaultdict(list)
    for r in rows:
        groups[r.get(field, "(missing)")].append(r)
    out = []
    for g, gr in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        n = len(gr)
        t2 = round(100 * sum(1 for r in gr
                             if r.get("overall_satisfaction") in
                             ("Strongly Agree", "Agree")) / n, 2)
        nv = [int(r["nps"]) for r in gr if r.get("nps") not in (None, "")]
        mean_nps = round(sum(nv) / len(nv), 2) if nv else None
        out.append((str(g), n, round(100 * n / N, 2), t2, mean_nps))
    return out


for field in ["year", "campaign", "channel", "survey_type", "survey_language"]:
    b = breakdown(field)
    summary[f"by_{field}"] = [
        {"value": g, "n": n, "pct_of_all": p, "top2_overall_pct": t2,
         "mean_nps": m} for g, n, p, t2, m in b]
    write_csv(f"by_{field}.csv",
              [field, "n", "pct_of_all", "top2_overall_satisfaction_pct",
               "mean_nps"], b)
    print(field, "groups:", len(b))
    for row in b:
        print("   ", row)

# survey duration in minutes (completion minus start)
durs = []
for r in rows:
    try:
        s = datetime.fromisoformat(r["start_time"])
        e = datetime.fromisoformat(r["completion_time"])
        durs.append((e - s).total_seconds() / 60)
    except Exception:
        pass
durs.sort()
summary["duration_n"] = len(durs)
summary["duration_median_min"] = round(durs[len(durs) // 2], 2)
summary["duration_mean_min"] = round(sum(durs) / len(durs), 2)
summary["duration_pct_under_10_min"] = round(
    100 * sum(1 for d in durs if d < 10) / len(durs), 2)
print("duration median/mean min:", summary["duration_median_min"],
      summary["duration_mean_min"], "under 10 min:",
      summary["duration_pct_under_10_min"])

# driver check: overall top-2 rate when each item is low vs high
summary["driver_check"] = {}
for field, label in ITEMS.items():
    if field == "overall_satisfaction":
        continue
    low = [r for r in rows if r.get(field) in ("Disagree", "Strongly Disagree")]
    high = [r for r in rows if r.get(field) in ("Strongly Agree", "Agree")]
    def t2rate(gr):
        return round(100 * sum(1 for r in gr
                               if r.get("overall_satisfaction") in
                               ("Strongly Agree", "Agree")) / len(gr), 2) if gr else None
    summary["driver_check"][field] = {
        "label": label,
        "n_low": len(low), "overall_top2_when_item_low_pct": t2rate(low),
        "n_high": len(high), "overall_top2_when_item_high_pct": t2rate(high),
    }
    print(label, "low n/top2:", len(low), t2rate(low),
          "high n/top2:", len(high), t2rate(high))

json.dump(summary, open(os.path.join(BASE, "summary.json"), "w"), indent=2)
print("saved summary.json and CSVs")
