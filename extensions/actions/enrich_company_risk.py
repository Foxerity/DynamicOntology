from __future__ import annotations

from typing import Any, Dict

from ontology_core import Action


class EnrichCompanyRisk(Action):
    """聚合公司员工风险为公司风险。"""

    def __init__(self, method: str = "avg") -> None:
        self.method = method

    @classmethod
    def from_config(cls, cfg: Dict[str, Any]) -> "EnrichCompanyRisk":
        args = cfg.get("args", {})
        return cls(method=str(args.get("method", "avg")))

    def validate_input(self, data: Dict[str, Any]) -> None:
        if "company_id" not in data:
            raise ValueError("missing company_id")

    def execute(self, context: Dict[str, Any]) -> Any:
        semantic = context["semantic"]
        cid = context["company_id"]
        rels = list(getattr(semantic, "_relations"))
        risks = []
        for r in rels:
            if r.type == "WORKS_AT" and r.target_id == cid:
                n = semantic.get_node(r.source_id)
                if n and "risk" in n.attributes:
                    risks.append(float(n.attributes["risk"]))
        agg = 0.0
        if risks:
            if self.method == "max":
                agg = max(risks)
            elif self.method == "min":
                agg = min(risks)
            else:
                agg = sum(risks) / len(risks)
        comp = semantic.get_node(cid)
        if comp:
            comp.set_attribute("risk", agg)
        return {"risk": agg}

    def validate_output(self, result: Any) -> None:
        if not isinstance(result, dict) or "risk" not in result:
            raise ValueError("invalid output")