"""Violation spec schema: {category, target_part_role, operation, params} (SETUP.md M4)."""
from dataclasses import asdict, dataclass, field

from .operations import OPERATIONS


@dataclass
class ViolationSpec:
    category: str
    target_part_role: str
    operation: str
    params: dict = field(default_factory=dict)
    family: str = ""  # e.g. "cardinality", "placement"

    def validate(self):
        if self.operation not in OPERATIONS:
            raise ValueError(f"operation {self.operation!r} not in whitelist {sorted(OPERATIONS)}")
        if not self.category or not self.target_part_role:
            raise ValueError("category and target_part_role are required")
        return self

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(**d).validate()


# The first spec we build (SETUP.md M4): add a fifth leg to a four-legged chair.
CHAIR_FIFTH_LEG = ViolationSpec(
    category="Chair", target_part_role="leg", operation="duplicate_part", family="cardinality",
    params={"placement": "midpoint_of_adjacent_pair", "pair": "random"},
)
