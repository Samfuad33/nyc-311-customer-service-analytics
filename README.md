# NYC 311 Service-Request Analytics & Forecasting
Independent analytics portfolio using public NYC 311 service-request data as proxies for demand and contact-driver analysis. Not customer-service conversation or contact-center data.

Independent portfolio project by Mir Fuad, using public NYC 311 service-request data, June 1 to August 31, 2026, 1,006,899 requests.
## Projects
- forecasting: Weekly demand forecasting. Trimmed 4-week moving average, average MAE 1,445 versus naive 1,725, 16.3 percent improvement across four rolling-origin splits.
- Event overlay: Flagged holiday/event weeks tested; both overlay variants were worse than the trimmed moving average baseline (MAE 1,795.6 and 1,633.0 vs 1,444.5), baseline kept.
- llm-classification: LLM complaint-descriptor classification. ChatGPT GPT-6.2, 55 of 62 correct, accuracy 0.887, macro F1 0.883. TF-IDF baseline 0.626 accuracy, 0.491 macro F1, evaluated separately, not a direct apples-to-apples comparison.
- simulation: Service-request driver analytics and forecasting simulation. Top drivers, forecast variance, workload scenarios at assumed 5, 8, and 10 minute AHT, and GenAI deflection scenarios labeled as scenarios only.
- customer-satisfaction: Customer Satisfaction Survey Analysis. 28,816 public NYC 311 survey responses. Overall satisfaction top-two-box 80.87%, Answer Satisfaction lowest at 66.25%, NPS 53.25.
## Limitations
Public 311 data only, 13 complete weeks, no seasonality, short public labels not customer conversations, AHT and deflection percents are assumptions, nothing deployed, no LLM agent or RAG built, no TD Bank customer data used.

## Project files
- **Forecasting:** [FINDINGS_V3.md](forecasting/FINDINGS_V3.md), [forecast_v3.py](forecasting/forecast_v3.py), [README_V3.md](forecasting/README_V3.md), [event_overlay.py](forecasting/event_overlay.py), [EVENT_OVERLAY_FINDINGS.md](forecasting/EVENT_OVERLAY_FINDINGS.md), [event_overlay.csv](forecasting/event_overlay.csv)
- **Simulation:** [FINDINGS.md](simulation/FINDINGS.md), [simulation.py](simulation/simulation.py), [README.md](simulation/README.md)
- **LLM classification:** [FINDINGS.md](llm-classification/FINDINGS.md), [classify.py](llm-classification/classify.py), [llm_results.csv](llm-classification/llm_results.csv)
- **Customer satisfaction:** [FINDINGS.md](customer-satisfaction/FINDINGS.md), [analyze.py](customer-satisfaction/analyze.py), [README.md](customer-satisfaction/README.md)
