# NYC 311 Customer Service Analytics
Independent portfolio project by Mir Fuad, using public NYC 311 service-request data, June 1 to August 31, 2026, 1,006,899 requests.
## Projects
- forecasting: Weekly demand forecasting. Trimmed 4-week moving average, average MAE 1,445 versus naive 1,725, 16.3 percent improvement across four rolling-origin splits.
- llm-classification: LLM complaint-descriptor classification. ChatGPT GPT-6.2, 55 of 62 correct, accuracy 0.887, macro F1 0.883. TF-IDF baseline 0.626 accuracy, 0.491 macro F1, evaluated separately, not a direct apples-to-apples comparison.
- simulation: Service-request driver analytics and forecasting simulation. Top drivers, forecast variance, workload scenarios at assumed 5, 8, and 10 minute AHT, and GenAI deflection scenarios labeled as scenarios only.
## Limitations
Public 311 data only, 13 complete weeks, no seasonality, short public labels not customer conversations, AHT and deflection percents are assumptions, nothing deployed, no LLM agent or RAG built, no TD Bank customer data used.
