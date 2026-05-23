from __future__ import annotations

from dataclasses import dataclass
from threading import Lock
from time import sleep, time


@dataclass
class StoredFrame:
    content: bytes
    content_type: str
    published_at: float


class FrameStore:
    def __init__(self) -> None:
        self._frames: dict[int, StoredFrame] = {}
        self._lock = Lock()

    def publish(self, camera_id: int, content: bytes, content_type: str = "image/jpeg") -> None:
        with self._lock:
            self._frames[camera_id] = StoredFrame(content=content, content_type=content_type, published_at=time())

    def get(self, camera_id: int) -> StoredFrame | None:
        with self._lock:
            return self._frames.get(camera_id)

    def mjpeg_stream(self, camera_id: int, *, interval_seconds: float = 0.2):
        while True:
            frame = self.get(camera_id)
            if frame is not None:
                yield (
                    b"--frame\r\n"
                    + f"Content-Type: {frame.content_type}\r\nContent-Length: {len(frame.content)}\r\n\r\n".encode("ascii")
                    + frame.content
                    + b"\r\n"
                )
            sleep(interval_seconds)


frame_store = FrameStore()
