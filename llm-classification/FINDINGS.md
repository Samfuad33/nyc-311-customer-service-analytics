# GenAI Complaint Analysis: findings

Data: NYC 311 service requests, NYC Open Data, Socrata API dataset
erm2-nwe9. Fetched by fetch_sample.py on Nov 28, 2026.
No TD Bank data, no Netflix data, no synthetic data, no Kaggle data.
No LLM was used to label or classify anything.

## Reconciliation

- Rows fetched: 2,800. That is 7 days times 400 rows per day:
  Jun 1, Jun 15, Jun 29, Jul 13, Jul 27, Aug 10, Aug 24, 2026.
  Each day is the earliest 400 matching rows for that day, so
  this is a convenience sample, not a random sample.
- Date range in the fetched rows: Jun 1, 2026 00:00:03 to
  Aug 24, 2026 01:29:58.
- This sample does not reconcile to the capstone total of
  1,006,899 requests for Jun 1 to Aug 31, 2026, and it is not
  supposed to. It is 2,800 rows drawn from 7 days inside that
  period. The capstone totals I cite for context come from the
  frozen capstone files: Illegal Parking 156,987, Noise -
  Residential 94,632, Noise - Street/Sidewalk 72,839. Note the
  tidy file lists Water System as 24,804, which is the known
  stale value; the frozen value is 24,723, and I use 24,723.
- Unique descriptor values in the fetched rows: 62.
- Hand labels cover all 62 descriptors. Raw rows with no label: 0.
- Class counts before capping: noise 1,947, parking 669,
  sanitation 102, housing 54, water 28. Sum: 1,947 + 669 + 102
  + 54 + 28 = 2,800. This matches the fetched rows.
- Labeled sample after capping each class at 150 rows
  (random_state 42): parking 150, noise 150, sanitation 102,
  housing 54, water 28. Sum: 484 rows.
- The labeled sample covers 52 of the 62 descriptors. Random
  capping dropped 10 rare descriptors, all in noise, which has
  only 8 unique descriptors in the sample out of 18 in the raw
  data. Parking has 16, sanitation 11, housing 9, water 8.
- No descriptor needed an "other" class. All 62 mapped to the
  five named classes.

## Hand labels versus the official complaint type

I checked my hand labels against a rule that maps the official
complaint type to a class: Illegal Parking, Blocked Driveway,
Abandoned Vehicle to parking; all Noise types to noise;
UNSANITARY CONDITION, Dirty Condition, Missed Collection,
Rodent to sanitation; PLUMBING, PAINT/PLASTER, HEAT/HOT WATER
to housing; Water System to water.

- Descriptors agreeing: 62 of 62.
- Rows agreeing: 2,800 of 2,800.
- This is expected, because I labeled with the complaint type
  in view. The manual work was reading each descriptor and
  deciding the class, including three judgment calls recorded
  in descriptor_labels.csv: MOLD and SEWAGE to sanitation,
  WATER SUPPLY to housing.

## Model

TF-IDF (word n-grams 1 to 2, lowercase, sublinear TF) plus
logistic regression (max_iter 1000, class_weight balanced,
random_state 42). Input is the descriptor text only. The
classifier never sees complaint_type, borough, or date.

## Evaluation A: random stratified 80/20 split

- Train: 387 rows. Test: 97 rows. 387 + 97 = 484.
- Accuracy: 1.0000. Errors: 0 of 97.
- Per class, precision, recall, F1, support:
  - Parking: 1.0000, 1.0000, 1.0000, 30
  - Noise: 1.0000, 1.0000, 1.0000, 30
  - Sanitation: 1.0000, 1.0000, 1.0000, 20
  - Housing: 1.0000, 1.0000, 1.0000, 11
  - Water: 1.0000, 1.0000, 1.0000, 6
- Macro F1: 1.0000. Weighted F1: 1.0000.
- Lowest-confidence correct predictions: "Unauthorized Bus
  Layover" 0.36, "SEWAGE" 0.37, "Car/Truck Music" 0.51,
  "Condition Attracting Rodents" 0.57, "LOW WATER PRESSURE -
  WLWP" 0.58.
