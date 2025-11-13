from __future__ import annotations

import logging
from typing import Any, Callable, Dict, List, Optional

from communication.event_bus import EventDrivenBus
from ontology_core import Message, Simulation
from factories.object_factory import ObjectFactory
from layers.Semantic.semantic import Semantic
from layers.Schedule.schedule import ScheduleImpl

logger = logging.getLogger(__name__)


class SimulationImpl(Simulation):
    """推演容器实现，管理快照、历史与实时输出。"""

    def __init__(self, bus: EventDrivenBus, snapshot_interval_ms: int = 200) -> None:
        self._bus = bus
        self._semantic: Optional[Semantic] = None
        self._schedule: Optional[ScheduleImpl] = None
        self._history: List[Dict[str, Any]] = []
        self._output_fn: Optional[Callable[[Message], None]] = None
        self._interval_ms = snapshot_interval_ms

    @classmethod
    def from_config(cls, cfg: Dict[str, Any], factory: ObjectFactory) -> "SimulationImpl":
        interval = int(cfg.get("snapshot_interval_ms", 200))
        return cls(factory.bus, interval)

    def attach(self, semantic: Semantic, schedule: ScheduleImpl) -> None:
        self._semantic = semantic
        self._schedule = schedule
        self._bus.subscribe("schedule.step", self._on_event)
        self._bus.subscribe("schedule.start", self._on_event)
        self._bus.subscribe("schedule.completed", self._on_event)

    def run(self) -> None:
        if not self._semantic or not self._schedule:
            raise RuntimeError("simulation not attached")
        context: Dict[str, Any] = {"semantic": self._semantic}
        self._schedule.run(context)

    def snapshot(self) -> Dict[str, Any]:
        if not self._semantic:
            return {"nodes": 0, "relations": 0, "last": None}
        return {
            "nodes": len(getattr(self._semantic, "_nodes")),
            "relations": len(getattr(self._semantic, "_relations")),
            "last": self._history[-1] if self._history else None,
        }

    def history(self) -> List[Dict[str, Any]]:
        return list(self._history)

    def stream(self, output_fn: Callable[[Message], None]) -> None:
        self._output_fn = output_fn

    def _on_event(self, message: Message) -> None:
        rec = {"type": message.message_type, "payload": message.payload}
        self._history.append(rec)
        if self._output_fn:
            self._output_fn(message)

    def visualize(self) -> None:
        """输出推演容器参数与当前状态。"""
        attached = bool(self._semantic is not None and self._schedule is not None)
        print(
            f"参数: {{'snapshot_interval_ms': {self._interval_ms}, "
            f"'attached': {attached}, "
            f"'history_len': {len(self._history)}}}"
        )
