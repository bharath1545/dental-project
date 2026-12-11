import numpy as np

from app.schemas import Finding
from app.config import Settings, get_settings
from app.services.yolo_runtime import predict_boxes


class RealFindingClassifier:
    """Runs the trained disease detector on the full panoramic image."""

    LABELS = {
        "impacted": "impacted",
        "caries": "caries",
        "periapical lesion": "periapical_lesion",
        "deep caries": "deep_caries",
    }

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def predict(self, image: np.ndarray) -> list[Finding]:
        findings = []
        for label, confidence, (x1, y1, x2, y2) in predict_boxes(
            str(self.settings.disease_model_path), image, self.settings.conf_threshold
        ):
            finding_type = self.LABELS.get(label.strip().lower().replace("_", " "))
            if finding_type is None:
                raise RuntimeError(f"Disease model returned an unsupported class: {label}")
            bbox = [x1, y1, x2 - x1, y2 - y1]
            findings.append(Finding(
                type=finding_type,
                surface="none",
                confidence=confidence,
                bbox=bbox,
                region_polygon=[
                    [x1, y1],
                    [x2, y1],
                    [x2, y2],
                    [x1, y2],
                ],
            ))
        return findings
