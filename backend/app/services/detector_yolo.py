import numpy as np

from app.config import Settings, get_settings
from app.services.detector_base import ToothDetection, ToothDetector
from app.services.yolo_runtime import predict_boxes
from app.utils.fdi import is_valid_fdi


class YoloToothDetector(ToothDetector):
    """Runs the trained FDI tooth detector."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def predict(self, image: np.ndarray) -> list[ToothDetection]:
        detections = []
        for label, confidence, (x1, y1, x2, y2) in predict_boxes(
            str(self.settings.model_path), image, self.settings.conf_threshold
        ):
            try:
                fdi = int(label)
            except ValueError as exc:
                raise RuntimeError(f"FDI model returned an invalid tooth class: {label}") from exc
            if not is_valid_fdi(fdi):
                raise RuntimeError(f"FDI model returned an invalid tooth number: {fdi}")
            width, height = x2 - x1, y2 - y1
            detections.append(ToothDetection(
                fdi=fdi,
                confidence=confidence,
                bbox=(x1, y1, width, height),
                polygon=[(x1, y1), (x2, y1), (x2, y2), (x1, y2)],
            ))
        return detections
