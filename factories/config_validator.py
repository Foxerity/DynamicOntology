from __future__ import annotations

from typing import Any, Dict


def require_keys(obj: Dict[str, Any], keys: list[str], where: str) -> None:
    """校验必填字段。"""
    for k in keys:
        if k not in obj:
            raise ValueError(f"missing '{k}' in {where}")


def validate_config(cfg: Dict[str, Any]) -> None:
    """校验顶层配置结构。"""
    if not isinstance(cfg, dict):
        raise ValueError("config must be dict")
    if "semantic" in cfg:
        sem = cfg["semantic"]
        if not isinstance(sem, dict):
            raise ValueError("semantic must be dict")
        for n in sem.get("nodes", []):
            require_keys(n, ["id"], "semantic.nodes")
        for r in sem.get("relations", []):
            require_keys(r, ["source", "target"], "semantic.relations")
    if "schedule" in cfg:
        sch = cfg["schedule"]
        if not isinstance(sch, dict):
            raise ValueError("schedule must be dict")
        for ac in sch.get("actions", []):
            require_keys(ac, ["name", "module", "class"], "schedule.actions")
        for rc in sch.get("rules", []):
            require_keys(rc, ["name", "module", "class"], "schedule.rules")
    if "simulation" in cfg and not isinstance(cfg["simulation"], dict):
        raise ValueError("simulation must be dict")

