from app.schemas import Finding
from app.services.association import associate_findings
from app.services.detector_base import ToothDetection


def test_associate_by_center_and_choose_smallest_containing_tooth():
    teeth = [
        ToothDetection(16, 0.9, (0, 0, 100, 100), []),
        ToothDetection(17, 0.8, (20, 20, 30, 30), []),
        ToothDetection(17, 0.85, (22, 22, 10, 10), []),
    ]
    findings = [
        Finding(type="caries", surface="none", confidence=0.9, bbox=[28, 28, 4, 4]),
        Finding(type="impacted", surface="none", confidence=0.8, bbox=[150, 150, 10, 10]),
    ]

    assigned, unassigned = associate_findings(findings, teeth)

    assert assigned[0] == []
    assert assigned[1] == []
    assert assigned[2] == [findings[0]]
    assert unassigned == [findings[1]]
