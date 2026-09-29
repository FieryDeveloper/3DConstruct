"""Camera conventions shared by the Blender harness and the visibility rasterizer.

A view is {yaw, pitch, radius, fov} (radians), exactly as TRELLIS's render.py consumes it: the camera sits at
radius * (cos yaw cos pitch, sin yaw cos pitch, sin pitch), looks at the origin with world +Z up, and has a
square sensor with the given full field of view. Objects are normalized to the unit cube [-0.5, 0.5]^3.
"""
import numpy as np


def trellis_radius(fov):
    """TRELLIS picks the radius so the unit cube's bounding sphere exactly fills the field of view."""
    return np.sqrt(3) / 2 / np.sin(fov / 2)


def make_view(yaw_deg, pitch_deg, fov_deg=40.0, radius=None):
    fov = np.deg2rad(fov_deg)
    return {"yaw": float(np.deg2rad(yaw_deg)), "pitch": float(np.deg2rad(pitch_deg)),
            "radius": float(radius if radius is not None else trellis_radius(fov)), "fov": float(fov)}


def cam_position(view):
    y, p, r = view["yaw"], view["pitch"], view["radius"]
    return r * np.array([np.cos(y) * np.cos(p), np.sin(y) * np.cos(p), np.sin(p)])


def cam_to_world(view):
    """4x4 camera-to-world (OpenGL: looks down -Z, +Y up), matching Blender TRACK_TO(-Z, up Y) toward the origin."""
    eye = cam_position(view)
    f = -eye / np.linalg.norm(eye)
    r = np.cross(f, [0.0, 0.0, 1.0])
    if np.linalg.norm(r) < 1e-8:  # looking straight up or down
        r = np.array([1.0, 0.0, 0.0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = r, u, -f, eye
    return m


def projection(fov, near=0.01, far=100.0):
    t = 1.0 / np.tan(fov / 2)
    return np.array([[t, 0, 0, 0], [0, t, 0, 0],
                     [0, 0, -(far + near) / (far - near), -2 * far * near / (far - near)],
                     [0, 0, -1, 0]])


def sphere_views(n, fov_deg=40.0, pitch_range=(-30.0, 70.0), seed=0):
    """Stratified cameras over a band of the view sphere (jittered yaw x pitch grid), for camera search."""
    rng = np.random.default_rng(seed)
    n_pitch = max(1, int(round(np.sqrt(n / 4))))
    n_yaw = int(np.ceil(n / n_pitch))
    views = []
    for i in range(n_pitch):
        for j in range(n_yaw):
            p = pitch_range[0] + (i + rng.random()) * (pitch_range[1] - pitch_range[0]) / n_pitch
            y = (j + rng.random()) * 360.0 / n_yaw
            views.append(make_view(y, p, fov_deg))
    return views[:n]
