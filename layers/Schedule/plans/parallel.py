from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Tuple

from ontology_core import Plan

logger = logging.getLogger(__name__)


class ParallelPlan(Plan):
    """并行执行计划（基于线程池）。"""

    def __init__(self, schedule, tasks: List[Dict[str, Any]], max_workers: int = 4):
        self._schedule = schedule
        self._tasks = tasks
        self._max_workers = max_workers

    @classmethod
    def from_config(cls, cfg: Dict[str, Any], schedule) -> "ParallelPlan":
        tasks = list(cfg.get("tasks", [])) or list(cfg.get("steps", []))
        max_workers = int(cfg.get("max_workers", 4))
        return cls(schedule, tasks, max_workers)

    def prepare(self, context: Dict[str, Any]) -> None:
        pass

    def run(self, context: Dict[str, Any]) -> List[Tuple[str, Any]]:
        results: List[Tuple[str, Any]] = []
        with ThreadPoolExecutor(max_workers=self._max_workers) as ex:
            futs = []
            names: List[str] = []
            for step in self._tasks:
                if "action" in step:
                    name = step["action"]
                    data = step.get("with", {})
                    action = self._schedule.get_action(name)
                    action.validate_input(data)
                    ctx = dict(context)
                    ctx.update(data)
                    futs.append(ex.submit(action.execute, ctx))
                    names.append(name)
            for idx, fut in enumerate(as_completed(futs)):
                out = fut.result()
                name = names[idx]
                action = self._schedule.get_action(name)
                action.validate_output(out)
                results.append((name, out))
                self._schedule.publish("schedule.step", {"action": name, "output": out})
        return results
