"""`bench/configs/design_job.py` with one wall of the search lifted (plan item 3.4).

    GATES_LIFT="depth_high=170" uv run python bench/gates/lift_job.py OUT.json [design_job's flags]

The walls are `lift.py`'s. The lift is applied when this file is imported, so the search's
worker processes, which import the main script again, run with it too; the result file
records it under "lift". Read such a file with the same GATES_LIFT set (`gates_read.py`,
`feel_read.py` through `lift_read.py`), or the lifted wall reads as a gate it is outside.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lift  # noqa: E402

LIFTED = lift.apply()          # at import: in the parent and in every worker

if __name__ == "__main__":
    import design_job

    design_job.main()
    out = Path(next(a for a in sys.argv[1:] if not a.startswith("--")))
    d = json.loads(out.read_text())
    d["lift"] = LIFTED
    out.write_text(json.dumps(d, indent=1))
    print("lifted:", LIFTED)
