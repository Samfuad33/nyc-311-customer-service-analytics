"""Classify NYC 311 complaints into contact-driver classes from
descriptor text only.

Data: real NYC 311 requests from NYC Open Data, Socrata API
dataset erm2-nwe9, fetched by fetch_sample.py on 2026-11-28.
The workspace files had no descriptor text, so this sample is
the source. No TD Bank data, no Netflix data, no synthetic data,
no Kaggle data. No LLM was used to label or classify anything.

Labels: I read all 62 unique descriptor values by hand and
assigned each one a driver class. The assignments live in
descriptor_labels.csv, with notes on the three judgment calls
(MOLD, SEWAGE, WATER SUPPLY). The classifier sees the descriptor
text only. It never sees complaint_type, borough or date, because
complaint_type maps almost directly to the class and using it
would leak the label.

Classes: parking, noise, sanitation, housing, water. No
descriptor needed an "other" class, so "other" has zero rows.

Balance: noise and parking dominate the raw sample, so I cap
each class at 150 rows (random_state 42) before splitting.
Otherwise the model would mostly learn to predict noise.

Two evaluations:
A. Random stratified 80/20 split. Warning: only 62 unique
   descriptor strings exist, so test rows share descriptor
   text with training rows. This measures whether the model
   learned the descriptor-to-class mapping, not how it handles
   brand-new wording.
B. Grouped split by descriptor: whole descriptor values are
   held out, so the test set has wording the model never saw.
   This is the honest generalization test, and it is harder.
"""
import csv
import random
from collections import Counter, defaultdict

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix)
from sklearn.model_selection import train_test_split

BASE = "/home/hatch/workspace/projects/genai-complaint-analysis/"
CLASSES = ["parking", "noise", "sanitation", "housing", "water"]

# --- Load hand labels -------------------------------------------------
labels = {}
with open(BASE + "descriptor_labels.csv", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        labels[row["descriptor"]] = row["driver_label"]
print("hand-labeled descriptors:", len(labels))

# --- Load raw sample, apply hand labels -------------------------------
rows = []
with open(BASE + "raw_sample.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        lab = labels.get(r["descriptor"])
        if lab is None:
            print("WARNING: unlabeled descriptor:", repr(r["descriptor"]))
            continue
        rows.append({
            "unique_key": r["unique_key"],
            "created_date": r["created_date"],
            "borough": r["borough"],
            "complaint_type": r["complaint_type"],
            "descriptor": r["descriptor"],
            "driver_label": lab,
            "label_source": "hand label from descriptor text",
        })
print("rows labeled:", len(rows))
print("class counts before cap:", Counter(r["driver_label"] for r in rows))

# --- Cap each class at 150 rows ---------------------------------------
random.seed(42)
by_class = defaultdict(list)
for r in rows:
    by_class[r["driver_label"]].append(r)
sampled = []
for c in CLASSES:
    pool = by_class[c][:]
    random.shuffle(pool)
    sampled.extend(pool[:150])
random.shuffle(sampled)
print("labeled sample size:", len(sampled))
print("class counts in sample:", Counter(r["driver_label"] for r in sampled))

with open(BASE + "labeled_sample.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["unique_key", "created_date", "borough",
                                      "complaint_type", "descriptor",
                                      "driver_label", "label_source"])
    w.writeheader()
    w.writerows(sampled)

X = [r["descriptor"] for r in sampled]
y = np.array([r["driver_label"] for r in sampled])

def build_model():
    vec = TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=1,
                          sublinear_tf=True)
    clf = LogisticRegression(max_iter=1000, class_weight="balanced",
                             random_state=42)
    return vec, clf

def evaluate(name, X_train, y_train, X_test, y_test, test_rows):
    vec, clf = build_model()
    Xtr = vec.fit_transform(X_train)
    Xte = vec.transform(X_test)
    clf.fit(Xtr, y_train)
    pred = clf.predict(Xte)
    proba = clf.predict_proba(Xte)
    acc = accuracy_score(y_test, pred)
    print("\n" + "=" * 70)
    print(name)
    print("train:", len(y_train), "test:", len(y_test), "accuracy:", round(acc, 4))
    print(classification_report(y_test, pred, labels=CLASSES,
                                target_names=CLASSES, digits=4, zero_division=0))
    print("confusion matrix (rows true, cols predicted, order",
          CLASSES, "):")
    print(confusion_matrix(y_test, pred, labels=CLASSES))
    errors = []
    for i, (t, p, row) in enumerate(zip(y_test, pred, test_rows)):
        if t != p:
            conf = float(np.max(proba[i]))
            errors.append((row["descriptor"], row["complaint_type"], t, p, conf))
    print("errors:", len(errors))
    for e in errors[:10]:
        print("  WRONG descriptor=%r complaint_type=%r true=%s pred=%s conf=%.2f" % e)
    correct_conf = sorted(
        (float(np.max(proba[i])), test_rows[i]["descriptor"], y_test[i], pred[i])
        for i in range(len(y_test)) if y_test[i] == pred[i])
    print("lowest-confidence correct predictions:")
    for c in correct_conf[:5]:
        print("  conf=%.2f descriptor=%r true=%s pred=%s" % c)
    return {"name": name, "accuracy": acc, "errors": errors,
            "report": classification_report(y_test, pred, labels=CLASSES,
                                            target_names=CLASSES, digits=4,
                                            zero_division=0, output_dict=True)}

