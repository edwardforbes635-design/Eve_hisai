"""
HISAI / Eve — Code Box Collection
Sealed boxes for actions. Each box has conditions, tethers (handoffs), and schemas.
The active action picks the matching box — no wrong turns in the middle of an action.
"""

from __future__ import annotations
from typing import Any, Callable, Dict, List, Optional
from dataclasses import dataclass, field


@dataclass
class CodeBox:
    """Sealed route/action box."""

    name: str
    handler: Callable[..., Any]
    conditions: Optional[Callable[[Dict[str, Any]], bool]] = None
    tethers: List[str] = field(default_factory=list)
    priority: int = 0
    input_schema: Optional[Dict[str, Any]] = None
    output_schema: Optional[Dict[str, Any]] = None

    def eligible(self, context: Dict[str, Any]) -> bool:
        if self.conditions is None:
            return True
        try:
            return bool(self.conditions(context))
        except Exception:
            return False

    def run(self, **kwargs: Any) -> Any:
        return self.handler(**kwargs)


class CodeBoxCollection:
    """Collection of available sealed boxes."""

    def __init__(self) -> None:
        self._boxes: Dict[str, CodeBox] = {}

    def register(self, box: CodeBox) -> None:
        self._boxes[box.name] = box

    def get(self, name: str) -> Optional[CodeBox]:
        return self._boxes.get(name)

    def select(self, context: Dict[str, Any]) -> Optional[CodeBox]:
        """Pick the highest-priority eligible box."""
        eligible = [b for b in self._boxes.values() if b.eligible(context)]
        if not eligible:
            return None
        return max(eligible, key=lambda b: b.priority)

    def list_names(self) -> List[str]:
        return list(self._boxes.keys())

    def tethered_from(self, name: str) -> List[str]:
        box = self._boxes.get(name)
        return box.tethers if box else []
