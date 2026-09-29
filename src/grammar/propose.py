"""Gatekeeper for (later, LLM-proposed) violation specs: schema + operation whitelist, nothing executable."""
import json

from .operations import OPERATIONS
from .schema import ViolationSpec

ALLOWED_KEYS = {"category", "target_part_role", "operation", "params", "family"}


def accept(proposal):
    """Parse a proposal (dict or JSON string) into a ViolationSpec, or raise ValueError.

    Rejects unknown keys, non-whitelisted operations and non-JSON-scalar params, so a proposal can never
    smuggle in code: it can only select one of the functions in operations.OPERATIONS.
    """
    d = json.loads(proposal) if isinstance(proposal, str) else dict(proposal)
    extra = set(d) - ALLOWED_KEYS
    if extra:
        raise ValueError(f"unknown keys {sorted(extra)}")
    if d.get("operation") not in OPERATIONS:
        raise ValueError(f"operation {d.get('operation')!r} not in whitelist")
    json.dumps(d.get("params", {}))  # must be plain JSON data
    return ViolationSpec.from_dict(d)
