"""M3 acceptance: faces on the far side of a closed sphere are reported not visible."""
import numpy as np
import pytest
import trimesh

torch = pytest.importorskip("torch")
if not torch.cuda.is_available():
    pytest.skip("needs CUDA (nvdiffrast)", allow_module_level=True)

from src.render.cameras import make_view  # noqa: E402
from src.render.visibility import rasterize, visible_faces, visible_fraction  # noqa: E402


@pytest.fixture(scope="module")
def sphere():
    return trimesh.creation.icosphere(subdivisions=4, radius=0.5)


def test_far_side_not_visible(sphere):
    view = make_view(yaw_deg=0, pitch_deg=0)  # camera on +X
    vis = visible_faces(sphere, view)
    centers = sphere.triangles_center
    far = np.where(centers[:, 0] < -0.1)[0]
    near = np.where(centers[:, 0] > 0.3)[0]
    assert not vis & set(far.tolist()), "far-side faces reported visible"
    assert not set(near.tolist()) - vis, "near-side faces missing"
    assert visible_fraction(sphere, far, view) == 0.0
    assert visible_fraction(sphere, near, view) > 0.98
    print(f"visible {len(vis)}/{len(sphere.faces)} faces; far-side visible 0/{len(far)}; near-side visible {len(near)}/{len(near)}")


def test_depth_and_orientation(sphere):
    view = make_view(yaw_deg=0, pitch_deg=0)
    fid, depth = rasterize(sphere, view, res=257)
    assert abs(depth[128, 128] - (view["radius"] - 0.5)) < 5e-3
    # a small cap on +Z must appear in the top half of the image (row 0 = top)
    top = trimesh.creation.box(extents=[0.05, 0.05, 0.05])
    top.apply_translation([0, 0, 0.4])
    rows = np.where((rasterize(top, view, res=257)[0] >= 0).any(1))[0]
    assert rows.max() < 128
