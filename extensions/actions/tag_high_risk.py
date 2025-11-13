from __future__ import annotations

from typing import Any, Dict

from ontology_core import Action


class TagHighRisk(Action):
    """为节点添加高风险标签。"""

    def __init__(self, label: str = "HighRisk") -> None:
        self.label = label

    @classmethod
    def from_config(cls, cfg: Dict[str, Any]) -> "TagHighRisk":
        args = cfg.get("args", {})
        return cls(label=str(args.get("label", "HighRisk")))

    def validate_input(self, data: Dict[str, Any]) -> None:
        if "node_id" not in data:
            raise ValueError("missing node_id")

    def execute(self, context: Dict[str, Any]) -> Any:
        semantic = context["semantic"]
        nid = context["node_id"]
        node = semantic.get_node(nid)
        if not node:
            raise KeyError(nid)
        node.add_label(self.label)
        reason = context.get("reason")
        if reason:
            node.set_attribute("risk_reason", reason)
        return {"tagged": True, "node_id": nid, "label": self.label}

    def validate_output(self, result: Any) -> None:
        if not isinstance(result, dict) or "tagged" not in result:
            raise ValueError("invalid output")