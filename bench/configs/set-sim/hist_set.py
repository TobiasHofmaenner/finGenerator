"""Force history of every row of a set simulation, fin by fin: means of the last three
windows of 150 iterations and the range inside the last one. A row at the iteration cap is
filed with the mean of its last windows; this shows whether that number is a settled value
or one sample of a swing.

    python3 hist_set.py <case dir>      (the directory holding a04.0/ ...)
"""
import pathlib
import sys

import numpy as np

base = pathlib.Path(sys.argv[1])
for d in sorted(base.glob("a[0-9+-]*")):
    for part in ("right", "left", "center", ""):
        f = d / f"postProcessing/forceCoeffs{'_' + part if part else ''}/0/coefficient.dat"
        if not f.exists():
            continue
        hdr, rows = None, []
        for line in f.read_text().splitlines():
            if line.startswith("#"):
                hdr = line.lstrip("# ").split()
                continue
            rows.append([float(x) for x in line.split()])
        a = np.array(rows)
        icl, icd = hdr.index("Cl"), hdr.index("Cd")
        n = len(a)
        w = 150 if n >= 450 else max(n // 3, 1)
        cl = [a[n - (k + 1) * w:n - k * w, icl].mean() for k in (2, 1, 0)]
        cd = [a[n - (k + 1) * w:n - k * w, icd].mean() for k in (2, 1, 0)]
        last, lastd = a[n - w:, icl], a[n - w:, icd]
        print(f"{d.name} {part or 'set':6s} it {n:4d}  cl {cl[0]:.4f} {cl[1]:.4f} {cl[2]:.4f}"
              f"  in last {last.min():.4f}..{last.max():.4f}"
              f"  cd {cd[0]:.4f} {cd[1]:.4f} {cd[2]:.4f}"
              f"  in last {lastd.min():.4f}..{lastd.max():.4f}")
