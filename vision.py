#!/usr/bin/env python3
"""Debug preview with OpenCV window (no overlay)."""

import sys
import time
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.config import CAM_W, CAM_H
from core.detectors import VisionStack
from core.hud import FpsCounter
from modes.control import HandController, TOUCHPAD


def main():
    print("Debug preview — for overlay mode run: python jarvis.py\n")
    stack = VisionStack()
    ctrl = HandController(stack)
    ctrl.reset()
    fps = FpsCounter()
    cap = cv2.VideoCapture(0)

    while cap.isOpened():
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        st = ctrl.tick(rgb, int(time.time() * 1000))

        x1 = int(TOUCHPAD[0] * CAM_W)
        y1 = int(TOUCHPAD[1] * CAM_H)
        x2 = int(TOUCHPAD[2] * CAM_W)
        y2 = int(TOUCHPAD[3] * CAM_H)
        if not st["kb_active"]:
            cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 0), 1)

        cv2.putText(
            frame, f"KB:{st['kb_active']}  FPS:{fps.tick():.0f}  Q=quit",
            (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 1,
        )
        cv2.imshow("JARVIS Debug", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    stack.close()


if __name__ == "__main__":
    main()
