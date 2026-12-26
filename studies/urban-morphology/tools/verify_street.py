"""Verify the RGB lock and compute horizontal sightlines from the model. Requires Pillow and NumPy."""
import argparse, json, math
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

def rgb(path):
    with Image.open(path) as im:
        return np.asarray(im.convert('RGB'))

def audit(folder):
    anchor = rgb(ROOT / 'input/um_street_open.png')
    draft = rgb(ROOT / 'input/um_street_narrow.png')
    result = rgb(folder / 'street_matched.png')
    mask = rgb(folder / 'street_area.png')[:, :, 0]
    assert anchor.shape == draft.shape == result.shape == (1024, 1536, 3)
    assert mask.shape == anchor.shape[:2]
    # The graph discards alpha below 1% before saving the 8-bit matte.
    fixed = mask == 0
    full = (anchor != draft).any(axis=2)
    diff = (anchor != result).any(axis=2)
    assert fixed.any() and (~fixed).any() and diff.any()
    changed = int((fixed & diff).sum())
    assert changed == 0, f'{changed} protected pixels changed'
    # S1 is 5 m north of the plot centre, looking due south.
    plans = json.loads((ROOT / 'geometry/metrics.json').read_text())
    views = []
    for plan in plans:
        b, d = plan['wings']['B'][0], plan['wings']['D'][0]
        assert b[1] == d[1] and b[2] < 0 < d[0]
        distance = 5 - d[1]
        angle = math.degrees(math.atan2(d[0],distance) - math.atan2(b[2],distance))
        views.append(dict(width_m=d[0] - b[2], angle_degrees=round(angle, 3),
                          distance_m=distance, west_clearance_to_plot_m=b[0]+82,
                          indicative_floor_area_m2=plan['indicative_floor_area_m2']))
    return dict(view='S1', units='metres', camera_xyz=[0,5,1.65], lens_mm=27, sensor_width_mm=36,
        calculation='Horizontal angle between the nominal quay corners of blocks B and D. No planting, trim or street furniture.',
        plans=views, resolution=[1536,1024], total_pixels=int(mask.size),
        protected_pixels=int(fixed.sum()), protected_percent=round(100*fixed.mean(),2),
        changed_outside_mask_before=int((full & fixed).sum()), changed_outside_mask_after=changed,
        changed_inside_mask=int(diff.sum()), test='Any unequal 8-bit RGB channel in the source PNGs. Web previews are compressed separately.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, nargs='?', default=ROOT / 'output')
    print(json.dumps(audit(parser.parse_args().folder), indent=2))

