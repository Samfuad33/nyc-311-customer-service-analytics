# GenAI and Complaint Text Analysis: Classifying NYC 311 Requests by Contact Driver

## Why I built this

At the TD Bank teller line I saw why customers contact a service desk. People come in about lost cards, PIN resets, account questions, and ID checks. I wanted to learn how to turn that kind of contact text into drivers a team can act on. I used public 311 data only. No TD Bank customer data was used, and no Netflix data was used.

## My data

I used public NYC 311 service requests from NYC Open Data, Jun 1 to Aug 31, 2026. The capstone total for that period is 1,006,899 requests. My sample is much smaller. I fetched 2,800 real rows from the Socrata API, dataset erm2-nwe9, on Nov 28, 2026. I took 400 rows from each of seven days: Jun 1, Jun 15, Jun 29, Jul 13, Jul 27, Aug 10, and Aug 24. I had to fetch from the API because the workspace files have no descriptor text. The tidy file is aggregated counts, and the cleaned sample has only the complaint type, not the text.

Each row has a descriptor, which is the short text of the request, like "Loud Music/Party" or "Blocked Hydrant". There are only 62 unique descriptor values in the 2,800 rows. That matters for the results below.

## What I did

First I defined a taxonomy of five contact drivers: parking, noise, sanitation, housing, and water. Then I read all 62 descriptor values by hand and assigned each one a class. The assignments are in descriptor_labels.csv, with notes on the three judgment calls I made. "MOLD" and "SEWAGE" went to sanitation because the official complaint was UNSANITARY CONDITION. "WATER SUPPLY" went to housing because it was a PLUMBING complaint about water inside a home, not a Water System problem with hydrants or mains.

I checked my hand labels against the official complaint type. All 62 descriptors agreed, and all 2,800 rows agreed. That is expected, because I labeled with the complaint type in view. The manual work was reading each descriptor and deciding the class.

Then I capped each class at 150 rows, because noise and parking dominate the raw sample. My labeled sample has 484 rows: parking 150, noise 150, sanitation 102, housing 54, and water 28. The labeled sample is in labeled_sample.csv.

I trained a TF-IDF plus logistic regression classifier on the descriptor text only. I did not give it the complaint type, the borough, or the date. Complaint type maps almost directly to the class, so using it would leak the label. This is a baseline model, not a production model. No LLM was used to label or classify anything.

## What I found

I ran two evaluations, and they tell very different stories.

Evaluation A is a random 80/20 split: 387 rows to train, 97 to test. Accuracy was 1.0000, and every class had precision, recall, and F1 of 1.00. There were zero errors. That sounds perfect, but it means very little. The test rows use the same 62 descriptor strings as the training rows, so the model mostly memorized a short fixed vocabulary.

Evaluation B is the honest test. I used grouped 5-fold cross-validation by descriptor, so each row was tested once with wording its training fold had never seen. Accuracy was 0.6260, macro F1 was 0.4912, and weighted F1 was 0.6006. Fold accuracies were 1.0000, 0.3478, 0.2717, 0.9341, and 0.4725, with a mean of 0.6052. The folds vary a lot because one descriptor, "Loud Music/Party", is 118 of the 150 noise rows.

Per-class results for evaluation B:

| Class | Precision | Recall | F1 | Support |
| --- | --- | --- | --- | --- |
| Parking | 0.5691 | 0.7133 | 0.6331 | 150 |
| Noise | 1.0000 | 0.9067 | 0.9510 | 150 |
| Sanitation | 0.4286 | 0.3529 | 0.3871 | 102 |
| Housing | 0.0000 | 0.0000 | 0.0000 | 54 |
| Water | 0.3380 | 0.8571 | 0.4848 | 28 |

Noise is easy because its words are distinctive. Housing failed completely. All 54 housing rows were wrong: 33 went to sanitation, 14 to parking, and 7 to water. Housing descriptors are single words like "CEILING", "WALL", and "TOILET", with no shared words between them, so unseen housing wording is unclassifiable for this model. Sanitation also struggled: 64 of 102 sanitation rows were predicted as parking. Parking lost 40 of 150 rows to water, because "Blocked Hydrant" shares the word "hydrant" with water complaints.

## Limitations

This is public 311 text, not Netflix customer conversations. The descriptors are short labels, not free-text messages, so this does not prove I can classify real customer conversations. The sample is a convenience sample: the earliest 400 matching rows from seven days, so it leans toward early-morning requests, and noise is overrepresented. The labeled sample covers only 52 of the 62 descriptors, because random capping dropped the rare ones. The housing and water classes are small, with 54 and 28 rows. I built no LLM agent and no RAG system. Nothing here is deployed.

## What I would do next with a real LLM

If I had real customer conversation text, I would start by defining the taxonomy with the team that owns the contacts. I would manually label a sample myself, then ask an LLM to classify the same sample with clear instructions and a few examples. I would compare the LLM labels to my human labels, measure precision and recall per class, and read the errors to find where the taxonomy is unclear. I would check privacy first: no customer names, account numbers, or other personal data would go to the LLM, and I would document what data was sent, what was kept, and where the model can be wrong. I would keep a human in the loop for low-confidence cases, and I would re-check the labels on a regular schedule because contact reasons change.

## Files

- fetch_sample.py: fetches the real sample from the NYC Open Data API.
- raw_sample.csv: the 2,800 fetched rows.
- descriptor_labels.csv: my hand labels for all 62 descriptors.
- labeled_sample.csv: the 484-row labeled sample used for training.
- classify.py: the TF-IDF plus logistic regression model and both evaluations.
- metrics.csv: precision, recall, and F1 for both evaluations.
- FINDINGS.md: every number reconciled.
