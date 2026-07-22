# This file contains information about errors that are encountered during develpment

## First run
- All code files updated, env variables added
- Observability not implemented

### Error
- On executing, i have got the below error **DeepEval model error**, **OpenTelemetry connection to host machine error**

```error
(.venv) PS C:\Nexsoverse\Project-Auomated_Upload_Extract_Download\nexsora_eval_framework> python main.py --config config.yaml
2026-07-22 12:57:13 [INFO] nexsora_eval: Starting Nexsora RAG Evaluation Pipeline...
2026-07-22 12:57:13 [INFO] nexsora_eval: Scanning directories and matching documents...
2026-07-22 12:57:13 [INFO] nexsora_eval: Found 5 document pairs to evaluate.
Both GOOGLE_API_KEY and GEMINI_API_KEY are set. Using GOOGLE_API_KEY.
Traceback (most recent call last):
  File "C:\Nexsoverse\Project-Auomated_Upload_Extract_Download\nexsora_eval_framework\main.py", line 124, in <module>
    main()
  File "C:\Nexsoverse\Project-Auomated_Upload_Extract_Download\nexsora_eval_framework\main.py", line 71, in main
    deepeval_engine = DeepEvalEngine(llm_model=llm) if settings.evaluation.frameworks.enable_deepeval else None
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Nexsoverse\Project-Auomated_Upload_Extract_Download\nexsora_eval_framework\evaluators\deepeval_engine.py", line 12, in __init__
    self.correctness_metric = GEval(
                              ^^^^^^
  File "C:\Nexsoverse\Project-Auomated_Upload_Extract_Download\nexsora_eval_framework\.venv\Lib\site-packages\deepeval\metrics\g_eval\g_eval.py", line 73, in __init__
    self.model, self.using_native_model = initialize_model(model)
                                          ^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Nexsoverse\Project-Auomated_Upload_Extract_Download\nexsora_eval_framework\.venv\Lib\site-packages\deepeval\metrics\utils.py", line 701, in initialize_model
    raise TypeError(
TypeError: Unsupported type for model: <class 'langchain_google_genai.chat_models.ChatGoogleGenerativeAI'>. Expected None, str, DeepEvalBaseLLM, GPTModel, AzureOpenAIModel, LiteLLMModel, OllamaModel, LocalModel.
Transient error StatusCode.UNAVAILABLE encountered while exporting traces to localhost:4317, retrying in 1.13s. Error details: failed to connect to all addresses; last error: UNAVAILABLE: ipv4:127.0.0.1:4317: WSAGetOverlappedResult: Connection refused (No connection could be made because the target machine actively refused it.
 -- 10061)
Failed to export traces to localhost:4317, error code: StatusCode.UNAVAILABLE, error details: failed to connect to all addresses; last error: UNAVAILABLE: ipv4:127.0.0.1:4317: WSAGetOverlappedResult: Connection refused (No connection could be made because the target machine actively refused it.
 -- 10061)
(.venv) PS C:\Nexsoverse\Project-Auomated_Upload_Extract_Download\nexsora_eval_framework> 

```

### Successful run
- After updating llmfactory file and disabling Otel, please find the logs for the first successful evaluation pipeline run

