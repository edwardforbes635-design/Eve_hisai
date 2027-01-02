"""
Thalamus — simple router.
Sends signals to the correct gray partition, hippocampus, or other target.
"""
from __future__ import annotations
from typing import Dict, Any, Optional


class Thalamus:
    def __init__(self):
        self.routes: Dict[str, str] = {
            "motor": "control",
            "plan": "frontal",
            "vision": "occipital",
            "memory": "memory",
            "thought": "memory",
            "decoded": "memory",
        }
        self.log: list = []

    def route(self, signal: Dict[str, Any], brain) -> Dict[str, Any]:
        """
        Decide destination and deliver.
        signal may contain 'type', 'content', 'source'.
        """
        sig_type = signal.get("type") or signal.get("tags", [None])[0] or "thought"
        partition = self.routes.get(sig_type, "default")

        delivered = {"ok": True, "type": sig_type, "partition": partition}

        # Write into gray
        if hasattr(brain, "gray"):
            key = signal.get("id") or f"routed_{len(self.log)+1}"
            brain.gray.write(key, signal, partition)
            delivered["gray_key"] = key

        # If it looks like a memory or decoded packet, also offer to hippocampus
        if sig_type in ("memory", "thought", "decoded") or signal.get("source"):
            if hasattr(brain, "hippocampus"):
                source = signal.get("source", "internal")
                if source != "internal" and hasattr(brain.hippocampus, "accept_external"):
                    ep = brain.hippocampus.accept_external(signal, source=source)
                else:
                    ep = brain.hippocampus.store(signal.get("content", signal), tags=[sig_type], source=source)
                delivered["episode_id"] = ep.get("id")

        self.log.append(delivered)
        return delivered

    def status(self) -> Dict[str, Any]:
        return {"routes": self.routes, "delivered": len(self.log)}
