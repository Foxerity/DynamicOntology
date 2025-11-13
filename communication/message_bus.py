from __future__ import annotations

import logging
from typing import Callable

from ontology_core import Message, MessageBus

logger = logging.getLogger(__name__)


class SubscriptionError(Exception):
    """订阅相关错误。"""

    pass
