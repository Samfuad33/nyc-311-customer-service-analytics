# Findings: NYC 311 Customer Satisfaction Survey

I analyzed 28,816 real survey responses from the NYC Open Data dataset kizp-4dfk. Each row is one customer rating a 311 call taker. Surveys ran from November 5, 2020 to December 19, 2025. I fetched the full dataset from the Socrata API on November 28, 2026. I computed every number in this file with analyze.py. I used no TD Bank data and no Netflix data.

## 1. Most callers were satisfied overall

Overall Satisfaction top-2-box, Strongly Agree plus Agree, was 80.87 percent. That is 23,303 of 28,816 responses. Strongly Agree alone was 55.93 percent, 16,116 responses. Agree was 24.94 percent, 7,187 responses. Neutral was 6.33 percent, 1,823 responses. Disagree was 3.65 percent, 1,052 responses. Strongly Disagree was 9.15 percent, 2,638 responses. Bottom-2-box was 12.81 percent, 3,690 responses.

## 2. Call takers scored highest on customer service, lowest on the answer

I compared top-2-box across the five questions. Agent - Customer Service was highest at 89.48 percent. Agent - Job Knowledge was 84.18 percent. Wait Time was 82.45 percent. Overall Satisfaction was 80.87 percent. Answer Satisfaction was lowest at 66.25 percent.

Answer Satisfaction is the weak spot. It was rated Disagree on 1,743 responses and Strongly Disagree on 3,615 responses. Together that is 5,358 responses, 18.59 percent of all rows. Neutral was 15.16 percent, 4,368 responses, also the highest Neutral share of any question. So about one in five callers did not feel the answer solved their problem, and about one in seven would not commit either way.

## 3. NPS was high, but it is driven by the top score

NPS was answered on 28,791 rows. 25 rows had no NPS. Mean NPS was 8.42. Median NPS was 10. The most common score was 10, given by 16,835 people, 58.47 percent of NPS answers. Promoters, 9 or 10, were 20,061 people, 69.68 percent. Passives, 7 or 8, were 4,001 people, 13.90 percent. Detractors, 6 or less, were 4,729 people, 16.43 percent. NPS score, promoters minus detractors, was 53.25.

NPS tracks overall satisfaction closely. Mean NPS was 9.63 for Strongly Agree, 8.43 for Agree, 6.02 for Neutral, 4.42 for Disagree, and 4.33 for Strongly Disagree. That is a real pattern in the data. It does not prove satisfaction causes NPS. Both are answers from the same person about the same call.

## 4. Satisfaction was flat across years and campaigns

Top-2-box by year was 80.49 percent in 2020, 79.23 percent in 2021, 81.25 percent in 2022, 80.34 percent in 2023, 82.11 percent in 2024, and 80.86 percent in 2025. Mean NPS by year was 8.19 in 2020 and 8.48 in 2025. The range is small. I found no big rise or fall over time.

Campaigns were similar. Campaign 4 was highest at 81.63 percent top-2-box. Campaign 3 was lowest at 79.75 percent. The Pilot campaign was the 2020 data, 1,025 responses, 80.49 percent top-2-box. Campaigns ran across multiple years, so campaign and year overlap. I do not treat them as separate time trends.

## 5. Spanish-language surveys scored higher than English-language surveys

English was the largest group, 23,208 responses, 80.54 percent of the data. Its top-2-box was 79.69 percent and its mean NPS was 8.32. Spanish was second, 4,110 responses, 14.26 percent. Its top-2-box was 86.45 percent and its mean NPS was 9.07. Spanish detractors were 8.77 percent, compared with 17.65 percent for English. Spanish promoters were 82.46 percent, compared with 67.71 percent for English.

I do not know why Spanish-language callers rated the service higher. The data has no field that explains it. It could be the call takers, the types of calls, or who chose to answer the survey. I report the gap. I do not claim a cause.

Smaller language groups are too small to read much into. Chinese Simplified had 488 responses, Chinese Traditional 442, Russian 387, Korean 97. Groups under 100 responses, like Haitian Creole with 25, Polish with 15, and Urdu with 4, should not be used for conclusions.

## 6. When one rating was low, overall satisfaction was usually low too

I checked what happened to Overall Satisfaction when each single question was rated low, Disagree or Strongly Disagree, versus high, Agree or Strongly Agree.

- Agent - Job Knowledge low, 2,201 responses: overall top-2-box was only 8.50 percent. When it was high, 24,256 responses: overall top-2-box was 92.14 percent.
- Agent - Customer Service low, 1,546 responses: overall top-2-box was 10.48 percent. When high, 25,784 responses: 88.68 percent.
- Wait Time low, 2,427 responses: overall top-2-box was 24.80 percent. When high, 23,759 responses: 90.05 percent.
- Answer Satisfaction low, 5,358 responses: overall top-2-box was 29.10 percent. When high, 19,090 responses: 96.16 percent.

These are associations, not proof of cause. A bad call can produce low scores on every question at once. But two things stand out. First, low job knowledge ratings almost never came with a satisfied customer overall. Second, low answer satisfaction was the most common problem, 5,358 responses, and only 29.10 percent of those callers were satisfied overall. If a team wanted one place to improve, the answer itself is the place to look.

## 7. Surveys were short

Median time from survey start to completion was 2.17 minutes. Mean was 4.49 minutes. 95.08 percent finished in under 10 minutes. This fits a short survey after a call.

## 8. What I could not measure

The dataset has no borough field and no complaint type field, so I could not compare satisfaction by borough or by complaint type. Channel has only one value, NYC311 Call Center, and Survey Type has only one value, so I could not compare channels or survey types either. The data has no free text, no transcripts, and no record of what the caller asked or what the agent said. I cannot do conversation analysis on this dataset. I cannot tell which complaint types drive low answer satisfaction.

## 9. Data quirks I found

The scale uses Neutral instead of Neither Agree nor Disagree, and Neither Agree nor Disagree has zero rows in every question. One response has "Agree+I1030" for Agent - Customer Service. One response has "SATISFACTORIO" for Agent - Job Knowledge. One response is missing Agent - Job Knowledge. NPS is missing on 25 rows. These are tiny counts next to 28,816 rows, so they do not change the headline numbers. I kept them in the counts rather than deleting them.

## 10. What this means for customer service work

Three things are clear from this data. First, call takers themselves score well. Agent customer service at 89.48 percent top-2-box is strong. Second, the answer is the weak link. Answer satisfaction at 66.25 percent is far below the other questions, and it is the most common low rating. Third, overall satisfaction has been flat near 80 percent for five years, so the problem is steady, not new. A team that wants a higher score should look at whether answers actually resolve the problem, not at how polite the call taker was.

## Limitations

This is 311 satisfaction data, not Netflix customer conversations. It measures how callers rated 311 call takers. Surveys were sent during campaigns that ran sporadically, so respondents are people who chose to answer, not a random sample of all callers. The data covers 2020 to 2025 and may not match current performance. I did not build an LLM agent. I did not build a RAG system. Nothing here was deployed. I used only public data. No customer names or personal data were in the dataset.
