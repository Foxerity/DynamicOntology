from __future__ import annotations

import logging
from typing import Any, Dict, List, Tuple

from ontology_core import Plan

logger = logging.getLogger(__name__)


class SequentialPlan(Plan):
    """顺序执行计划。"""

    def __init__(self, schedule, steps: List[Dict[str, Any]]):
        self.schedule = schedule
        self.steps = steps

    @classmethod
    def from_config(cls, cfg: Dict[str, Any], schedule) -> "SequentialPlan":
        steps = list(cfg.get("steps", []))
        return cls(schedule, steps)

    def prepare(self, context: Dict[str, Any]) -> None:
        pass

    def run(self, context: Dict[str, Any]) -> List[Tuple[str, Any]]:
        results: List[Tuple[str, Any]] = []
        for step in self.steps:
            if "action" in step:
                name = step["action"]
                data = step.get("with", {})
                action = self.schedule.get_action(name)
                action.validate_input(data)
                ctx = dict(context)
                ctx.update(data)
                out = action.execute(ctx)
                action.validate_output(out)
                results.append((name, out))
                self.schedule.publish("schedule.step", {"action": name, "output": out})
            elif step.get("type") == "conditional":
                cond_rule = step.get("condition_rule")
                rule = self.schedule.get_rule(cond_rule)
                cond_ctx = dict(context)
                cond_ctx.update(step.get("with", {}))
                if rule.evaluate(cond_ctx):
                    rule.trigger(self.schedule, context)
                    thensteps = step.get("then", [])
                    sub = SequentialPlan(self.schedule, thensteps)
                    results.extend(sub.run(cond_ctx))
                else:
                    elsesteps = step.get("else", [])
                    sub = SequentialPlan(self.schedule, elsesteps)
                    results.extend(sub.run(cond_ctx))
            elif step.get("type") == "parallel":
                from layers.Schedule.plans.parallel import ParallelPlan

                sub = ParallelPlan.from_config(step, self.schedule)
                results.extend(sub.run(context))
            else:
                logger.warning("unknown step: %s", step)
        return results
