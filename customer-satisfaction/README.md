# NYC 311 Customer Satisfaction Survey Analysis

I analyzed real public survey data about how customers rated 311 call takers. I did this as an independent portfolio project. I used no TD Bank data. I used no Netflix data.

## Dataset

- Name: 311 Customer Satisfaction Survey
- Dataset ID: kizp-4dfk
- Source: NYC Open Data (Socrata), https://data.cityofnewyork.us/d/kizp-4dfk
- API: https://data.cityofnewyork.us/resource/kizp-4dfk.json
- Rows: 28,816 survey responses, counted with the API on November 28, 2026
- Columns: 13
- Catalog page last updated: June 23, 2026
- Survey completion dates in the data: November 5, 2020 to December 19, 2025

## Columns in the data

Year, Campaign, Channel, Survey Type, Start Time, Completion Time, Survey Language, Overall Satisfaction, Wait Time, Agent - Customer Service, Agent - Job Knowledge, Answer Satisfaction, NPS.

## What the data does not have

The data has no borough field. It has no complaint type field. It has no conversation transcripts. It has no call recordings. I did not analyze satisfaction by borough or by complaint type, because those fields do not exist here. Channel has only one value, NYC311 Call Center, in all 28,816 rows. Survey Type has only one value, Customer Satisfaction (CSAT) Survey, in all 28,816 rows.

## Files

- raw_csat.json: the full dataset, all 28,816 rows, fetched from the Socrata API on November 28, 2026
- metadata.json: the dataset metadata from the Socrata API
- analyze.py: the script that computed every number in this project
- summary.json: all computed results in one file
- dist_overall_satisfaction.csv, dist_wait_time.csv, dist_agent_customer_service.csv, dist_agent_job_knowledge.csv, dist_answer_satisfaction.csv, dist_nps.csv: distributions for each question
- by_year.csv, by_campaign.csv, by_channel.csv, by_survey_type.csv, by_survey_language.csv: breakdowns
- nps_by_overall_satisfaction.csv: mean NPS for each overall satisfaction level
- FINDINGS.md: my findings in plain words

## Method

I fetched the full dataset with one API call. I counted every answer in Python. I used top-2-box as Strongly Agree plus Agree. I used NPS the standard way. Promoters scored 9 or 10. Passives scored 7 or 8. Detractors scored 6 or less. NPS score is percent promoters minus percent detractors.

One data quirk I found: the scale has a value called Neutral instead of Neither Agree nor Disagree, and Neither Agree nor Disagree has zero rows. Two rows have odd values, one "Agree+I1030" for Agent - Customer Service and one "SATISFACTORIO" for Agent - Job Knowledge. One row is missing Agent - Job Knowledge. NPS is missing on 25 rows. I kept those rows in the counts and I report them in FINDINGS.md.

## Headline results

- Overall Satisfaction top-2-box: 80.87 percent. Strongly Agree 55.93 percent, Agree 24.94 percent.
- Agent - Customer Service top-2-box: 89.48 percent, the highest of the five questions.
- Answer Satisfaction top-2-box: 66.25 percent, the lowest of the five questions.
- NPS: mean 8.42, median 10, NPS score 53.25. Promoters 69.68 percent, passives 13.90 percent, detractors 16.43 percent.
- Spanish-language surveys scored higher than English-language surveys. Spanish top-2-box was 86.45 percent and mean NPS was 9.07. English top-2-box was 79.69 percent and mean NPS was 8.32.
- The weakest area is whether the answer solved the problem. Answer Satisfaction was rated Disagree or Strongly Disagree on 5,358 rows, 18.59 percent of all responses.

## Limitations

This is 311 satisfaction data, not Netflix customer conversations. It tells me how callers rated 311 call takers. It does not tell me why an answer failed. It does not show what the caller asked. Surveys were sent during campaigns that ran sporadically, so this is not a random sample of all 311 calls. The data covers 2020 to 2025. Nothing here was deployed. I built no LLM agent. I built no RAG system. I used no customer names or personal data. The city removed personal information before publishing the data.
