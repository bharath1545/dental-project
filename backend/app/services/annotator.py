import cv2
import numpy as np

from app.schemas import Finding, ScanResult

TEAL = (220, 190, 30)
AMBER = (20, 170, 255)


def annotate_image(image: np.ndarray, result: ScanResult) -> np.ndarray:
    canvas = image.copy()
    for tooth in result.teeth:
        points = np.array(tooth.polygon, dtype=np.int32)
        cv2.polylines(canvas, [points], True, TEAL, 2, cv2.LINE_AA)
        x, y, _, _ = map(int, tooth.bbox)
        cv2.putText(canvas, str(tooth.fdi), (x, max(y - 6, 12)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, TEAL, 1, cv2.LINE_AA)
        for finding in tooth.findings:
            _annotate_finding(canvas, finding, f"FDI {tooth.fdi}", tooth.bbox)
    for finding in result.unassigned_findings:
        _annotate_finding(canvas, finding, "Tooth unassigned")
    return canvas


def _annotate_finding(
    canvas: np.ndarray,
    finding: Finding,
    association: str,
    tooth_bbox: list[float] | None = None,
) -> None:
    if finding.bbox is None:
        if tooth_bbox is None:
            return
        x, y, width, height = (int(round(value)) for value in tooth_bbox)
        center = (x + width // 2, y + height // 2)
        cv2.circle(canvas, center, max(5, min(width, height) // 5), AMBER, 2, cv2.LINE_AA)
        return
    x, y, width, height = (int(round(value)) for value in finding.bbox)
    cv2.rectangle(canvas, (x, y), (x + width, y + height), AMBER, 2, cv2.LINE_AA)
    label = f"{finding.type.replace('_', ' ').title()} - {association} - {finding.confidence:.0%}"
    cv2.putText(
        canvas,
        label,
        (x, max(y - 7, 14)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        AMBER,
        1,
        cv2.LINE_AA,
    )
