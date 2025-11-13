from __future__ import annotations

import logging
import threading
import uuid
from typing import Callable, Dict

from ontology_core import Message, MessageBus

logger = logging.getLogger(__name__)


class EventDrivenBus(MessageBus):
    """基于观察者模式的事件总线。"""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._subs: Dict[str, Dict[str, Callable[[Message], None]]] = {}

    def subscribe(self, event_type: str, callback: Callable[[Message], None]) -> str:
        with self._lock:
            token = uuid.uuid4().hex
            self._subs.setdefault(event_type, {})[token] = callback
            logger.debug("subscribe event_type=%s token=%s", event_type, token)
            return token

    def unsubscribe(self, token: str) -> None:
        with self._lock:
            for etype, subs in self._subs.items():
                if token in subs:
                    del subs[token]
                    logger.debug("unsubscribe event_type=%s token=%s", etype, token)
                    return
        raise KeyError(token)

    def publish(self, event_type: str, message: Message) -> int:
        with self._lock:
            subs = list(self._subs.get(event_type, {}).values())
        for cb in subs:
            try:
                cb(message)
            except Exception as exc:
                logger.exception("event callback error: %s", exc)
        return len(subs)
