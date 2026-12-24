"""Recompute pixel differences on the local composite, using uncompressed RGB values."""
from pathlib import Path
import numpy as np
from PIL import Image
import json,sys,hashlib
root=Path(__file__).resolve().parents[1]
def audit(folder):
    folder=Path(folder)
    def pixels(f):return np.asarray(Image.open(folder/(f+'.png')).convert('RGB'),dtype=np.int16)
    base=pixels('sd_base');full=pixels('sd_revision');locked=pixels('locked')
    mask=pixels('area')
    assert base.shape==full.shape==locked.shape==mask.shape
    region=mask.max(axis=2)==0
    def count(diff):return int((diff.max(axis=-1)>0).sum())
    a,b=json.loads((root/'geometry/metrics.json').read_text())
    assert [a['passage_at_quay_m'],b['passage_at_quay_m']]==[12,18]
    assert [k for k in a['wings'] if a['wings'][k]!=b['wings'][k]]==['B']
    assert a['indicative_floor_area_m2']==b['indicative_floor_area_m2']==40006
    delta=np.abs(locked-base);raw=np.abs(full-base)
    result={'width':base.shape[1],'height':base.shape[0],'pixels':int(region.size),
      'fully_locked_pixels':int(region.sum()),'full_pass_changed_pixels':count(raw),
      'full_pass_changed_outside_mask':count(raw[region]),'composite_changed_pixels':count(delta),
      'changed_outside_mask':count(delta[region]),'max_absolute_byte_difference_outside':int(delta[region].max()),
      'mask_definition':'Zero value in the saved 8-bit mask. A difference in any RGB byte counts as a change.',
      'interpretation':'The pixel test checks only the final composite. Dimensions are measured in the 3D model.'}
    for f in ('sd_base','sd_revision','locked','area'):result[f+'_sha256']=hashlib.sha256((folder/(f+'.png')).read_bytes()).hexdigest()
    assert 0<result['fully_locked_pixels']<region.size and result['composite_changed_pixels']>0
    return result
if __name__=='__main__':print(json.dumps(audit(sys.argv[1] if len(sys.argv)>1 else root/'output'),indent=2))
