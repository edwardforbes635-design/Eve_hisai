"""
Axon myelination effects on the white-matter matrix.
Myelination → reduced latency, higher effective bandwidth, lower energy per bit.
Unmyelinated paths remain slower and more expensive.
"""
from __future__ import annotations
from typing import Dict, Any
import time


class MyelinationState:
    def __init__(self, path_id: str, level: float = 0.0):
        """
        level: 0.0 = unmyelinated, 1.0 = fully myelinated
        """
        self.path_id = path_id
        self.level = max(0.0, min(1.0, level))
        self.last_updated = time.time()

    def apply(self, base_latency_ms: float = 1.0, base_energy: float = 1.0) -> Dict[str, Any]:
        # Myelination reduces latency and energy, increases effective speed
        latency = base_latency_ms * (1.0 - 0.8 * self.level)   # up to 80% faster
        energy = base_energy * (1.0 - 0.6 * self.level)        # up to 60% cheaper
        bandwidth_factor = 1.0 + 2.0 * self.level              # up to 3x effective
        return {
            "path": self.path_id,
            "myelination": round(self.level, 3),
            "latency_ms": round(latency, 3),
            "energy": round(energy, 3),
            "bandwidth_factor": round(bandwidth_factor, 2),
        }

    def reinforce(self, amount: float = 0.05) -> None:
        """Repeated use increases myelination (activity-dependent)."""
        self.level = min(1.0, self.level + amount)
        self.last_updated = time.time()

    def decay(self, amount: float = 0.01) -> None:
        """Unused paths slowly lose myelination."""
        self.level = max(0.0, self.level - amount)


class MyelinationMatrix:
    """Tracks myelination level per source->target path."""
    def __init__(self):
        self.paths: Dict[str, MyelinationState] = {}

    def _key(self, source: str, target: str) -> str:
        return f"{source}->{target}"

    def get(self, source: str, target: str) -> MyelinationState:
        key = self._key(source, target)
        if key not in self.paths:
            self.paths[key] = MyelinationState(key, level=0.1)  # slight baseline
        return self.paths[key]

    def transmit_effect(self, source: str, target: str) -> Dict[str, Any]:
        state = self.get(source, target)
        effect = state.apply()
        state.reinforce(0.02)  # use myelinates a little
        return effect

    def status(self) -> Dict[str, Any]:
        return {
            path: {"level": round(s.level, 3)}
            for path, s in self.paths.items()
        }
