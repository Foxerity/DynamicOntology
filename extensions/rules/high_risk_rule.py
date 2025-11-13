from __future__ import annotations

from typing import Any, Dict

from ontology_core import Rule


class HighRiskRule(Rule):
    """判定风险是否高于阈值。"""

    def __init__(self, min_risk: float = 0.7) -> None:
        self.min_risk = float(min_risk)

    @classmethod
    def from_config(cls, cfg: Dict[str, Any]) -> "HighRiskRule":
        args = cfg.get("args", {})
        return cls(min_risk=float(args.get("min_risk", 0.7)))

    def evaluate(self, context: Dict[str, Any]) -> bool:
        risk = context.get("risk")
        if risk is None:
            node = context["semantic"].get_node(context.get("node_id"))
            risk = node.attributes.get("risk") if node else None
        return bool(risk is not None and float(risk) >= self.min_risk)

    def trigger(self, schedule, context: Dict[str, Any]) -> None:
        pass

