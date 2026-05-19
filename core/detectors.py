import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from core.config import HAND_MODEL


class VisionStack:
    def __init__(self):
        self._hands = None

    @property
    def hands(self):
        if self._hands is None:
            opts = vision.HandLandmarkerOptions(
                base_options=python.BaseOptions(model_asset_path=HAND_MODEL),
                num_hands=2,
                running_mode=vision.RunningMode.VIDEO,
            )
            self._hands = vision.HandLandmarker.create_from_options(opts)
        return self._hands

    def close(self):
        if self._hands is not None:
            self._hands.close()
            self._hands = None

    @staticmethod
    def to_mp_image(rgb_frame):
        return mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
