"""
Hippocampal memory consolidation.
Stabilizes high-fitness episodes, replays them, and can hand them
toward longer-term (cortical) storage.
"""
from __future__ import annotations
from typing import Dict, Any, List, Optional
from datetime import datetime
import copy


class Consolidation:
    def __init__(self, hippocampus):
        self.h = hippocampus
        self.consolidated: List[Dict[str, Any]] = []
        self.replay_log: List[Dict[str, Any]] = []

    def select_for_consolidation(self, min_fitness: float = 0.6, top_n: int = 5) -> List[Dict[str, Any]]:
        candidates = [
            e for e in self.h.episodes
            if self.h.fitness.get(e["id"], 0) >= min_fitness
        ]
        candidates = sorted(candidates, key=lambda e: self.h.fitness.get(e["id"], 0), reverse=True)
        return candidates[:top_n]

    def replay(self, episode: Dict[str, Any]) -> Dict[str, Any]:
        """Re-fire an episode (for consolidation or dreaming)."""
        replayed = {
            "replay_of": episode["id"],
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "content": copy.deepcopy(episode.get("content")),
            "source": episode.get("source"),
            "tags": episode.get("tags", []) + ["replay"],
        }
        self.replay_log.append(replayed)
        # Replay strengthens
        self.h.strengthen(episode["id"], 0.05)
        return replayed

    def consolidate(self, min_fitness: float = 0.6) -> Dict[str, Any]:
        """
        Move strong episodes into consolidated store.
        Marks them so they are less likely to be dropped.
        """
        selected = self.select_for_consolidation(min_fitness)
        newly = []
        for e in selected:
            if any(c["id"] == e["id"] for c in self.consolidated):
                continue
            consolidated_ep = copy.deepcopy(e)
            consolidated_ep["consolidated"] = True
            consolidated_ep["consolidated_at"] = datetime.utcnow().isoformat() + "Z"
            self.consolidated.append(consolidated_ep)
            # Boost fitness so it survives longer in the main store
            self.h.strengthen(e["id"], 0.15)
            newly.append(e["id"])
            # Optional replay during consolidation
            self.replay(e)
        return {
            "ok": True,
            "newly_consolidated": newly,
            "total_consolidated": len(self.consolidated),
        }

    def hand_to_cortex(self, gray_matter, partition: str = "memory") -> int:
        """
        Optional: write consolidated summaries into gray-matter partition
        (cortical long-term analog).
        """
        count = 0
        for ep in self.consolidated:
            key = f"consolidated_{ep['id']}"
            summary = {
                "id": ep["id"],
                "content": ep.get("content"),
                "tags": ep.get("tags"),
                "source": ep.get("source"),
                "fitness": ep.get("fitness"),
            }
            if gray_matter.write(key, summary, partition):
                count += 1
        return count

    def status(self) -> Dict[str, Any]:
        return {
            "consolidated_count": len(self.consolidated),
            "replay_count": len(self.replay_log),
        }
