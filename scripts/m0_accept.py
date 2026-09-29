"""M0 acceptance: 10 .glb in data/outputs/triposr, each >1000 faces, non-degenerate bbox."""
import glob
import sys

import trimesh

files = sorted(glob.glob("data/outputs/triposr/*.glb"))
ok = len(files) >= 10
for f in files:
    m = trimesh.load(f, force="mesh")
    ext = m.bounds[1] - m.bounds[0]
    good = len(m.faces) > 1000 and (ext > 1e-3).all()
    ok &= good
    print(f"{'PASS' if good else 'FAIL'}  faces={len(m.faces):7d}  extent={ext.round(3)}  {f}")
print(f"\nM0 {'PASSED' if ok else 'FAILED'} ({len(files)} meshes)")
sys.exit(0 if ok else 1)