# --- Evaluation A: random stratified split ----------------------------
X_train, X_test, y_train, y_test, rows_train, rows_test = train_test_split(
    X, y, sampled, test_size=0.2, random_state=42, stratify=y)
res_a = evaluate("A. Random stratified 80/20 split (descriptor text repeats)",
                 X_train, y_train, X_test, y_test, rows_test)

# --- Evaluation B: grouped 5-fold cross-validation by descriptor ------
# Whole descriptor values are held out in each fold, so every row
# is tested once with wording its training fold never saw. This
# is the honest generalization test. A single grouped split was
# too unstable: one descriptor, "Loud Music/Party", is 118 of the
# 150 noise rows, so any single split is dominated by which few
# descriptors land in the test set. Pooling the five folds gives
# every row one out-of-fold prediction.
from sklearn.model_selection import GroupKFold

groups = np.array([r["descriptor"] for r in sampled])
oof_pred = np.empty(len(y), dtype=object)
oof_proba = np.zeros((len(y), len(CLASSES)))
gkf = GroupKFold(n_splits=5)
for fold, (tr_idx, te_idx) in enumerate(gkf.split(X, y, groups)):
    vec, clf = build_model()
    clf.fit(vec.fit_transform([X[i] for i in tr_idx]), y[tr_idx])
    fold_pred = clf.predict(vec.transform([X[i] for i in te_idx]))
    fold_proba = clf.predict_proba(vec.transform([X[i] for i in te_idx]))
    oof_pred[te_idx] = fold_pred
    # predict_proba columns follow clf.classes_; map them to CLASSES order
    for j, c in enumerate(clf.classes_):
        oof_proba[te_idx, CLASSES.index(c)] = fold_proba[:, j]
    print("fold", fold + 1, "train rows:", len(tr_idx),
          "test rows:", len(te_idx),
          "held-out descriptors:", sorted(set(groups[te_idx])),
          "fold accuracy:", round(accuracy_score(y[te_idx], fold_pred), 4))

# Pooled out-of-fold report, computed directly below.
acc_b = accuracy_score(y, oof_pred)
print("\n" + "=" * 70)
print("B. Grouped 5-fold CV by descriptor (pooled out-of-fold predictions)")
print("test rows (each predicted once, descriptor unseen in its fold):",
      len(y), "accuracy:", round(acc_b, 4))
print(classification_report(y, oof_pred, labels=CLASSES,
                            target_names=CLASSES, digits=4, zero_division=0))
print("confusion matrix (rows true, cols predicted, order",
      CLASSES, "):")
print(confusion_matrix(y, oof_pred, labels=CLASSES))
errors_b = []
for i, (t, p, row) in enumerate(zip(y, oof_pred, sampled)):
    if t != p:
        errors_b.append((row["descriptor"], row["complaint_type"], t, p,
                         float(np.max(oof_proba[i]))))
print("errors:", len(errors_b))
for e in errors_b[:10]:
    print("  WRONG descriptor=%r complaint_type=%r true=%s pred=%s conf=%.2f" % e)
correct_conf_b = sorted(
    (float(np.max(oof_proba[i])), sampled[i]["descriptor"], y[i], oof_pred[i])
    for i in range(len(y)) if y[i] == oof_pred[i])
print("lowest-confidence correct predictions:")
for c in correct_conf_b[:5]:
    print("  conf=%.2f descriptor=%r true=%s pred=%s" % c)
res_b = {"name": "B", "accuracy": acc_b, "errors": errors_b,
         "report": classification_report(y, oof_pred, labels=CLASSES,
                                         target_names=CLASSES, digits=4,
                                         zero_division=0, output_dict=True)}

# --- Save metrics ------------------------------------------------------
with open(BASE + "metrics.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["evaluation", "class", "precision", "recall", "f1", "support"])
    for res in (res_a, res_b):
        rep = res["report"]
        for c in CLASSES:
            w.writerow([res["name"][:1], c, round(rep[c]["precision"], 4),
                        round(rep[c]["recall"], 4), round(rep[c]["f1-score"], 4),
                        int(rep[c]["support"])])
        w.writerow([res["name"][:1], "accuracy", "", "", "",
                    int(rep["accuracy"] * 0 + sum(rep[c]["support"] for c in CLASSES))])
        w.writerow([res["name"][:1], "macro avg", round(rep["macro avg"]["precision"], 4),
                    round(rep["macro avg"]["recall"], 4),
                    round(rep["macro avg"]["f1-score"], 4),
                    int(rep["macro avg"]["support"])])
        w.writerow([res["name"][:1], "weighted avg", round(rep["weighted avg"]["precision"], 4),
                    round(rep["weighted avg"]["recall"], 4),
                    round(rep["weighted avg"]["f1-score"], 4),
                    int(rep["weighted avg"]["support"])])
print("\nwrote metrics.csv")
