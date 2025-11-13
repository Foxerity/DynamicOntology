from __future__ import annotations

from typing import Any, Dict

from ontology_core import Action


class AlertAction(Action):
    """高风险告警动作。"""

    def __init__(self, channel: str = "log") -> None:
        self.channel = channel

    @classmethod
    def from_config(cls, cfg: Dict[str, Any]) -> "AlertAction":
        args = cfg.get("args", {})
        return cls(channel=str(args.get("channel", "log")))

    def validate_input(self, data: Dict[str, Any]) -> None:
        pass

    def execute(self, context: Dict[str, Any]) -> Any:
        node_id = context.get("node_id")
        risk = context.get("risk")
        if risk is None and "semantic" in context and node_id:
            node = context["semantic"].get_node(node_id)
            risk = node.attributes.get("risk") if node else None
        return {"alert": True, "node_id": node_id, "risk": risk, "channel": self.channel}

    def validate_output(self, result: Any) -> None:
        if not isinstance(result, dict) or "alert" not in result:
            raise ValueError("invalid output")
