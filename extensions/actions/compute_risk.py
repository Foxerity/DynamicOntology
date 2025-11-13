from __future__ import annotations

from typing import Any, Dict

from ontology_core import Action


class ComputeRisk(Action):
    """根据节点属性计算风险。"""

    def __init__(self, threshold: float = 0.5) -> None:
        self.threshold = float(threshold)

    @classmethod
    def from_config(cls, cfg: Dict[str, Any]) -> "ComputeRisk":
        args = cfg.get("args", {})
        return cls(threshold=float(args.get("threshold", 0.5)))

    def validate_input(self, data: Dict[str, Any]) -> None:
        if "node_id" not in data:
            raise ValueError("missing node_id")

    def execute(self, context: Dict[str, Any]) -> Any:
        semantic = context["semantic"]
        node_id = context["node_id"]
        node = semantic.get_node(node_id)
        if not node:
            raise KeyError(node_id)
        score = float(node.attributes.get("score", 0.0))
        risk = min(1.0, score)
        node.set_attribute("risk", risk)
        return {"risk": risk, "over_threshold": risk >= self.threshold}

    def validate_output(self, result: Any) -> None:
        if not isinstance(result, dict) or "risk" not in result:
            raise ValueError("invalid output")