```result
(.venv) PS C:\Nexsoverse\Project-Auomated_Upload_Extract_Download\nexsora_eval_framework> python main.py --config config.yaml                                                                                                           
2026-07-22 13:09:23 [INFO] nexsora_eval: Starting Nexsora RAG Evaluation Pipeline...                                
2026-07-22 13:09:23 [INFO] nexsora_eval: Scanning directories and matching documents...
2026-07-22 13:09:23 [INFO] nexsora_eval: Found 5 document pairs to evaluate.
Both GOOGLE_API_KEY and GEMINI_API_KEY are set. Using GOOGLE_API_KEY.
2026-07-22 13:09:23 [INFO] nexsora_eval: Evaluating GT: img20260103_17233112.json <==> Extracted: img20260103_17233112.json
2026-07-22 13:10:19 [INFO] nexsora_eval: Evaluating GT: img20260506_09542473.json <==> Extracted: img20260506_09542473.json
2026-07-22 13:10:32 [INFO] nexsora_eval: Evaluating GT: img20260508_12144610.json <==> Extracted: img20260508_12144610.json
2026-07-22 13:10:41 [INFO] nexsora_eval: Evaluating GT: img20260508_12195287.json <==> Extracted: img20260508_12195287.json
2026-07-22 13:11:05 [INFO] nexsora_eval: Evaluating GT: img20260508_12215625.json <==> Extracted: img20260508_12215625.json
2026-07-22 13:11:21 [INFO] nexsora_eval: Exporting evaluation results...
2026-07-22 13:11:21 [INFO] nexsora_eval: Report exported to JSON: ./exports\evaluation_report.json
2026-07-22 13:11:21 [INFO] nexsora_eval: Report exported to CSV: ./exports\evaluation_report.csv
2026-07-22 13:11:24 [INFO] nexsora_eval: Report exported to Excel: ./exports\evaluation_report.xlsx
2026-07-22 13:11:24 [INFO] nexsora_eval: Report exported to Markdown: ./exports\evaluation_report.md
2026-07-22 13:11:24 [INFO] nexsora_eval: Pipeline execution completed successfully!
```
---

## Second Run - Added graffana and prometheus
- The second run successfully ran the complete extraction pipeline
- Spun up graffana and prometheus container locally
- Added prometheus and graffana dashboard to local repo
- Don't know what to do with graffana and prometheus dashboard
- Need to visually present the evaluation scores

```result
(.venv) PS C:\Nexsoverse\Project-Auomated_Upload_Extract_Download\nexsora_eval_framework> python main.py --config config.yaml
2026-07-22 15:42:04 [INFO] nexsora_eval: Starting Nexsora RAG Evaluation Pipeline...
2026-07-22 15:42:04 [INFO] nexsora_eval: Scanning directories and matching documents...
2026-07-22 15:42:04 [INFO] nexsora_eval: Found 5 document pairs to evaluate.
Both GOOGLE_API_KEY and GEMINI_API_KEY are set. Using GOOGLE_API_KEY.
2026-07-22 15:42:04 [INFO] nexsora_eval: Evaluating GT: img20260103_17233112.json <==> Extracted: img20260103_17233112.json
2026-07-22 15:42:56 [INFO] nexsora_eval: Evaluating GT: img20260506_09542473.json <==> Extracted: img20260506_09542473.json
2026-07-22 15:43:07 [INFO] nexsora_eval: Evaluating GT: img20260508_12144610.json <==> Extracted: img20260508_12144610.json
2026-07-22 15:43:19 [INFO] nexsora_eval: Evaluating GT: img20260508_12195287.json <==> Extracted: img20260508_12195287.json
2026-07-22 15:43:42 [INFO] nexsora_eval: Evaluating GT: img20260508_12215625.json <==> Extracted: img20260508_12215625.json
2026-07-22 15:43:52 [INFO] nexsora_eval: Exporting evaluation results...
2026-07-22 15:43:52 [INFO] nexsora_eval: Report exported to JSON: ./exports\evaluation_report.json
2026-07-22 15:43:52 [INFO] nexsora_eval: Report exported to CSV: ./exports\evaluation_report.csv
2026-07-22 15:43:53 [INFO] nexsora_eval: Report exported to Excel: ./exports\evaluation_report.xlsx
2026-07-22 15:43:53 [INFO] nexsora_eval: Report exported to Markdown: ./exports\evaluation_report.md
2026-07-22 15:43:53 [INFO] nexsora_eval: Pipeline execution completed successfully!
```
---
**Note: Second Run - Added graffana and prometheus<br> Commit Mesage: Added Graffana and Prometheus Dashboards<br>- Need to visually present the evaluation metrices**