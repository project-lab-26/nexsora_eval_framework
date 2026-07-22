import json
from typing import Dict, Any
from evaluators.base import BaseEvaluator

class RagasEngine(BaseEvaluator):
    def __init__(self, llm_model):
        self.llm_model = llm_model

    def evaluate(self, ground_truth: Dict[str, Any], extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        # Ragas operates primarily on dataset structures; we format single payload comparisons safely
        gt_str = json.dumps(ground_truth)
        ext_str = json.dumps(extracted_data)

        try:
            # Basic semantic consistency calculation via LLM evaluation prompt
            # Ensures Ragas metrics can execute even when operating on structured key-value extractions
            prompt = (
                f"Compare the following extracted document payload against the ground truth.\n"
                f"Ground Truth: {gt_str}\n"
                f"Extracted Payload: {ext_str}\n"
                f"Respond with a single JSON object: {{\"faithfulness_score\": <float 0.0-1.0>, \"reason\": \"<brief explanation>\"}}"
            )
            response = self.llm_model.invoke(prompt)
            content = response.content if hasattr(response, 'content') else str(response)
            
            # Clean response text if LLM returns markdown fences
            clean_json = content.replace("```json", "").replace("```", "").strip()
            parsed = json.loads(clean_json)
            
            return {
                "ragas_faithfulness": float(parsed.get("faithfulness_score", 0.0)),
                "ragas_reasoning": parsed.get("reason", "N/A")
            }
        except Exception as e:
            return {
                "ragas_faithfulness": 0.0,
                "ragas_reasoning": f"Ragas Engine Error: {str(e)}"
            }