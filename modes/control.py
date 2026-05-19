import sys

import pyautogui

from core.config import CAM_W, CAM_H
from core.detectors import VisionStack
from core.gestures import is_fist, is_ok_sign
from core.smooth import PrecisionSmooth

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0

# Normalized touchpad zone in camera frame (mirrored feed)
TOUCHPAD = (0.125, 0.167, 0.875, 0.667)

KEYS = [
    ["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
    ["A", "S", "D", "F", "G", "H", "J", "K", "L", "<"],
    ["Z", "X", "C", "V", "B", "N", "M", "SPC", "ENT"],
]
KEY_W, KEY_H = 0.082, 0.11
KEY_GAP = 0.012
KB_ORIGIN = (0.06, 0.38)


def _key_rects():
    rects: list[tuple[str, float, float, float, float]] = []
    ox, oy = KB_ORIGIN
    for r, row in enumerate(KEYS):
        cx = ox
        for key in row:
            w = KEY_W * (2 if key in ("SPC", "ENT") else 1)
            rects.append((key, cx, oy + r * (KEY_H + KEY_GAP), w, KEY_H))
            cx += w + KEY_GAP
    return rects


KEY_RECTS = _key_rects()


class HandController:
    """Gesture → mouse/keyboard. No UI drawing."""

    def __init__(self, stack: VisionStack):
        self.stack = stack
        sw, sh = pyautogui.size()
        self.smooth = PrecisionSmooth(sw, sh)
        self.kb_active = False
        self.last_toggle = False
        self.last_click = False

    def reset(self):
        self.smooth.reset()
        self.kb_active = False
        self.last_toggle = False
        self.last_click = False

    def tick(self, rgb_frame, ts: int) -> dict:
        mp_image = VisionStack.to_mp_image(rgb_frame)
        result = self.stack.hands.detect_for_video(mp_image, ts)

        out = {
            "tracking": False,
            "hands": 0,
            "kb_active": self.kb_active,
            "clicking": False,
            "hover_key": None,
            "cursor": None,
        }

        if not result.hand_landmarks:
            return out

        out["hands"] = len(result.hand_landmarks)
        out["tracking"] = True

        sorted_hands = sorted(result.hand_landmarks, key=lambda h: h[0].x)
        trigger = sorted_hands[0] if len(sorted_hands) > 1 else None
        pointer = sorted_hands[-1]
        px, py = pointer[8].x, pointer[8].y
        out["cursor"] = (px, py)

        if not trigger:
            return out

        if is_ok_sign(trigger) and not self.last_toggle:
            self.kb_active = not self.kb_active
        self.last_toggle = is_ok_sign(trigger)

        clicking = is_fist(trigger)
        out["clicking"] = clicking
        out["kb_active"] = self.kb_active

        if self.kb_active:
            hover = self._hit_key(px, py)
            out["hover_key"] = hover
            if clicking and not self.last_click and hover:
                self._press(hover)
        else:
            x1, y1, x2, y2 = TOUCHPAD
            if x1 < px < x2 and y1 < py < y2:
                sw, sh = pyautogui.size()
                rx = (px - x1) / (x2 - x1)
                ry = (py - y1) / (y2 - y1)
                fx, fy = self.smooth.smooth(rx * sw, ry * sh)
                pyautogui.moveTo(fx, fy)
                if clicking and not self.last_click:
                    pyautogui.click()

        self.last_click = clicking
        return out

    @staticmethod
    def _hit_key(px: float, py: float) -> str | None:
        for key, x, y, w, h in KEY_RECTS:
            if x <= px <= x + w and y <= py <= y + h:
                return key
        return None

    @staticmethod
    def _press(key: str):
        if key == "ENT":
            pyautogui.press("enter")
        elif key == "SPC":
            pyautogui.press("space")
        elif key == "<":
            pyautogui.press("backspace")
        else:
            pyautogui.write(key.lower())