- This result is not evidence the model generalizes. The test
  rows use the same 62 descriptor strings as the training rows,
  so the model memorized a short fixed vocabulary. I report it
  so the contrast with evaluation B is visible.

## Evaluation B: grouped 5-fold cross-validation by descriptor

- Whole descriptor values are held out in each fold. Every row
  is tested once with wording its training fold never saw.
- Pooled out-of-fold predictions: 484 rows.
- Accuracy: 0.6260. Correct: 303 of 484. Errors: 181 of 484.
  303 / 484 = 0.6260.
- Fold accuracies: 1.0000, 0.3478, 0.2717, 0.9341, 0.4725.
  Mean: (1.0000 + 0.3478 + 0.2717 + 0.9341 + 0.4725) / 5
  = 0.6052. Fold test rows: 118, 92, 92, 91, 91. Sum: 484.
  Fold 1 held out only "Loud Music/Party" and still scored
  1.0000, because "Loud" and "Music" appear in other noise
  descriptors. Folds 2 and 3 scored lowest because they held
  out most of the housing and sanitation vocabulary.
- Per class, precision, recall, F1, support:
  - Parking: 0.5691, 0.7133, 0.6331, 150
  - Noise: 1.0000, 0.9067, 0.9510, 150
  - Sanitation: 0.4286, 0.3529, 0.3871, 102
  - Housing: 0.0000, 0.0000, 0.0000, 54
  - Water: 0.3380, 0.8571, 0.4848, 28
- Macro F1: 0.4912. Weighted F1: 0.6006.
- Confusion matrix, rows true, columns predicted, order
  parking, noise, sanitation, housing, water:
  - Parking: 107, 0, 3, 0, 40. Row sum: 150.
  - Noise: 1, 136, 12, 1, 0. Row sum: 150.
  - Sanitation: 64, 0, 36, 2, 0. Row sum: 102.
  - Housing: 14, 0, 33, 0, 7. Row sum: 54.
  - Water: 2, 0, 0, 2, 24. Row sum: 28.
  - Column sums: parking 188, noise 136, sanitation 84,
    housing 5, water 71. Total: 484.

## Error analysis, evaluation B

- Housing was never predicted. All 54 housing rows were
  wrong: 33 went to sanitation, 14 to parking, 7 to water.
  Housing descriptors are single words with no shared words
  between them ("CEILING", "WALL", "TOILET", "BASIN/SINK"),
  so unseen housing wording has nothing for the model to
  learn from.
- Sanitation: 64 of 102 rows were predicted as parking.
  Example errors: "PESTS" predicted parking, confidence 0.28;
  "Condition Attracting Rodents" predicted parking, 0.28;
  "SEWAGE" predicted parking, 0.28.
- Parking: 40 of 150 rows were predicted as water. All of
  them are "Blocked Hydrant", which shares the word "hydrant"
  with water complaints. Confidence 0.41.
- Water: recall 0.8571 but precision 0.3380. The model finds
  most water rows but also takes in the 40 "Blocked Hydrant"
  parking rows.
- Noise: 136 of 150 correct. 12 went to sanitation, 1 to
  parking, 1 to housing. Example: "Banging/Pounding"
  predicted sanitation, confidence 0.28.
- The model is often unsure when it is wrong: the first ten
  errors in the run all had confidence 0.24 to 0.45. The
  lowest-confidence correct predictions were also weak:
  "GARBAGE/RECYCLING STORAGE" at 0.28.

## What the two evaluations mean together

Evaluation A shows the model learned the 62-value vocabulary.
Evaluation B shows it does not generalize to new wording:
accuracy 0.6260, macro F1 0.4912, and housing F1 0.0000. That
is the honest result, and it is the useful one. A real
contact-center classifier needs free-text narratives, many
more distinct wordings, and a human-labeled sample that covers
each class. Short fixed descriptors are not enough.

## Files

- fetch_sample.py: API fetch, 2,800 rows, 7 days.
- raw_sample.csv: the 2,800 fetched rows.
- descriptor_labels.csv: my hand labels for all 62 descriptors.
- labeled_sample.csv: the 484-row capped labeled sample.
- classify.py: model, evaluation A, evaluation B.
- metrics.csv: precision, recall, F1 for both evaluations.
- README.md: project summary in my own words.
