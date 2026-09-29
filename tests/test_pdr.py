"""PDR sanity: the counterfactual itself scores ~0, the canonical object ~1; violation recall separates them."""
import numpy as np
import pytest

from src.build.build_object import build_from_assembly
from src.build.procedural_chair import make_chair
from src.grammar.schema import CHAIR_FIFTH_LEG
from src.metrics.pdr import pdr_metrics


@pytest.fixture(scope="module")
def built():
    parts, _ = make_chair(3)
    return build_from_assembly(CHAIR_FIFTH_LEG, parts, 3)


def test_pdr_extremes(built):
    cf, canon, viol = built["cf"], built["canon"], built["violation_face_ids"]
    rot = np.eye(4)
    rot[:3, :3] = [[0, -1, 0], [1, 0, 0], [0, 0, 1]]  # outputs arrive in arbitrary 24-pose frames
    as_cf = cf.copy()
    as_cf.apply_transform(rot)
    as_canon = canon.copy()
    as_canon.apply_transform(rot)
    m_cf = pdr_metrics(as_cf, cf, canon, viol, n=20_000)
    m_canon = pdr_metrics(as_canon, cf, canon, viol, n=20_000)
    print(f"\nshown cf    -> PDR={m_cf['pdr']:.3f} viol_recall@0.02={m_cf['viol_recall@0.02']:.3f}")
    print(f"shown canon -> PDR={m_canon['pdr']:.3f} viol_recall@0.02={m_canon['viol_recall@0.02']:.3f}")
    assert m_cf["pdr"] < 0.45 < 0.55 < m_canon["pdr"]
    assert m_cf["viol_recall@0.02"] > 0.95
    assert m_canon["viol_recall@0.02"] < 0.3
