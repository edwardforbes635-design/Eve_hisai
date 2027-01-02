"""
Hippocampus — episodic memory store + relevance engine.
Eve-style DNA permeation.
Ready to accept external pattern packets (source tagged) while keeping the
actual computer / Neuralink interface open for later.
"""
from __future__ import annotations
from typing import Dict, Any, List, Optional
from datetime import datetime
import hashlib
import uuid
import copy


class LivingEpisodeStrand:
    def __init__(self, organism: str = "EveBrain"):
        self.dna_id = str(uuid.uuid4())
        self.signature = hashlib.sha256(
            f"{organism}:{self.dna_id}:{datetime.utcnow().isoformat()}".encode()
        ).hexdigest()[:16]
        self.organism = organism
        self.tick = 0

    def permeate(self, episode: Dict[str, Any]) -> Dict[str, Any]:
        episode["dna_id"] = self.dna_id
        episode["signature"] = self.signature
        episode["organism"] = self.organism
        episode["permeated"] = True
        return episode


from .consolidation import Consolidation

class Hippocampus:
    def __init__(self, max_episodes: int = 128):
        self.strand = LivingEpisodeStrand()
        self.episodes: List[Dict[str, Any]] = []
        self.max_episodes = max_episodes
        self.fitness: Dict[str, float] = {}
        # Open interface point — external sources can land here later
        self.external_interface_open = True
        self.consolidation = Consolidation(self)

    def store(self, content: Dict[str, Any], tags: Optional[List[str]] = None,
              source: str = "internal") -> Dict[str, Any]:
        self.strand.tick += 1
        episode = {
            "id": f"{self.strand.signature[:4]}-e{self.strand.tick}",
            "tick": self.strand.tick,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "content": content,
            "tags": tags or [],
            "source": source,                    # "internal" or "neuralink_decoded" etc.
            "fitness": 0.5,
            "interface": "open" if source != "internal" else "internal",
        }
        episode = self.strand.permeate(episode)
        self.episodes.append(episode)
        self.fitness[episode["id"]] = episode["fitness"]

        if len(self.episodes) > self.max_episodes:
            weakest = min(self.episodes, key=lambda e: self.fitness.get(e["id"], 0))
            self.episodes.remove(weakest)
            self.fitness.pop(weakest["id"], None)
        return episode

    def accept_external(self, packet: Dict[str, Any], source: str = "external_decoded") -> Dict[str, Any]:
        """
        Landing zone for future computer / Neuralink decoded packets.
        Interface is left open; no actual device driver here yet.
        """
        if not self.external_interface_open:
            return {"ok": False, "reason": "interface_closed"}
        tags = packet.get("tags", []) + [source]
        return self.store(packet.get("content", packet), tags=tags, source=source)

    def retrieve(self, query: Optional[str] = None, tag: Optional[str] = None,
                 source: Optional[str] = None, top_k: int = 5) -> List[Dict[str, Any]]:
        candidates = self.episodes
        if source:
            candidates = [e for e in candidates if e.get("source") == source]
        if tag:
            candidates = [e for e in candidates if tag in e.get("tags", [])]
        if query:
            q = query.lower()
            candidates = [
                e for e in candidates
                if q in str(e.get("content", "")).lower() or q in " ".join(e.get("tags", [])).lower()
            ]
        candidates = sorted(candidates, key=lambda e: self.fitness.get(e["id"], 0), reverse=True)
        return candidates[:top_k]

    def strengthen(self, episode_id: str, delta: float = 0.1) -> Optional[Dict[str, Any]]:
        for e in self.episodes:
            if e["id"] == episode_id:
                new_fit = max(0.0, min(1.0, self.fitness.get(episode_id, 0.5) + delta))
                self.fitness[episode_id] = new_fit
                e["fitness"] = new_fit
                e["last_strengthened"] = datetime.utcnow().isoformat() + "Z"
                return e
        return None

    def status(self) -> Dict[str, Any]:
        external_count = sum(1 for e in self.episodes if e.get("source") != "internal")
        return {
            "count": len(self.episodes),
            "external_count": external_count,
            "signature": self.strand.signature,
            "interface_open": self.external_interface_open,
            "max": self.max_episodes,
        }
