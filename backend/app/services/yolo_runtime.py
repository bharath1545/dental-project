from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np


@lru_cache(maxsize=2)
def load_yolo_model(weights_path: str) -> Any:
    path = Path(weights_path)
    if not path.is_file():
        raise RuntimeError(f"Real model weights were not found at {path}")
    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise RuntimeError("Install ultralytics to use MODEL_MODE=real.") from exc
    return YOLO(str(path))


def predict_boxes(
    weights_path: str,
    image: np.ndarray,
    confidence_threshold: float,
) -> list[tuple[str, float, tuple[float, float, float, float]]]:
    model = load_yolo_model(weights_path)
    predictions = model.predict(source=image, conf=confidence_threshold, imgsz=1024, verbose=False)
    boxes = []
    for prediction in predictions:
        if prediction.boxes is None:
            continue
        names = prediction.names
        for coordinates, confidence, class_id in zip(
            prediction.boxes.xyxy.cpu().tolist(),
            prediction.boxes.conf.cpu().tolist(),
            prediction.boxes.cls.cpu().tolist(),
        ):
            x1, y1, x2, y2 = (float(value) for value in coordinates)
            boxes.append((
                str(names[int(class_id)]),
                float(confidence),
                (x1, y1, x2, y2),
            ))
    return boxes
