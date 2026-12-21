"""
HISAI / Eve — Memory DNA Store
DNA-style memory for reusable, improvable patterns.
Each entry is a gene that can be versioned, parented, and fitness-scored.
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional
from datetime import datetime
import uuid


class MemoryDNAEntry:
    """Single DNA memory gene."""

    def __init__(
        self,
        sequence: Any,
        tags: Optional[List[str]] = None,
        parent_id: Optional[str] = None,
        fitness: float = 0.5,
    ) -> None:
        self.id: str = str(uuid.uuid4())
        self.sequence = sequence
        self.version: int = 1
        self.parent_id = parent_id
        self.fitness = max(0.0, min(1.0, fitness))
        self.tags = tags or []
        self.last_used = datetime.utcnow()
        self.usage_count: int = 0

    def touch(self) -> None:
        self.last_used = datetime.utcnow()
        self.usage_count += 1

    def improve(self, delta: float = 0.1) -> None:
        self.fitness = max(0.0, min(1.0, self.fitness + delta))
        self.version += 1

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "sequence": self.sequence,
            "version": self.version,
            "parent_id": self.parent_id,
            "fitness": self.fitness,
            "tags": self.tags,
            "last_used": self.last_used.isoformat() + "Z",
            "usage_count": self.usage_count,
        }


class MemoryDNAStore:
    """Map-like store for MemoryDNA entries. DNA stays unique and improvable."""

    def __init__(self) -> None:
        self._store: Dict[str, MemoryDNAEntry] = {}

    def add(
        self,
        sequence: Any,
        tags: Optional[List[str]] = None,
        parent_id: Optional[str] = None,
        fitness: float = 0.5,
    ) -> MemoryDNAEntry:
        entry = MemoryDNAEntry(sequence, tags, parent_id, fitness)
        self._store[entry.id] = entry
        return entry

    def get(self, entry_id: str) -> Optional[MemoryDNAEntry]:
        entry = self._store.get(entry_id)
        if entry:
            entry.touch()
        return entry

    def improve(self, entry_id: str, delta: float = 0.1) -> Optional[MemoryDNAEntry]:
        entry = self._store.get(entry_id)
        if entry:
            entry.improve(delta)
            entry.touch()
        return entry

    def best(self, tags: Optional[List[str]] = None, top_n: int = 5) -> List[MemoryDNAEntry]:
        candidates = list(self._store.values())
        if tags:
            candidates = [e for e in candidates if any(t in e.tags for t in tags)]
        return sorted(candidates, key=lambda e: (e.fitness, e.usage_count), reverse=True)[:top_n]

    def all_entries(self) -> List[Dict[str, Any]]:
        return [e.to_dict() for e in self._store.values()]
