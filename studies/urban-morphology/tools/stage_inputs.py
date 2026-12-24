"""Stage the example PNGs for manual graph use. Never replace a different file."""
from pathlib import Path
import argparse,shutil
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('input_folder',type=Path)
folder=p.parse_args().input_folder.expanduser().resolve()
if not folder.is_dir() or folder.name.lower()!='input':raise SystemExit('Choose an existing ComfyUI input folder.')
files=list((Path(__file__).resolve().parents[1]/'input').glob('um_*.png'))
for f in files:
    dest=folder/f.name
    if dest.exists() and dest.read_bytes()!=f.read_bytes():raise SystemExit('Different local file. Nothing copied. '+str(dest))
for f in files:
    dest=folder/f.name
    if not dest.exists():
        with dest.open('xb') as write,f.open('rb') as read:shutil.copyfileobj(read,write)
print(len(files),'PNG inputs ready')
