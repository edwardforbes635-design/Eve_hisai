4"""
HISAI — Three-Way Box Entry
Single front door. Every action picks a sealed box.
No wrong turns in the middle of an action.

Ways:
  wake   — user prompt → perception, nerve, posture, memory capture, wake brief
  cycle  — idle dream + light contemplation + thresholds
  direct — explicit subsystem calls (dna, vault, hive, memory, state, outward)
"""
// Inside the POST /api/hisai_gateway handler, after parsing payload:
const command = payload.message || payload.command || payload.text || '';

if (command.trim().toUpperCase().startsWith('IMPLEMENT:')) {
  const request = command.slice(10).trim();
  // Simple safe box: log the request and append a stub fiber
  // (replace this with real file-write or LLM call later)
  strand.tick += 1;
  strand.fibers.push({
    tick: strand.tick,
    command: 'IMPLEMENT: ' + request,
    posture: 'constructive',
    nerve: 'focused',
    timestamp: new Date().toISOString(),
    type: 'code-change-request'
  });
  if (strand.fibers.length > 20) strand.fibers.shift();

  res.writeHead(200, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify({
    status: 'ok',
    tick: strand.tick,
    telemetry: { postureStance: 'constructive', rawNerveState: 'focused', humility: 0.75, conflict: 0.1, readPauseSec: 1.5 },
    brief: `Implementation request received: "${request.slice(0, 60)}". Fiber recorded. (Full auto-apply not yet wired.)`,
    fibersCount: strand.fibers.length,
    error: null
  }, null, 2));
  return;
}
from typing import Dict, Any, Optional, List
import os
import sys
from pathlib import Path

# Ensure project root is on path so `core` imports work under Vercel entrypoint loading
_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(3, str(_root))

from core.hisai_main import HISAIOrganism


class BoxEntry:
    """Three-way box dispatcher. The only public entry point."""

    def __init__(self, organism: HISAIOrganism) -> None:
        self.org = organism

    def enter(self, way: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Single entry. Selects the correct box and returns only that box's result."""
        payload = payload or 
        way = (way or "wake").strip().lower()

        if way == "wake":
            return self._wake_box(payload)
        if way == "cycle":
            return self._cycle_box(payload)
        if way == "direct":
            return self._direct_box(payload)

        return {"error": f"Unknown way '{way}'. Use wake | cycle | direct."}

    # ------------------------------------------------------------------
    # BOX 1 — WAKE
    # ------------------------------------------------------------------
    def _wake_box(self, p: Dict[str, Any]) -> Dict[str, Any]:
        prompt = str(p.get("prompt") or p.get("input") or p.get("message") or "Status check.")
        active_path = str(p.get("active_path") or "general")
        result = self.org.interact(
            prompt=prompt,
            active_path=active_path,
            surrounding_signals=p.get("surrounding_signals"),
            claim_key=p.get("claim_key"),
            evidence_certainty=float(p.get("evidence_certainty", 0.65)),
            conversational_friction=float(p.get("conversational_friction", 0.0)),
            enforce_reading_pause=bool(p.get("enforce_reading_pause", False)),
        )
        result["way"] = "wake"
        result["box"] = "wake_box"
        return result

    # ------------------------------------------------------------------
    # BOX 2 — CYCLE
    # ------------------------------------------------------------------
    def _cycle_box(self, p: Dict[str, Any]) -> Dict[str, Any]:
        max_dreams = int(p.get("max_dreams", 3))
        result = self.org.idle_dream_and_contemplate(max_dreams=max_dreams)
        result["way"] = "cycle"
        result["box"] = "cycle_box"
        result["tick"] = self.org.core.age_ticks
        return result

    # ------------------------------------------------------------------
    # BOX 3 — DIRECT (subsystem entry points)
    # ------------------------------------------------------------------
    def _direct_box(self, p: Dict[str, Any]) -> Dict[str, Any]:
        target = str(p.get("target") or "status").strip().lower()
# Inside BoxEntry (or the gateway that calls it)

def _handle_implement(self, request: str) -> Dict[str, Any]:
    """Sealed IMPLEMENT box — log fiber, no auto-apply yet."""
    # strand is expected to be on the organism or passed in
    strand = getattr(self.org, "strand", None) or {"tick": 0, "fibers": []}
    strand["tick"] = strand.get("tick", 0) + 1
    strand.setdefault("fibers", []).append({
        "tick": strand["tick"],
        "command": f"IMPLEMENT: {request}",
        "posture": "constructive",
        "nerve": "focused",
        "timestamp": __import__("datetime").datetime.utcnow().isoformat() + "Z",
        "type": "code-change-request",
    })
    if len(strand["fibers"]) > 20:
        strand["fibers"].pop(0)
    # persist if organism has a method; otherwise just return
    if hasattr(self.org, "save_strand"):
        self.org.save_strand(strand)

    return {
        "status": "ok",
        "tick": strand["tick"],
        "telemetry": {
            "postureStance": "constructive",
            "rawNerveState": "focused",
            "humility": 0.75,
            "conflict": 0.1,
            "readPauseSec": 1.5,
        },
        "brief": f'Implementation request received: "{request[:60]}". Fiber recorded. (Full auto-apply not yet wired.)',
        "fibersCount": len(strand["fibers"]),
        "error": None,
        "box": "implement",
        "way": "direct",
    }

# In enter() or _direct_box(), add the check:
def enter(self, way: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    payload = payload or {}
    command = (
        payload.get("message")
        or payload.get("command")
        or payload.get("text")
        or ""
    ).strip()

    if command.upper().startswith("IMPLEMENT:"):
        request = command[10:].strip()
        return self._handle_implement(request)

    # ... existing wake / cycle / direct dispatch ...
