from __future__ import annotations

import os
import threading
import time
from typing import Callable


class ConfigWatcher:
    """简单文件轮询热加载。"""

    def __init__(self, path: str, on_change: Callable[[], None], interval_sec: float = 1.0) -> None:
        self._path = path
        self._on_change = on_change
        self._interval = interval_sec
        self._stop = threading.Event()
        self._mtime = self._get_mtime()

    def _get_mtime(self) -> float:
        try:
            return os.path.getmtime(self._path)
        except FileNotFoundError:
            return 0.0

    def start(self) -> None:
        threading.Thread(target=self._loop, daemon=True).start()

    def stop(self) -> None:
        self._stop.set()

    def _loop(self) -> None:
        while not self._stop.is_set():
            m = self._get_mtime()
            if m and m != self._mtime:
                self._mtime = m
                self._on_change()
            time.sleep(self._interval)

