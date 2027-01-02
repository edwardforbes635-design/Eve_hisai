"""
Automatic Synapse
Self-forming, self-strengthening, self-pruning connections between modules.
Analog to biological synapses that form and adapt without central control.
"""
from __future__ import annotations
from typing import Dict, Any, List, Optional
import time
import random


class Synapse:
    def __init__(self, source: str, target: str, initial_weight: float = 0.1):
        self.source = source
        self.target = target
        self.weight = max(0.0, min(1.0, initial_weight))
        self.last_used = time.time()
        self.use_count = 0
        self.created = time.time()

    def fire(self, payload: dict) -> dict:
        self.use_count += 1
        self.last_used = time.time()
        # Use strengthens slightly
        self.weight = min(1.0, self.weight + 0.01)
        return {
            "ok": True,
            "synapse": f"{self.source}->{self.target}",
            "weight": round(self.weight, 3),
            "payload_keys": list(payload.keys()),
        }

    def decay(self, rate: float = 0.001) -> None:
        """Unused synapses weaken over time."""
        age = time.time() - self.last_used
        if age > 10:  # seconds in this sim
            self.weight = max(0.0, self.weight - rate)

    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "target": self.target,
            "weight": round(self.weight, 3),
            "use_count": self.use_count,
        }


class AutomaticSynapseLayer:
    """
    Manages a pool of synapses.
    Can form new ones on demand, strengthen on use, prune weak ones.
    """
    def __init__(self):
        self.synapses: Dict[str, Synapse] = {}

    def _key(self, source: str, target: str) -> str:
        return f"{source}->{target}"

    def get_or_form(self, source: str, target: str, initial_weight: float = 0.15) -> Synapse:
        key = self._key(source, target)
        if key not in self.synapses:
            self.synapses[key] = Synapse(source, target, initial_weight)
        return self.synapses[key]

    def fire(self, source: str, target: str, payload: dict) -> dict:
        syn = self.get_or_form(source, target)
        return syn.fire(payload)

    def decay_all(self) -> None:
        for syn in self.synapses.values():
            syn.decay()

    def prune(self, threshold: float = 0.05) -> List[str]:
        """Remove synapses below threshold. Returns list of removed keys."""
        to_remove = [k for k, s in self.synapses.items() if s.weight < threshold]
        for k in to_remove:
            del self.synapses[k]
        return to_remove

    def status(self) -> dict:
        return {
            "count": len(self.synapses),
            "synapses": [s.to_dict() for s in self.synapses.values()],
        }


# Convenience singleton for the brain
_layer = AutomaticSynapseLayer()

def fire(source: str, target: str, payload: Optional[dict] = None) -> dict:
    return _layer.fire(source, target, payload or {})

def status() -> dict:
    return _layer.status()

def decay_and_prune() -> dict:
    _layer.decay_all()
    removed = _layer.prune()
    return {"pruned": removed, "remaining": len(_layer.synapses)}
