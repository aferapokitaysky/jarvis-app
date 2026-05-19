import threading
from dataclasses import dataclass, field


@dataclass
class ControlState:
    tracking: bool = False
    hands: int = 0
    kb_active: bool = False
    clicking: bool = False
    hover_key: str | None = None
    cursor: tuple[float, float] | None = None
    fps: float = 0.0
    running: bool = True


class AppState:
    def __init__(self):
        self._lock = threading.Lock()
        self._data = ControlState()
        self.last_frame = None
        self.cached_image = None

    def update(self, frame=None, image=None, **kwargs):
        with self._lock:
            if frame is not None:
                self.last_frame = frame
            if image is not None:
                self.cached_image = image
            for k, v in kwargs.items():
                setattr(self._data, k, v)

    def snapshot(self) -> ControlState:
        with self._lock:
            return ControlState(**self._data.__dict__)

    def stop(self):
        self.update(running=False)
