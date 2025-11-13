from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Dict

logger = logging.getLogger(__name__)


@dataclass
class Relation:
    """图关系。包含类型、权重与方向性。"""

    source_id: str
    target_id: str
    type: str
    weight: float = 1.0
    directed: bool = True
    attributes: Dict[str, Any] = field(default_factory=dict)
