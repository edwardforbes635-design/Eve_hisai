"""
HISAI / Eve — Idea Log
Captures condensed conversations and pending ideas that will become DNA genes or sealed boxes.
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional
from datetime import datetime


class IdeaLog:
    """Conversation log + pending ideas waiting to become DNA or boxes."""

    def __init__(self) -> None:
        self.conversation_log: List[Dict[str, Any]] = []
        self.pending_ideas: List[Dict[str, Any]] = []

    def log_conversation(self, summary: str, facts: Optional[List[str]] = None, tags: Optional[List[str]] = None) -> Dict[str, Any]:
        entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "summary": summary,
            "facts": facts or [],
            "tags": tags or [],
        }
        self.conversation_log.append(entry)
        return entry

    def add_pending(self, idea: str, kind: str = "dna", tags: Optional[List[str]] = None) -> Dict[str, Any]:
        """kind: 'dna' (memory gene) or 'box' (sealed action)."""
        entry = {
            "id": str(len(self.pending_ideas) + 1),
            "idea": idea,
            "kind": kind,
            "tags": tags or [],
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "status": "pending",
        }
        self.pending_ideas.append(entry)
        return entry

    def promote_to_dna(self, pending_id: str, store: Any) -> Optional[Any]:
        """Promote a pending idea into the MemoryDNAStore (expects store.add)."""
        for item in self.pending_ideas:
            if item["id"] == pending_id and item["kind"] == "dna" and item["status"] == "pending":
                entry = store.add(sequence=item["idea"], tags=item["tags"])
                item["status"] = "promoted"
                item["dna_id"] = entry.id
                return entry
        return None

    def recent_conversations(self, n: int = 10) -> List[Dict[str, Any]]:
        return self.conversation_log[-n:]

    def pending(self, kind: Optional[str] = None) -> List[Dict[str, Any]]:
        items = [i for i in self.pending_ideas if i["status"] == "pending"]
        if kind:
            items = [i for i in items if i["kind"] == kind]
        return items
