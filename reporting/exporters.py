import json
import csv
import pandas as pd
from pathlib import Path
from typing import Dict, Any, List


class MultiFormatExporter:
    def __init__(self, output_dir: str = "exports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_all(
        self,
        overall_summary: Dict[str, Any],
        field_batch_metrics: Dict[str, Dict[str, Any]],
        doc_level_results: List[Dict[str, Any]]
    ):
        full_report = {
            "overall_summary": overall_summary,
            "field_level_batch_metrics": field_batch_metrics,
            "document_details": doc_level_results
        }

        # 1. Export JSON
        json_path = self.output_dir / "evaluation_report.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(full_report, f, indent=2)

        # 2. Export Field Metrics CSV
        csv_path = self.output_dir / "field_metrics_report.csv"
        field_rows = []
        for field, metrics in field_batch_metrics.items():
            row = {"field_name": field}
            row.update(metrics)
            field_rows.append(row)

        if field_rows:
            df_fields = pd.DataFrame(field_rows)
            df_fields.to_csv(csv_path, index=False)

        # 3. Export Excel (Multi-Tab)
        excel_path = self.output_dir / "evaluation_report.xlsx"
        with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
            # Tab 1: Overall Summary
            df_summary = pd.DataFrame([overall_summary])
            df_summary.to_excel(writer, sheet_name="Overall Summary", index=False)

            # Tab 2: Field-Wise Metrics
            if field_rows:
                df_fields.to_excel(writer, sheet_name="Field-Wise Metrics", index=False)

            # Tab 3: Detailed Document Field Results
            doc_rows = []
            for doc in doc_level_results:
                doc_id = doc.get("document_id", "unknown")
                for field_name, f_res in doc.get("field_results", {}).items():
                    doc_rows.append({
                        "document_id": doc_id,
                        "field_name": field_name,
                        "ground_truth": f_res.get("gt"),
                        "extracted": f_res.get("extracted"),
                        "score": f_res.get("score"),
                        "status": f_res.get("status"),
                        "outcome": f_res.get("outcome")
                    })
            if doc_rows:
                pd.DataFrame(doc_rows).to_excel(writer, sheet_name="Document Field Details", index=False)

        # 4. Export Markdown Summary
        md_path = self.output_dir / "evaluation_report.md"
        with open(md_path, "w", encoding="utf-8") as f:
            f.write("# Invoice Field Extraction Evaluation Summary\n\n")
            f.write("## Overall System Performance\n\n")
            f.write(f"- **Overall Accuracy**: {overall_summary.get('overall_accuracy', 0):.2%}\n")
            f.write(f"- **Average Precision**: {overall_summary.get('avg_precision', 0):.4f}\n")
            f.write(f"- **Average Recall**: {overall_summary.get('avg_recall', 0):.4f}\n")
            f.write(f"- **Average F1-Score**: {overall_summary.get('avg_f1_score', 0):.4f}\n\n")

            f.write("## Field-Wise Metrics Breakdown\n\n")
            f.write("| Field Name | Total | TP | FP | FN | Accuracy | Precision | Recall | F1-Score | Avg Similarity |\n")
            f.write("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |\n")
            for field, m in field_batch_metrics.items():
                f.write(
                    f"| `{field}` | {m['total_samples']} | {m['TP']} | {m['FP']} | {m['FN']} | "
                    f"{m['accuracy']:.2%} | {m['precision']:.4f} | {m['recall']:.4f} | {m['f1_score']:.4f} | "
                    f"{m['avg_similarity_score']:.4f} |\n"
                )