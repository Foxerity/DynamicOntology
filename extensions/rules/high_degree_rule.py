from __future__ import annotations

from typing import Any, Dict

from ontology_core import Rule


class HighDegreeRule(Rule):
    """判定节点度是否高于阈值。"""

    def __init__(self, min_degree: int = 2) -> None:
        self.min_degree = int(min_degree)

    @classmethod
    def from_config(cls, cfg: Dict[str, Any]) -> "HighDegreeRule":
        args = cfg.get("args", {})
        return cls(min_degree=int(args.get("min_degree", 2)))

    def evaluate(self, context: Dict[str, Any]) -> bool:
        semantic = context["semantic"]
        nid = context.get("node_id")
        if not nid:
            return False
        deg = len(semantic.neighbors(nid))
        return deg >= self.min_degree

    def trigger(self, schedule, context: Dict[str, Any]) -> None:
        pass