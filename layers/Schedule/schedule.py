from __future__ import annotations

import logging
from typing import Any, Dict, List, Tuple

from communication.event_bus import EventDrivenBus
from ontology_core import Message, Plan, Schedule
from factories.object_factory import ObjectFactory
from layers.Schedule.plans.sequential import SequentialPlan
from layers.Schedule.plans.parallel import ParallelPlan
from layers.Schedule.plans.conditional import ConditionalPlan

logger = logging.getLogger(__name__)


class ScheduleImpl(Schedule):
    """调度器实现，管理动作与规则并执行编排计划。"""

    def __init__(self, bus: EventDrivenBus) -> None:
        self._bus = bus
        self._actions: Dict[str, Any] = {}
        self._rules: Dict[str, Any] = {}
        self._plan: Plan | None = None

    @classmethod
    def from_config(cls, cfg: Dict[str, Any], factory: ObjectFactory) -> "ScheduleImpl":
        bus = factory.bus
        inst = cls(bus)
        for ac in cfg.get("actions", []):
            action = factory.create_action(ac)
            inst._actions[ac["name"]] = action
        for rc in cfg.get("rules", []):
            rule = factory.create_rule(rc)
            inst._rules[rc["name"]] = rule
        plan_cfg = cfg.get("plan", {"type": "sequential", "steps": []})
        inst._plan = inst._create_plan(plan_cfg)
        return inst

    def _create_plan(self, plan_cfg: Dict[str, Any]) -> Plan:
        ptype = plan_cfg.get("type", "sequential")
        if ptype == "sequential":
            return SequentialPlan.from_config(plan_cfg, self)
        if ptype == "parallel":
            return ParallelPlan.from_config(plan_cfg, self)
        if ptype == "conditional":
            return ConditionalPlan.from_config(plan_cfg, self)
        raise ValueError(ptype)

    def run(self, context: Dict[str, Any]) -> List[Tuple[str, Any]]:
        if not self._plan:
            return []
        self.publish("schedule.start", {"context": context})
        res = self._plan.run(context)
        self.publish("schedule.completed", {"results": res})
        return res

    def on_event(self, message: Message) -> None:
        pass

    def get_action(self, name: str):
        return self._actions[name]

    def get_rule(self, name: str):
        return self._rules[name]

    def publish(self, event_type: str, payload: Dict[str, Any]) -> None:
        msg = Message(sender="layers/Schedule", receiver=None, message_type=event_type, payload=payload)
        self._bus.publish(event_type, msg)

    def visualize(self) -> None:
        """输出动作、规则与编排计划概要。"""
        actions = sorted(list(self._actions.keys()))
        rules = sorted(list(self._rules.keys()))
        print(f"动作集合: {actions}")
        print(f"规则集合: {rules}")
        if self._plan:
            ptype = type(self._plan).__name__
            steps = getattr(self._plan, "_steps", None)
            if isinstance(steps, list):
                print(f"编排计划: {ptype} steps={len(steps)}")
            else:
                print(f"编排计划: {ptype}")
