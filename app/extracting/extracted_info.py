from dataclasses import dataclass, field
from typing import Dict, Set, List, Optional


@dataclass
class ExtractedInfo:
    figure: Optional[str] = None
    properties: Dict[str, List[float]] = field(default_factory=dict)
    features: Set[str] = field(default_factory=set)
    target: Optional[str] = None

    def get_values(self, key: str) -> List[float]:
        return self.properties.get(key, [])

    def __str__(self):
        return (
            f"Figure: {self.figure}\n"
            f"Properties: {self.properties}\n"
            f"Features: {self.features}\n"
            f"Target: {self.target}"
        )
