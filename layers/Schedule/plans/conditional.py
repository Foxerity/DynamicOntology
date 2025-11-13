from __future__ import annotations

from typing import Any, Dict, List, Tuple

from ontology_core import Plan
from layers.Schedule.plans.sequential import SequentialPlan


class ConditionalPlan(Plan):
    """条件执行计划。"""

    def __init__(self, schedule, rule_name: str, then_steps: List[Dict[str, Any]], else_steps: List[Dict[str, Any]]):
        self._schedule = schedule
        self._rule_name = rule_name
        self._then_steps = then_steps
        self._else_steps = else_steps

    @classmethod
    def from_config(cls, cfg: Dict[str, Any], schedule) -> "ConditionalPlan":
        rule = cfg.get("condition_rule")
        then_steps = list(cfg.get("then", []))
        else_steps = list(cfg.get("else", []))
        return cls(schedule, rule, then_steps, else_steps)

    def prepare(self, context: Dict[str, Any]) -> None:
        pass

    def run(self, context: Dict[str, Any]) -> List[Tuple[str, Any]]:
        rule = self._schedule.get_rule(self._rule_name)
        if rule.evaluate(context):
            rule.trigger(self._schedule, context)
            sub = SequentialPlan(self._schedule, self._then_steps)
            return sub.run(context)
        sub = SequentialPlan(self._schedule, self._else_steps)
        return sub.run(context)
