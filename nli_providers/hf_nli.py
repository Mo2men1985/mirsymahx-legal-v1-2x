
# Optional HuggingFace NLI provider. If transformers is unavailable, returns neutral.
from typing import Tuple
def predict_entailment(claim: str, passage: str) -> Tuple[str, float]:
    try:
        from transformers import pipeline  # type: ignore
        cls = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
        hyp = f"This statement is supported by: {passage}"
        out = cls(claim, candidate_labels=["entail", "contradict", "neutral"], multi_label=False)
        labels = out["labels"]; scores = out["scores"]
        # Map highest label; ensure tuple(label, score)
        return labels[0], float(scores[0])
    except Exception:
        return "neutral", 0.5
