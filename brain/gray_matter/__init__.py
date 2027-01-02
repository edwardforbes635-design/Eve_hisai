"""
Gray matter — writable, partitionable, recoverable processing units.
Also keeps ProcessingUnit for lobe compatibility.
"""
from __future__ import annotations
from typing import Dict, Any, List, Optional
from datetime import datetime
import copy
import uuid


class ProcessingUnit:
    """Compatibility shim so existing lobes still import."""
    def __init__(self, name: str, cores: int = 1):
        self.name = name
        self.cores = cores
        self.state = {}

    def compute(self, inputs: dict) -> dict:
        return {"ok": True, "unit": self.name, "inputs": list(inputs.keys())}


class Partition:
    def __init__(self, name: str, capacity: int = 1024):
        self.id = str(uuid.uuid4())[:8]
        self.name = name
        self.capacity = capacity
        self.data: Dict[str, Any] = {}
        self.created = datetime.utcnow().isoformat() + "Z"
        self.writable = True

    def write(self, key: str, value: Any) -> bool:
        if not self.writable:
            return False
        if len(self.data) >= self.capacity and key not in self.data:
            return False
        self.data[key] = value
        return True

    def read(self, key: str) -> Any:
        return self.data.get(key)

    def snapshot(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "data": copy.deepcopy(self.data),
            "capacity": self.capacity,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }

    def restore(self, snap: Dict[str, Any]) -> bool:
        self.data = copy.deepcopy(snap.get("data", {}))
        return True


class GrayMatter:
    def __init__(self, name: str = "gray"):
        self.name = name
        self.partitions: Dict[str, Partition] = {}
        self.snapshots: List[Dict[str, Any]] = []
        self.create_partition("default")

    def create_partition(self, name: str, capacity: int = 1024) -> Partition:
        p = Partition(name, capacity)
        self.partitions[name] = p
        return p

    def write(self, key: str, value: Any, partition: str = "default") -> bool:
        p = self.partitions.get(partition)
        if not p:
            p = self.create_partition(partition)
        return p.write(key, value)

    def read(self, key: str, partition: str = "default") -> Any:
        p = self.partitions.get(partition)
        return p.read(key) if p else None

    def snapshot(self, label: str = "") -> Dict[str, Any]:
        snap = {
            "label": label or f"snap-{len(self.snapshots)+1}",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "partitions": {name: p.snapshot() for name, p in self.partitions.items()},
        }
        self.snapshots.append(snap)
        return snap

    def restore(self, label: str) -> bool:
        snap = next((s for s in reversed(self.snapshots) if s["label"] == label), None)
        if not snap:
            return False
        for name, pdata in snap["partitions"].items():
            if name not in self.partitions:
                self.create_partition(name)
            self.partitions[name].restore(pdata)
        return True

    def list_partitions(self) -> List[str]:
        return list(self.partitions.keys())

    def status(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "partitions": self.list_partitions(),
            "snapshot_count": len(self.snapshots),
            "writable": True,
        }
