import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union
from rapidfuzz import fuzz


class FieldEvaluator:
    """
    Field-wise evaluation engine that handles dynamic typing, exact/fuzzy matching,
    numeric tolerances, date normalizations, and computes TP/FP/FN classification
    metrics alongside similarity scores for individual fields.
    """

    def __init__(self, numeric_tolerance: float = 0.01, fuzzy_threshold: float = 0.85):
        self.numeric_tolerance = numeric_tolerance
        self.fuzzy_threshold = fuzzy_threshold

    def normalize_date(self, val: Any) -> Optional[str]:
        if not val or not isinstance(val, str):
            return None
        date_formats = [
            "%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d",
            "%d %b %Y", "%d %B %Y", "%b %d, %Y", "%B %d, %Y"
        ]
        val_str = val.strip()
        for fmt in date_formats:
            try:
                return datetime.strptime(val_str, fmt).strftime("%Y-%m-%d")
            except ValueError:
                continue
        return val_str

    def evaluate_numeric(self, gt_val: Union[int, float], pred_val: Union[int, float]) -> Tuple[float, bool]:
        try:
            gt_num = float(gt_val)
            pred_num = float(pred_val)
        except (ValueError, TypeError):
            return 0.0, False

        if gt_num == 0:
            match = abs(pred_num) <= self.numeric_tolerance
            return 1.0 if match else 0.0, match

        rel_error = abs(gt_num - pred_num) / abs(gt_num)
        is_pass = rel_error <= self.numeric_tolerance
        score = max(0.0, 1.0 - rel_error)
        return round(score, 4), is_pass

    def evaluate_text(self, gt_val: str, pred_val: str) -> Tuple[float, bool]:
        gt_str = str(gt_val).strip().lower()
        pred_str = str(pred_val).strip().lower()

        if gt_str == pred_str:
            return 1.0, True

        similarity = fuzz.ratio(gt_str, pred_str) / 100.0
        is_pass = similarity >= self.fuzzy_threshold
        return round(similarity, 4), is_pass

    def evaluate_field(self, field_name: str, gt_val: Any, pred_val: Any) -> Dict[str, Any]:
        """
        Evaluates a single field value against ground truth.
        """
        # Case 1: Ground Truth is missing/null
        if gt_val is None or gt_val == "":
            if pred_val is None or pred_val == "":
                return {
                    "field_name": field_name,
                    "gt": gt_val,
                    "extracted": pred_val,
                    "score": 1.0,
                    "status": "PASS (TN)",
                    "outcome": "TN"
                }
            else:
                return {
                    "field_name": field_name,
                    "gt": gt_val,
                    "extracted": pred_val,
                    "score": 0.0,
                    "status": "HALLUCINATED (FP)",
                    "outcome": "FP"
                }

        # Case 2: Ground Truth exists, but Extracted is missing/null
        if pred_val is None or pred_val == "":
            return {
                "field_name": field_name,
                "gt": gt_val,
                "extracted": pred_val,
                "score": 0.0,
                "status": "MISSING (FN)",
                "outcome": "FN"
            }

        # Case 3: Both GT and Extracted exist
        # Check if field is Numeric
        if isinstance(gt_val, (int, float)) or (isinstance(gt_val, str) and gt_val.replace('.', '', 1).isdigit()):
            score, is_pass = self.evaluate_numeric(gt_val, pred_val)
            outcome = "TP" if is_pass else "FP"
            status = "PASS" if is_pass else "FAIL"
            return {
                "field_name": field_name,
                "gt": gt_val,
                "extracted": pred_val,
                "score": score,
                "status": status,
                "outcome": outcome
            }

        # Check if field is Date
        if "date" in field_name.lower():
            norm_gt = self.normalize_date(str(gt_val))
            norm_pred = self.normalize_date(str(pred_val))
            is_pass = (norm_gt == norm_pred)
            score = 1.0 if is_pass else 0.0
            outcome = "TP" if is_pass else "FP"
            status = "PASS" if is_pass else "FAIL"
            return {
                "field_name": field_name,
                "gt": gt_val,
                "extracted": pred_val,
                "score": score,
                "status": status,
                "outcome": outcome
            }

        # Default: Text / Free-form / String
        score, is_pass = self.evaluate_text(str(gt_val), str(pred_val))
        outcome = "TP" if is_pass else "FP"
        status = "PASS" if is_pass else "FAIL"
        return {
            "field_name": field_name,
            "gt": gt_val,
            "extracted": pred_val,
            "score": score,
            "status": status,
            "outcome": outcome
        }

    def compute_batch_field_metrics(self, all_document_evaluations: List[Dict[str, Dict[str, Any]]]) -> Dict[str, Dict[str, Any]]:
        """
        Aggregates field evaluations across a batch of documents and calculates:
        TP, FP, FN, TN, Accuracy, Precision, Recall, and F1-Score per field.
        """
        field_stats = {}

        for doc_eval in all_document_evaluations:
            for field_name, field_res in doc_eval.items():
                if field_name not in field_stats:
                    field_stats[field_name] = {
                        "TP": 0, "FP": 0, "FN": 0, "TN": 0,
                        "scores": [], "total_samples": 0
                    }
                
                outcome = field_res["outcome"]
                field_stats[field_name][outcome] += 1
                field_stats[field_name]["scores"].append(field_res["score"])
                field_stats[field_name]["total_samples"] += 1

        summary = {}
        for field_name, stats in field_stats.items():
            tp = stats["TP"]
            fp = stats["FP"]
            fn = stats["FN"]
            tn = stats["TN"]
            total = stats["total_samples"]

            accuracy = (tp + tn) / total if total > 0 else 0.0
            precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
            avg_score = sum(stats["scores"]) / len(stats["scores"]) if stats["scores"] else 0.0

            summary[field_name] = {
                "total_samples": total,
                "TP": tp,
                "FP": fp,
                "FN": fn,
                "TN": tn,
                "accuracy": round(accuracy, 4),
                "precision": round(precision, 4),
                "recall": round(recall, 4),
                "f1_score": round(f1, 4),
                "avg_similarity_score": round(avg_score, 4)
            }

        return summary