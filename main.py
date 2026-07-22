import argparse
import json
import sys
import time
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file immediately
load_dotenv()

from config.settings import Settings
from core.logger import setup_logger
from core.telemetry import TelemetryManager
from core.ingestion import DocumentMatcher
from adapters.llm_factory import LLMFactory
from evaluators.deterministic import DeterministicEvaluator
from evaluators.deepeval_engine import DeepEvalEngine
from evaluators.ragas_engine import RagasEngine
from reporting.exporters import ReportExporter

def main():
    parser = argparse.ArgumentParser(description="Nexsora Production RAG Evaluation Pipeline")
    parser.add_argument("--config", default="config.yaml", help="Path to config.yaml file")
    args = parser.parse_args()

    # Load Settings
    settings = Settings.load_from_yaml(args.config)

    # Initialize Logger
    logger = setup_logger(
        name="nexsora_eval",
        log_level=settings.logging.level,
        log_file=settings.logging.log_file_path if settings.logging.log_to_file else None
    )

    logger.info("Starting Nexsora RAG Evaluation Pipeline...")

    # Initialize Telemetry
    telemetry = TelemetryManager(
        service_name=settings.telemetry.service_name,
        endpoint=settings.telemetry.otel_exporter_endpoint,
        enabled=settings.telemetry.enabled
    )
    tracer = telemetry.get_tracer()

    with tracer.start_as_current_span("eval_pipeline_run"):
        # Document Matching
        logger.info("Scanning directories and matching documents...")
        matcher = DocumentMatcher(
            ground_truth_dir=settings.paths.ground_truth_dir,
            extracted_data_dir=settings.paths.extracted_data_dir,
            logger=logger
        )
        matched_pairs = matcher.get_matched_pairs()

        if not matched_pairs:
            logger.error("No matching document pairs found! Please check data paths.")
            sys.exit(1)

        logger.info(f"Found {len(matched_pairs)} document pairs to evaluate.")

        # Initialize LLM Wrapper (Gemini / LangChain)
        llm = LLMFactory.create_llm(
            provider=settings.llm.provider,
            model_name=settings.llm.model_name,
            temperature=settings.llm.temperature,
            api_key_env_var=settings.llm.api_key_env_var
        )

        # Initialize Evaluators
        deterministic_eval = DeterministicEvaluator()
        deepeval_engine = DeepEvalEngine(llm_model=llm) if settings.evaluation.frameworks.enable_deepeval else None
        ragas_engine = RagasEngine(llm_model=llm) if settings.evaluation.frameworks.enable_ragas else None

        evaluation_results = []

        # =========================================================================
        # EVALUATION LOOP (Iterates over every matched GT <-> Extracted document pair)
        # =========================================================================
        for gt_path, ext_path in matched_pairs:
            logger.info(f"Evaluating GT: {gt_path.name} <==> Extracted: {ext_path.name}")
            start_time = time.time()

            # OpenTelemetry Tracing Span for individual document evaluation
            with tracer.start_as_current_span("evaluate_document") as span:
                span.set_attribute("document.gt_file", gt_path.name)
                span.set_attribute("document.ext_file", ext_path.name)

                try:
                    with open(gt_path, "r", encoding="utf-8") as f:
                        gt_data = json.load(f)
                    with open(ext_path, "r", encoding="utf-8") as f:
                        ext_data = json.load(f)
                except Exception as e:
                    logger.error(f"Error reading JSON files ({gt_path.name}, {ext_path.name}): {str(e)}")
                    span.record_exception(e)
                    span.set_status(trace.StatusCode.ERROR, str(e))
                    continue

                # 1. Deterministic Metrics
                det_results = (
                    deterministic_eval.evaluate(gt_data, ext_data)
                    if settings.evaluation.frameworks.enable_deterministic
                    else {}
                )

                # 2. DeepEval Metrics
                deepeval_results = (
                    deepeval_engine.evaluate(gt_data, ext_data)
                    if deepeval_engine
                    else {}
                )

                # 3. Ragas Metrics
                ragas_results = (
                    ragas_engine.evaluate(gt_data, ext_data)
                    if ragas_engine
                    else {}
                )

                duration = time.time() - start_time
                deepeval_score = deepeval_results.get("deepeval_correctness_score", 0.0)

                # Log metrics to OpenTelemetry if active
                # if telemetry.enabled:
                #     if hasattr(telemetry, "record_document_metrics"):
                #         telemetry.record_document_metrics(
                #             doc_name=ext_path.name,
                #             duration=duration,
                #             det_metrics=det_results,
                #             deepeval_score=deepeval_score
                #         )
                #     else:
                #         telemetry.eval_counter.add(1, {"status": "success"})
                #         telemetry.eval_duration.record(duration)

                # Replace the old telemetry logging block in main.py with this:
                if telemetry.enabled:
                    duration = time.time() - start_time
                    deepeval_score = deepeval_results.get("deepeval_correctness_score", 0.0)

                    # Call record_document_metrics to emit precision, recall, and correctness scores
                    telemetry.record_document_metrics(
                        doc_name=ext_path.name,
                        duration=duration,
                        det_metrics=det_results,
                        deepeval_score=deepeval_score
                    )
                else:
                    telemetry.eval_counter.add(1, {"status": "success"})
                    telemetry.eval_duration.record(duration)
                    
                # Set span attributes for tracing analysis
                span.set_attribute("eval.precision", det_results.get("field_precision", 0.0))
                span.set_attribute("eval.recall", det_results.get("field_recall", 0.0))
                span.set_attribute("eval.deepeval_score", deepeval_score)

                result_entry = {
                    "gt_file": gt_path.name,
                    "ext_file": ext_path.name,
                    "execution_time_seconds": round(duration, 4),
                    "deterministic": det_results,
                    "deepeval": deepeval_results,
                    "ragas": ragas_results
                }
                evaluation_results.append(result_entry)

        # Export Multi-Format Reports
        logger.info("Exporting evaluation results...")
        exporter = ReportExporter(output_dir=settings.paths.output_dir, logger=logger)
        exporter.export_all(evaluation_results, settings.reporting.formats)

        logger.info("Pipeline execution completed successfully!")

        # Force flush metrics to OpenTelemetry Collector
        if telemetry.enabled:
            logger.info("Flushing OpenTelemetry metrics buffer...")
            telemetry.shutdown()

        logger.info("Pipeline execution completed successfully!")        

if __name__ == "__main__":
    main()