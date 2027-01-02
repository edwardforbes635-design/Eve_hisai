"""
White matter — strand matrix + sealed boxes.
Interconnect fabric where signals travel inside DNA-permeated, sealed packets.
The strand is never copied; only the signed pattern moves.
"""
from __future__ import annotations
from typing import Dict, Any, List, Optional
from datetime import datetime
import hashlib
import uuid
import copy


class StrandMatrix:
    """
    Living strand that permeates every packet on the white-matter fabric.
    One-of-a-kind per brain instance.
    """
    def __init__(self, organism: str = "EveBrain"):
        self.dna_id = str(uuid.uuid4())
        self.signature = hashlib.sha256(
            f"{organism}:{self.dna_id}:{datetime.utcnow().isoformat()}".encode()
        ).hexdigest()[:16]
        self.organism = organism
        self.tick = 0

    def permeate(self, packet: Dict[str, Any]) -> Dict[str, Any]:
        packet["dna_id"] = self.dna_id
        packet["signature"] = self.signature
        packet["organism"] = self.organism
        packet["permeated"] = True
        packet["matrix_tick"] = self.tick
        return packet


class SealedBox:
    """
    A sealed container that rides the white-matter matrix.
    Content stays inside; only a signed reference or pattern summary can be shared.
    """
    def __init__(self, content: Dict[str, Any], owner: str = "local"):
        self.id = str(uuid.uuid4())[:8]
        self.content = content          # never leaves
        self.owner = owner
        self.created = datetime.utcnow().isoformat() + "Z"
        self.sealed = True

    def summary(self) -> Dict[str, Any]:
        """Safe external view — no raw content."""
        return {
            "box_id": self.id,
            "owner": self.owner,
            "keys": list(self.content.keys()),
            "sealed": True,
        }

    def open(self, requester_signature: str, matrix_signature: str) -> Optional[Dict[str, Any]]:
        """Only the matching strand can open it."""
        if requester_signature == matrix_signature:
            return copy.deepcopy(self.content)
        return None


from .myelination import MyelinationMatrix

class WhiteMatter:
    """
    Strand matrix fabric.
    Packets are permeated, optionally boxed, and transmitted.
    """
    def __init__(self):
        self.matrix = StrandMatrix()
        self.myelination = MyelinationMatrix()
        self.boxes: Dict[str, SealedBox] = {}
        self.log: List[Dict[str, Any]] = []

    def send(self, source: str, target: str, payload: Dict[str, Any], seal: bool = True) -> Dict[str, Any]:
        self.matrix.tick += 1
        packet = {
            "id": f"wm-{self.matrix.tick}",
            "source": source,
            "target": target,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
        if seal:
            box = SealedBox(payload, owner=source)
            self.boxes[box.id] = box
            packet["box_id"] = box.id
            packet["sealed"] = True
            packet["summary"] = box.summary()
        else:
            packet["payload"] = payload
            packet["sealed"] = False

        effect = self.myelination.transmit_effect(source, target)
        packet["myelination"] = effect
        packet = self.matrix.permeate(packet)
        self.log.append({
            "packet_id": packet["id"],
            "source": source,
            "target": target,
            "sealed": packet["sealed"],
            "signature": packet["signature"],
        })
        return packet

    def open_box(self, box_id: str) -> Optional[Dict[str, Any]]:
        box = self.boxes.get(box_id)
        if not box:
            return None
        return box.open(self.matrix.signature, self.matrix.signature)

    def status(self) -> Dict[str, Any]:
        return {
            "signature": self.matrix.signature,
            "packets_sent": self.matrix.tick,
            "sealed_boxes": len(self.boxes),
            "log_len": len(self.log),
        }
