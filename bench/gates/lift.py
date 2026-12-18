"""One wall of the search lifted, for the gates review (docs/GEN3-PLAN.md item 3.4).

`apply(spec)` changes the library IN THIS PROCESS; `spec` is a comma-separated list of
`wall=value`:

  depth_high=MM, depth_low=MM   the depth corridor of every setup (a thruster's is 90 to 140)
  ar_low=X, ar_high=X           the aspect-ratio corridor (1.05 to 2.6)
  tip_width_high=X              the tip-width slider's upper end (0.6) and its parameter check
  tip_factor_high=X             the tip-thickness factor's upper end (1.2) and its check
  tail_max=MM                   how far a base may run behind the rear tab (30 mm)
  camber_low=X                  the policy's camber floor (0.02)
  washout=X | off               the washout gate (0.03)
  tip_deflection=X | off        the tip-deflection gate (0.15 of the span)

The first five are constants of the library, so a process that searches must apply the
lift when it starts: `lift_job.py` does that at import, and the search's worker processes
import the main script again. The last three travel with the rider (`design_job.POLICY`).
A study tool: nothing in the library reads this, and a lifted wall is not a proposal.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "configs"))
import design_job  # noqa: E402

from fingen import optimize as O  # noqa: E402
from fingen import params as P  # noqa: E402
from fingen import sizing  # noqa: E402

ENV = "GATES_LIFT"
_waived: list[str] = []
_require = P._require


def _lenient(condition: bool, message: str) -> None:
    """The parameter check, less the ranges a lift has opened."""
    if not condition and any(message.startswith(tag) for tag in _waived):
        return
    _require(condition, message)


def _slider_high(name: str, value: float) -> None:
    O._SLIDER_BOUNDS = tuple((n, lo, value if n == name else hi)
                             for n, lo, hi in O._SLIDER_BOUNDS)
    _waived.append(name)
    P._require = _lenient


def apply(spec: str | None = None) -> dict[str, str]:
    """Apply `spec` (default: the environment's GATES_LIFT); the walls lifted."""
    spec = os.environ.get(ENV, "") if spec is None else spec
    lifted = dict(item.split("=", 1) for item in spec.split(",") if item.strip())
    for wall, value in lifted.items():
        off = value == "off"
        x = None if off else float(value)
        if wall in ("depth_high", "depth_low"):
            for cfg, (lo, hi) in list(O._DEPTH_CORRIDOR_MM.items()):
                O._DEPTH_CORRIDOR_MM[cfg] = (lo, x) if wall == "depth_high" else (x, hi)
        elif wall == "ar_low":
            O.AR_GEO_MIN = x
        elif wall == "ar_high":
            O.AR_GEO_MAX = x
        elif wall == "tip_width_high":
            _slider_high("tip_width_ratio", x)
        elif wall == "tip_factor_high":
            _slider_high("thickness_tip_factor", x)
        elif wall == "tail_max":
            sizing.TAIL_MAX_MM = x
        elif wall == "camber_low":
            design_job.POLICY["camber_min"] = x
        elif wall == "washout":
            design_job.POLICY["washout_max"] = x
        elif wall == "tip_deflection":
            design_job.POLICY["tip_deflection_max_frac"] = x
        else:
            raise SystemExit(f"unknown wall {wall!r}\n{__doc__}")
    return lifted
