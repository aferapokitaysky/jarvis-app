from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "models"

HAND_MODEL = str(MODELS / "hand_landmarker.task")

CAM_W, CAM_H = 640, 480
