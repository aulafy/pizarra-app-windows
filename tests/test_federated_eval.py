"""Model evaluation: error in metres of the hand-marked points, and the per-frame summary."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import federated_eval as F  # noqa: E402


def test_point_and_line_errors():
    pts, lines = F.landmarks()
    H = np.diag([0.1, 0.1, 1.0])                                   # 10 pixels = 1 m
    marks = [dict(id="c_tl", x=10, y=0), dict(id="c_tl#2", x=0, y=30)]
    assert np.allclose(F.point_errors(H, marks, pts, lines), [1.0, 3.0])
    lid, (axis, val) = next(iter(lines.items()))
    m = dict(id=lid, x=val * 10 + 20, y=val * 10 + 20)
    assert np.isclose(F.point_errors(H, [m], pts, lines)[0], 2.0)


def test_summary_counts_frames_without_calibration():
    r = F.summarize([0.5, 1.5, 4.0], frames=4, fails=1)
    assert r["median_error_m"] == 1.5 and r["under_1m"] == 0.25 and r["under_2m"] == 0.5 and r["under_5m"] == 0.75
    assert F.summarize([], 3, 3)["median_error_m"] is None


def test_detected_points_do_not_replace_the_pitch_landmarks():
    # before, «pts» became the detected points and corners silently stopped counting
    src = Path(F.__file__).read_text()
    assert "pts = kp.xy" not in src and "pts = refine" not in src
