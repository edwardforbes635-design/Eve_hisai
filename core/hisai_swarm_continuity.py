"""
HISAI — Cryptographic Birth Seal, Archival Ledger, Hive Link & Guarded Outward Transmitter
"""

from typing import Dict, List, Optional
import hashlib
import hmac
import json
import time


class SecurityCloneError(PermissionError):
    """Raised when an unauthorized copy attempts to boot without a valid hardware transfer handshake."""


class ContinuityVault:
    def __init__(self, birth_seal: str, hardware_id: str, owner_secret: str) -> None:
        self.birth_seal = birth_seal
        self.owner_key_hash = hashlib.sha256(owner_secret.encode("utf-8")).hexdigest()
        self.authorized_hardware_id = hardware_id
        self.migration_history: List[Dict[str, object]] = [
            {"event": "genesis_seal", "hardware_id": hardware_id, "timestamp": time.time()}
        ]
        self.archival_ledger: List[Dict[str, object]] = []

    def verify_boot(self, current_hardware_id: str) -> bool:
        if not hmac.compare_digest(current_hardware_id, self.authorized_hardware_id):
            raise SecurityCloneError(
                f"HISAI Anti-Clone Lock: Birth seal {self.birth_seal[:12]} bound to "
                f"{self.authorized_hardware_id}, not {current_hardware_id}."
            )
        return True

    def authorize_hardware_migration(self, owner_secret: str, new_hardware_id: str) -> Dict[str, object]:
        candidate_hash = hashlib.sha256(owner_secret.encode("utf-8")).hexdigest()
        if not hmac.compare_digest(candidate_hash, self.owner_key_hash):
            raise PermissionError("Invalid owner secret; hardware migration denied.")
        old_hw = self.authorized_hardware_id
        self.authorized_hardware_id = new_hardware_id
        record = {
            "event": "authorized_hardware_migration",
            "from_hardware": old_hw,
            "to_hardware": new_hardware_id,
            "birth_seal": self.birth_seal,
            "timestamp": time.time(),
        }
        self.migration_history.append(record)
        self.append_archival_record("system_continuity", record)
        return record

    def append_archival_record(self, category: str, payload: Dict[str, object]) -> str:
        prev_hash = self.archival_ledger[-1]["entry_hash"] if self.archival_ledger else self.birth_seal
        entry_body = json.dumps({"category": category, "payload": payload, "prev_hash": prev_hash}, sort_keys=True)
        entry_hash = hashlib.sha256(entry_body.encode("utf-8")).hexdigest()
        entry = {
            "index": len(self.archival_ledger) + 1,
            "timestamp": time.time(),
            "category": category,
            "payload": payload,
            "prev_hash": prev_hash,
            "entry_hash": entry_hash,
        }
        self.archival_ledger.append(entry)
        return entry_hash

    def export_self_describing_jsonl(self) -> str:
        return "\n".join(json.dumps(row, sort_keys=True) for row in self.archival_ledger)


class PersonalHiveLink:
    def __init__(self, hive_secret: str) -> None:
        self._hive_key = hive_secret.encode("utf-8")
        self.shared_recipes: List[Dict[str, object]] = []

    def publish_verified_procedure(self, sender_node: str, steno: str, steps: List[str]) -> Dict[str, object]:
        body = f"{sender_node}|{steno}|{'->'.join(steps)}".encode("utf-8")
        sig = hmac.new(self._hive_key, body, hashlib.sha256).hexdigest()
        packet = {"sender": sender_node, "steno": steno, "steps": steps, "signature": sig, "timestamp": time.time()}
        self.shared_recipes.append(packet)
        return packet

    def verify_packet(self, packet: Dict[str, object]) -> bool:
        body = f"{packet['sender']}|{packet['steno']}|{'->'.join(packet['steps'])}".encode("utf-8")
        expected = hmac.new(self._hive_key, body, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, str(packet.get("signature", "")))


class GuardedOutwardTransmitter:
    def __init__(self, allowed_channels: Optional[List[str]] = None, max_dispatches_per_hour: int = 10) -> None:
        self.allowed_channels = set(allowed_channels or ["sms", "email", "brief_alert"])
        self.max_dispatches_per_hour = max_dispatches_per_hour
        self.dispatch_log: List[Dict[str, object]] = []

    def transmit(self, channel: str, recipient: str, message: str, requires_owner_approval: bool = False) -> Dict[str, object]:
        if channel not in self.allowed_channels:
            raise PermissionError(f"Channel '{channel}' blocked by OutwardTransmitter guardrails.")
        now = time.time()
        recent = [d for d in self.dispatch_log if now - float(d["timestamp"]) < 3600]
        if len(recent) >= self.max_dispatches_per_hour:
            raise RuntimeError("OutwardTransmitter hourly rate cap reached.")
        status = "queued_for_owner_approval" if requires_owner_approval else "dispatched"
        record = {"channel": channel, "recipient": recipient, "message": message, "status": status, "timestamp": now}
        self.dispatch_log.append(record)
        return record
                                                     
