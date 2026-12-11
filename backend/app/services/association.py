from app.schemas import Finding
from app.services.detector_base import ToothDetection


def associate_findings(
    findings: list[Finding],
    teeth: list[ToothDetection],
) -> tuple[list[list[Finding]], list[Finding]]:
    """Assign each finding to the smallest detected tooth box containing its centre."""
    assigned: list[list[Finding]] = [[] for _ in teeth]
    unassigned = []
    for finding in findings:
        if finding.bbox is None:
            raise ValueError("Disease detections must include a bounding box.")
        x, y, width, height = finding.bbox
        center_x, center_y = x + width / 2, y + height / 2
        containing = [
            (index, tooth) for index, tooth in enumerate(teeth)
            if tooth.bbox[0] <= center_x <= tooth.bbox[0] + tooth.bbox[2]
            and tooth.bbox[1] <= center_y <= tooth.bbox[1] + tooth.bbox[3]
        ]
        if containing:
            index, _ = min(containing, key=lambda candidate: candidate[1].bbox[2] * candidate[1].bbox[3])
            assigned[index].append(finding)
        else:
            unassigned.append(finding)
    return assigned, unassigned
