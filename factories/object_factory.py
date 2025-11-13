from __future__ import annotations

import importlib.util
import logging
import os
from typing import Any, Dict, Iterable

from communication.event_bus import EventDrivenBus
from ontology_core import Action, ObjectFactoryProto, Rule
from layers.Semantic.node import Node
from layers.Semantic.relation import Relation

from factories.config_validator import validate_config

logger = logging.getLogger(__name__)


class ObjectFactory(ObjectFactoryProto):
    """对象工厂，负责解析配置与动态加载。"""

    def __init__(self, cfg: Dict[str, Any]) -> None:
        validate_config(cfg)
        self.cfg = cfg
        self.bus = EventDrivenBus()

    def create_nodes(self, cfg: Dict[str, Any]) -> Iterable[Node]:
        for nc in cfg.get("nodes", []):
            yield Node(id=nc["id"], attributes=nc.get("attributes", {}), labels=set(nc.get("labels", [])))

    def create_relations(self, cfg: Dict[str, Any]) -> Iterable[Relation]:
        for rc in cfg.get("relations", []):
            yield Relation(
                source_id=rc["source"],
                target_id=rc["target"],
                type=rc.get("type", "UNKNOWN"),
                weight=float(rc.get("weight", 1.0)),
                directed=bool(rc.get("directed", True)),
                attributes=rc.get("attributes", {}),
            )

    @staticmethod
    def _load_class(file_path: str, class_name: str) -> type:
        if not os.path.exists(file_path):
            raise FileNotFoundError(file_path)
        if not (os.path.abspath(file_path).replace("\\", "/")
                                          .endswith(("extensions/actions/" + os.path.basename(file_path),
                                                     "extensions/rules/" + os.path.basename(file_path)))):
            pass
        spec = importlib.util.spec_from_file_location(class_name, file_path)
        module = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(module)
        cls = getattr(module, class_name)
        return cls

    def create_action(self, cfg_action: Dict[str, Any]) -> Action:
        cls = self._load_class(cfg_action["module"], cfg_action["class"])
        if not issubclass(cls, Action):
            raise TypeError("class is not Action")
        inst = cls.from_config(cfg_action)
        return inst

    def create_rule(self, cfg_rule: Dict[str, Any]) -> Rule:
        cls = self._load_class(cfg_rule["module"], cfg_rule["class"])
        if not issubclass(cls, Rule):
            raise TypeError("class is not Rule")
        inst = cls.from_config(cfg_rule)
        return inst

    def create_schedule(self, cfg_schedule: Dict[str, Any]):
        from layers.Schedule.schedule import ScheduleImpl
        return ScheduleImpl.from_config(cfg_schedule, self)

    def create_semantic(self, cfg_semantic: Dict[str, Any]):
        from layers.Semantic.semantic import Semantic
        return Semantic.from_config(cfg_semantic, self)

    def create_simulation(self, cfg_sim: Dict[str, Any]):
        from layers.Simulation.simulation import SimulationImpl
        return SimulationImpl.from_config(cfg_sim, self)
