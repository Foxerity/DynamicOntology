from __future__ import annotations

from typing import Any, Dict

from ontology_core import Rule


class TransactionAnomalyRule(Rule):
    """判定交易异常分数是否高于阈值。"""

    def __init__(self, min_score: float = 0.7) -> None:
        self.min_score = float(min_score)

    @classmethod
    def from_config(cls, cfg: Dict[str, Any]) -> "TransactionAnomalyRule":
        args = cfg.get("args", {})
        return cls(min_score=float(args.get("min_score", 0.7)))

    def evaluate(self, context: Dict[str, Any]) -> bool:
        semantic = context["semantic"]
        tid = context.get("transaction_id")
        if not tid:
            return False
        node = semantic.get_node(tid)
        score = node.attributes.get("anomaly_score") if node else None
        if score is None and node:
            amount = float(node.attributes.get("amount", 0.0))
            score = min(1.0, amount / 10000.0)
        return bool(score is not None and float(score) >= self.min_score)

    def trigger(self, schedule, context: Dict[str, Any]) -> None:
        pass