from __future__ import annotations

from typing import Any, Dict

from ontology_core import Action


class DetectTransactionAnomaly(Action):
    """根据交易金额简单计算异常分数。"""

    def __init__(self, max_amount: float = 10000.0, threshold: float = 0.7) -> None:
        self.max_amount = float(max_amount)
        self.threshold = float(threshold)

    @classmethod
    def from_config(cls, cfg: Dict[str, Any]) -> "DetectTransactionAnomaly":
        args = cfg.get("args", {})
        return cls(
            max_amount=float(args.get("max_amount", 10000.0)),
            threshold=float(args.get("threshold", 0.7)),
        )

    def validate_input(self, data: Dict[str, Any]) -> None:
        if "transaction_id" not in data:
            raise ValueError("missing transaction_id")

    def execute(self, context: Dict[str, Any]) -> Any:
        semantic = context["semantic"]
        tid = context["transaction_id"]
        node = semantic.get_node(tid)
        if not node:
            raise KeyError(tid)
        amount = float(node.attributes.get("amount", 0.0))
        score = min(1.0, amount / self.max_amount)
        node.set_attribute("anomaly_score", score)
        return {"anomaly_score": score, "over_threshold": score >= self.threshold}

    def validate_output(self, result: Any) -> None:
        if not isinstance(result, dict) or "anomaly_score" not in result:
            raise ValueError("invalid output")