import platform
import signal
import sys
import time
import threading
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.config import CAM_H, CAM_W
from core.detectors import VisionStack
from core.hud import FpsCounter
from core.state import AppState
from modes.control import HandController

def _open_camera():
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAM_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_H)
    if not cap.isOpened():
        return None
    ok, _ = cap.read()
    if not ok:
        cap.release()
        return None
    return cap

def main():
    if platform.system() != "Darwin":
        print("Overlay mode requires macOS.")
        sys.exit(1)

    try:
        from ui.overlay_mac import launch_overlay, run_event_loop, _to_nsimage
    except ImportError as e:
        print(f"Import error: {e}")
        sys.exit(1)

    print("JARVIS starting...")
    cap = _open_camera()
    if cap is None:
        print("ERROR: Camera unavailable.")
        sys.exit(1)

    app_state = AppState()
    stack = VisionStack()
    controller = HandController(stack)
    fps = FpsCounter()

    def vision_loop():
        """Background thread for camera and MediaPipe."""
        while app_state.snapshot().running:
            ok, frame = cap.read()
            if not ok:
                break
            
            # 1. Prepare frame for MediaPipe (Standard mirror)
            # MediaPipe expects hands to be "natural"
            frame_mp = cv2.flip(frame, 1)
            rgb_mp = cv2.cvtColor(frame_mp, cv2.COLOR_BGR2RGB)
            
            # 2. Prepare frame for UI (Double flip as requested by user)
            frame_ui = cv2.flip(frame, -1)
            rgb_ui = cv2.cvtColor(frame_ui, cv2.COLOR_BGR2RGB)
            
            # 3. Process with MediaPipe
            result = controller.tick(rgb_mp, int(time.time() * 1000))
            
            # 4. Pre-convert to NSImage in background
            ns_img = _to_nsimage(rgb_ui)
            
            # 5. Update state
            app_state.update(frame=rgb_ui, image=ns_img, fps=fps.tick(), **result)
            
            time.sleep(0.01)

    # Start vision thread
    v_thread = threading.Thread(target=vision_loop, daemon=True)
    v_thread.start()

    def shutdown(*_):
        app_state.stop()

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    print("JARVIS online (Multithreaded).")
    launch_overlay(app_state, None) # No tick callback needed, handled by thread

    try:
        run_event_loop()
    finally:
        app_state.stop()
        cap.release()
        stack.close()
        print("JARVIS offline.")

if __name__ == "__main__":
    main()
