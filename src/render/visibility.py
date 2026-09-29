"""Per-view face-index buffers and visibility of face subsets (nvdiffrast gives exact triangle ids).

Meshes must already be in the render frame (normalized to the unit cube with src.metrics.chamfer.normalize,
which matches Blender's normalize_scene), so ids and depths line up pixel-for-pixel with the Blender renders.
"""
import numpy as np
import torch
import trimesh

from .cameras import cam_to_world, projection

_CTX = None


def _ctx():
    global _CTX
    if _CTX is None:
        import nvdiffrast.torch as dr
        _CTX = dr.RasterizeCudaContext()
    return _CTX


def rasterize(mesh, view, res=512):
    """Return (face_id [H,W] int64 with -1 = background, depth [H,W] distance along the view axis, inf = bg).

    Row 0 is the top of the image, as in the saved PNGs.
    """
    import nvdiffrast.torch as dr
    w2c = np.linalg.inv(cam_to_world(view))
    v = np.c_[np.asarray(mesh.vertices), np.ones(len(mesh.vertices))]
    clip = torch.tensor((v @ (projection(view["fov"]) @ w2c).T)[None], dtype=torch.float32, device="cuda")
    tri = torch.tensor(np.asarray(mesh.faces), dtype=torch.int32, device="cuda")
    rast, _ = dr.rasterize(_ctx(), clip, tri, resolution=[res, res])
    fid = rast[0, ..., 3].long() - 1
    z = torch.tensor(-(v @ w2c.T)[:, 2:3], dtype=torch.float32, device="cuda").contiguous()
    depth = dr.interpolate(z[None], rast, tri)[0][0, ..., 0]
    depth[fid < 0] = float("inf")
    return torch.flip(fid, [0]).cpu().numpy(), torch.flip(depth, [0]).cpu().numpy()


def visible_faces(mesh, view, res=512):
    """Set of face ids with at least one visible pixel."""
    fid, _ = rasterize(mesh, view, res)
    return set(np.unique(fid[fid >= 0]).tolist())


def _visible_points(pts, depth, view, res, rel_tol):
    w2c = np.linalg.inv(cam_to_world(view))
    pc = (np.c_[pts, np.ones(len(pts))] @ w2c.T)[:, :3]
    z = -pc[:, 2]
    t = 1.0 / np.tan(view["fov"] / 2)
    with np.errstate(divide="ignore", invalid="ignore"):
        u = (pc[:, 0] * t / z + 1) / 2 * res
        v = (1 - pc[:, 1] * t / z) / 2 * res
    inside = (z > 0) & (u >= 0) & (u < res) & (v >= 0) & (v < res)
    vis = np.zeros(len(pts), bool)
    ui, vi = u[inside].astype(int), v[inside].astype(int)
    vis[inside] = np.abs(depth[vi, ui] - z[inside]) < rel_tol * view["radius"]
    return vis


def visible_fraction(mesh, face_ids, view, res=512, n_points=4000, rel_tol=0.005, seed=0, raster=None,
                     relative=True):
    """How much of the surface of `face_ids` is visible from `view` (area-weighted, via sampled points).

    relative=True (default, used for V/P/O): fraction of the part's *self-visible* surface -- what the camera
    would see of it with nothing else in the scene -- that is still visible in the full scene. 1 = nothing
    occludes it, 0 = fully hidden by other geometry. relative=False: visible area / total part area, which
    for any closed part is at most ~0.5 from a single view (its back faces away), so it cannot express
    "fully visible". Pass `raster` to reuse a rasterize() result for the full mesh.
    """
    face_ids = np.asarray(sorted(face_ids))
    if len(face_ids) == 0:
        return 0.0
    sub = mesh.submesh([face_ids], append=True)
    pts, _ = trimesh.sample.sample_surface(sub, n_points, seed=seed)
    _, depth = raster if raster is not None else rasterize(mesh, view, res)
    vis_scene = _visible_points(pts, depth, view, res, rel_tol)
    if not relative:
        return float(vis_scene.mean())
    vis_alone = _visible_points(pts, rasterize(sub, view, res)[1], view, res, rel_tol)
    if vis_alone.sum() == 0:
        return 0.0
    return float((vis_scene & vis_alone).sum() / vis_alone.sum())


def silhouette_coverage(mesh, view, res=512, raster=None):
    """Fraction of image pixels covered by the object (used to reject degenerate views)."""
    fid, _ = raster if raster is not None else rasterize(mesh, view, res)
    return float((fid >= 0).mean())
