from __future__ import annotations

from typing import Any, Dict

from ontology_core import Rule


class CompanyRiskRule(Rule):
    """判定公司聚合风险是否高于阈值。"""

    def __init__(self, min_risk: float = 0.6) -> None:
        self.min_risk = float(min_risk)

    @classmethod
    def from_config(cls, cfg: Dict[str, Any]) -> "CompanyRiskRule":
        args = cfg.get("args", {})
        return cls(min_risk=float(args.get("min_risk", 0.6)))

    def evaluate(self, context: Dict[str, Any]) -> bool:
        semantic = context["semantic"]
        cid = context.get("company_id")
        if not cid:
            return False
        comp = semantic.get_node(cid)
        risk = comp.attributes.get("risk") if comp else None
        return bool(risk is not None and float(risk) >= self.min_risk)

    def trigger(self, schedule, context: Dict[str, Any]) -> None:
        pass