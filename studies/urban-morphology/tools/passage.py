"""Run one street revision or a sweep through the local ComfyUI API."""
import argparse
import math
import sys
import time
import uuid

import numpy as np
from PIL import Image
from run import ROOT, execute, write

sys.path.insert(0, str(ROOT / "geometry"))
from blocks import metrics, PLOT


def revise(width, folder=None):
    if type(width) != int or width not in range(12, 19):
        raise ValueError("Choose a whole number of metres from 12 to 18.")
    if folder is None:
        folder = ROOT / "runs" / (time.strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:6])
    geo = metrics(width - 12)
    west = min(p[0] for p in geo["wings"]["B"]) - PLOT[0]
    near_water = geo["wings"]["B"][0]
    x = -near_water[2]
    z = 5 - near_water[1]
    angle = math.degrees(math.atan(x/z) + math.atan(6/z))
    result = execute("daylight", folder, opening=width)

    def rgb(path):
        with Image.open(path) as im:
            return np.asarray(im.convert("RGB"))
    ref = rgb(ROOT / "input/um_daylight.png")
    view = rgb(folder / "daylight_view.png")
    area = rgb(folder / "daylight_area.png")[:, :, 0] > 0
    difference = np.any(ref != view, axis=2)
    outside = int(np.count_nonzero(difference & ~area))
    # Compare two placements of one edge on the same horizontal scanline.
    # The mask with a half-alpha threshold follows the calibrated plate.
    # At 18 m only the front is replaced, so use the depth output for all widths.
    depth = rgb(folder / "daylight_depth.png")[:, :, 0]
    edge = int(np.flatnonzero(depth[530] >= 31)[0])
    projected = 768 + 1152*x/z
    audit = dict(opening_m=width, west_margin_m=west, horizontal_angle_deg=round(angle, 2),
                 floor_area_proxy_m2=geo["indicative_floor_area_m2"],
                 protected=int((~area).sum()), changed=int(difference.sum()),
                 changed_outside=outside, far_edge_model_px=round(projected, 2),
                 far_edge_depth_px=edge, offset_px=round(edge-projected, 2))
    if outside or west+width != 30 or abs(edge-projected) > 4 or not difference.any():
        raise RuntimeError(audit)
    report = dict(folder=str(folder.relative_to(ROOT)), measurements=audit, run=result)
    write(folder/"report.json", report)
    return report


def sweep():
    root = ROOT / "runs" / ("sweep_" + uuid.uuid4().hex[:8])
    reports = [revise(w, root / str(w)) for w in range(12, 19)]
    if len({r["measurements"]["floor_area_proxy_m2"] for r in reports}) != 1:
        raise ValueError("Floor area changed")
    write(root/"sweep.json", reports)
    return root


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--width", type=int, choices=range(12,19), help="Omit to run all seven.")
    args = cli.parse_args()
    print(revise(args.width)["folder"] if args.width else sweep().relative_to(ROOT))

