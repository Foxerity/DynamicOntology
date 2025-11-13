from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Dict, Set

logger = logging.getLogger(__name__)


@dataclass
class Node:
    """图节点。包含唯一 ID、属性与标签。"""

    id: str
    attributes: Dict[str, Any] = field(default_factory=dict)
    labels: Set[str] = field(default_factory=set)

    def add_label(self, label: str) -> None:
        """添加标签。"""
        self.labels.add(label)

    def set_attribute(self, key: str, value: Any) -> None:
        """设置属性。"""
        self.attributes[key] = value
