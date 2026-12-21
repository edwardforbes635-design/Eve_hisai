"""
HISAI / Eve — Current Action State
Tracks the live action so the system stays on the correct sealed box path.
routeHistory prevents wrong turns.
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional, Literal


Status = Literal["running", "waiting", "done", "error"]


class CurrentAction:
    """Live action tracker."""

    def __init__(self, intent: str = "") -> None:
        self.intent: str = intent
        self.active_box: Optional[str] = None
        self.route_history: List[str] = []
        self.step_index: int = 0
        self.context: Dict[str, Any] = {}
        self.status: Status = "waiting"

    def start(self, intent: str, initial_box: Optional[str] = None) -> None:
        self.intent = intent
        self.active_box = initial_box
        self.route_history = [initial_box] if initial_box else []
        self.step_index = 0
        self.context = {}
        self.status = "running"

    def advance(self, next_box: str, context_update: Optional[Dict[str, Any]] = None) -> None:
        self.active_box = next_box
        self.route_history.append(next_box)
        self.step_index += 1
        if context_update:
            self.context.update(context_update)
        self.status = "running"

    def finish(self, final_context: Optional[Dict[str, Any]] = None) -> None:
        if final_context:
            self.context.update(final_context)
        self.status = "done"

    def fail(self, error: str = "") -> None:
        self.context["error"] = error
        self.status = "error"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "intent": self.intent,
            "active_box": self.active_box,
            "route_history": self.route_history,
            "step_index": self.step_index,
            "context": self.context,
            "status": self.status,
        }
