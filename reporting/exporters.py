import json
import os
from typing import Dict, Any, List
import pandas as pd

class ReportExporter:
    def __init__(self, output_dir: str, logger=None):
        self.output_dir = output_dir
        self.logger = logger
        os.makedirs(self.output_dir, exist_ok=True)

    def export_all(self, results: List[Dict[str, Any]], requested_formats: List[str]):
        if "json" in requested_formats:
            self.export_json(results)
        if "csv" in requested_formats:
            self.export_csv(results)
        if "excel" in requested_formats:
            self.export_excel(results)
        if "markdown" in requested_formats:
            self.export_markdown(results)

    def export_json(self, results: List[Dict[str, Any]]):
        path = os.path.join(self.output_dir, "evaluation_report.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
        if self.logger:
            self.logger.info(f"Report exported to JSON: {path}")

    def export_csv(self, results: List[Dict[str, Any]]):
        flat_results = []
        for item in results:
            flat_results.append({
                "ground_truth_file": item.get("gt_file"),
                "extracted_file": item.get("ext_file"),
                "precision": item.get("deterministic", {}).get("field_precision"),
                "recall": item.get("deterministic", {}).get("field_recall"),
                "exact_match_ratio": item.get("deterministic", {}).get("exact_match_ratio"),
                "avg_string_similarity": item.get("deterministic", {}).get("average_string_similarity"),
                "deepeval_correctness": item.get("deepeval", {}).get("deepeval_correctness_score"),
                "ragas_faithfulness": item.get("ragas", {}).get("ragas_faithfulness"),
            })
        df = pd.DataFrame(flat_results)
        path = os.path.join(self.output_dir, "evaluation_report.csv")
        df.to_csv(path, index=False)
        if self.logger:
            self.logger.info(f"Report exported to CSV: {path}")

    def export_excel(self, results: List[Dict[str, Any]]):
        path = os.path.join(self.output_dir, "evaluation_report.xlsx")
        with pd.ExcelWriter(path, engine="openpyxl") as writer:
            # Summary Sheet
            summary_data = []
            for item in results:
                summary_data.append({
                    "GT File": item.get("gt_file"),
                    "Extracted File": item.get("ext_file"),
                    "Precision": item.get("deterministic", {}).get("field_precision"),
                    "Recall": item.get("deterministic", {}).get("field_recall"),
                    "Exact Match Ratio": item.get("deterministic", {}).get("exact_match_ratio"),
                    "DeepEval Score": item.get("deepeval", {}).get("deepeval_correctness_score"),
                    "Ragas Faithfulness": item.get("ragas", {}).get("ragas_faithfulness")
                })
            pd.DataFrame(summary_data).to_excel(writer, sheet_name="Summary", index=False)

            # Field Level Breakdown Sheet
            field_data = []
            for item in results:
                breakdown = item.get("deterministic", {}).get("field_breakdown", {})
                for field, details in breakdown.items():
                    field_data.append({
                        "GT File": item.get("gt_file"),
                        "Field Path": field,
                        "Ground Truth": str(details.get("ground_truth")),
                        "Extracted": str(details.get("extracted")),
                        "Exact Match": details.get("exact_match"),
                        "Similarity": details.get("similarity_score")
                    })
            if field_data:
                pd.DataFrame(field_data).to_excel(writer, sheet_name="Field Breakdown", index=False)

        if self.logger:
            self.logger.info(f"Report exported to Excel: {path}")

    def export_markdown(self, results: List[Dict[str, Any]]):
        path = os.path.join(self.output_dir, "evaluation_report.md")
        lines = [
            "# Nexsora RAG Pipeline Evaluation Summary\n",
            "| GT File | Extracted File | Precision | Recall | DeepEval Score | Ragas Faithfulness |",
            "| :--- | :--- | :--- | :--- | :--- | :--- |"
        ]
        for item in results:
            lines.append(
                f"| `{item.get('gt_file')}` | `{item.get('ext_file')}` | "
                f"{item.get('deterministic', {}).get('field_precision', 0):.2f} | "
                f"{item.get('deterministic', {}).get('field_recall', 0):.2f} | "
                f"{item.get('deepeval', {}).get('deepeval_correctness_score', 0):.2f} | "
                f"{item.get('ragas', {}).get('ragas_faithfulness', 0):.2f} |"
            )

        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        if self.logger:
            self.logger.info(f"Report exported to Markdown: {path}")