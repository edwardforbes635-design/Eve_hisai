"""
Basal ganglia — action selection and gating.
Chooses among candidates, suppresses the rest, writes the decision into gray matter.
"""
from __future__ import annotations
from typing import Dict, Any, List, Optional


class BasalGanglia:
    def __init__(self):
        self.last_selection: Optional[Dict[str, Any]] = None

    def select(self, candidates: List[Dict[str, Any]], gray=None, partition: str = "control") -> Dict[str, Any]:
        """
        Simple winner-take-all.
        Highest 'priority' or 'fitness' wins. Others are gated off.
        """
        if not candidates:
            return {"ok": False, "reason": "no_candidates"}

        def score(c):
            return c.get("priority", c.get("fitness", 0.5))

        winner = max(candidates, key=score)
        gated = [c for c in candidates if c is not winner]

        decision = {
            "ok": True,
            "selected": winner,
            "gated_count": len(gated),
            "action": winner.get("action") or winner.get("cmd") or "unspecified",
        }
        self.last_selection = decision

        if gray is not None:
            gray.write("last_action", decision, partition)

        return decision

    def status(self) -> Dict[str, Any]:
        return {"last": self.last_selection}
