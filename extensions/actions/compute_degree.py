from __future__ import annotations

from typing import Any, Dict

from ontology_core import Action


class ComputeDegree(Action):
    """计算节点度并写入属性。"""

    def __init__(self, min_degree: int = 2) -> None:
        self.min_degree = int(min_degree)

    @classmethod
    def from_config(cls, cfg: Dict[str, Any]) -> "ComputeDegree":
        args = cfg.get("args", {})
        return cls(min_degree=int(args.get("min_degree", 2)))

    def validate_input(self, data: Dict[str, Any]) -> None:
        if "node_id" not in data:
            raise ValueError("missing node_id")

    def execute(self, context: Dict[str, Any]) -> Any:
        semantic = context["semantic"]
        node_id = context["node_id"]
        deg = len(semantic.neighbors(node_id))
        node = semantic.get_node(node_id)
        if node:
            node.set_attribute("degree", deg)
        return {"degree": deg, "high_degree": deg >= self.min_degree}

    def validate_output(self, result: Any) -> None:
        if not isinstance(result, dict) or "degree" not in result:
            raise ValueError("invalid output")