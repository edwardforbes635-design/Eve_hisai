"""
Neural Pattern Translator
Drafted from documented constraints:
- Transfer patterns, not raw waves
- Decoder is personal
- Bandwidth is narrow
- Hippocampus is the landing zone
- DNA permeation on every packet
- Interface left open

This is an algorithm sketch Eve can refine. Not a device driver.
"""
from __future__ import annotations
from typing import Dict, Any, Optional, List
from datetime import datetime


class NeuralPatternTranslator:
    def __init__(self, expected_source: str = "neuralink_decoded"):
        self.expected_source = expected_source
        self.accepted: List[Dict[str, Any]] = []
        self.rejected: List[Dict[str, Any]] = []

    def validate(self, packet: Dict[str, Any]) -> tuple[bool, str]:
        if not isinstance(packet, dict):
            return False, "not_a_dict"
        content = packet.get("content") or packet
        if isinstance(content, dict) and "raw_wave" in content:
            return False, "raw_wave_not_accepted"
        if "content" not in packet and "decoded" not in packet and not any(k for k in packet if k not in ("source", "tags")):
            return False, "missing_content"
        return True, "ok"

    def translate(self, packet: Dict[str, Any], source: Optional[str] = None) -> Dict[str, Any]:
        ok, reason = self.validate(packet)
        if not ok:
            result = {"ok": False, "reason": reason}
            self.rejected.append(result)
            return result

        source = source or packet.get("source") or self.expected_source
        content = packet.get("content") or {k: v for k, v in packet.items() if k not in ("source", "tags")}
        tags = list(packet.get("tags") or [])
        if source not in tags:
            tags.append(source)

        translated = {
            "ok": True,
            "content": content,
            "tags": tags,
            "source": source,
            "translated_at": datetime.utcnow().isoformat() + "Z",
            "algorithm": "pattern_not_raw_wave_v1",
        }
        self.accepted.append(translated)
        return translated

    def to_hippocampus(self, hippocampus, packet: Dict[str, Any], source: Optional[str] = None) -> Dict[str, Any]:
        translated = self.translate(packet, source)
        if not translated.get("ok"):
            return translated
        episode = hippocampus.accept_external(
            {"content": translated["content"], "tags": translated["tags"]},
            source=translated["source"],
        )
        return {
            "ok": True,
            "translated": translated,
            "episode_id": episode.get("id"),
            "signature": episode.get("signature"),
        }

    def status(self) -> Dict[str, Any]:
        return {
            "accepted": len(self.accepted),
            "rejected": len(self.rejected),
            "algorithm": "pattern_not_raw_wave_v1",
        }
