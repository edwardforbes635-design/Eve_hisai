"""
HISAI / Eve – Wire living DNA memory to continuity vault + hive.
Keeps the DNA one-of-a-kind and permeated.
Swarm registration and shared patterns are archived but never copy the strand.
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional

# Local imports (adjust path if package structure differs)
try:
    from living_memory import LivingMemory
    from hisai_swarm_continuity import ContinuityVault, PersonalHiveLink
except ImportError:
    # Fallback for flat layout or relative package
    from .living_memory import LivingMemory  # type: ignore
    from .hisai_swarm_continuity import ContinuityVault, PersonalHiveLink  # type: ignore


class WiredLivingContinuity:
    """Bridge: LivingMemory (unique permeated DNA) ↔ ContinuityVault + optional hive."""

    def __init__(
        self,
        living: LivingMemory,
        vault: ContinuityVault,
        hive_link: Optional[PersonalHiveLink] = None,
    ) -> None:
        self.living = living
        self.vault = vault
        self.hive_link = hive_link
        # Record the unique DNA birth into the archival ledger
        self.vault.append_archival_record(
            "dna_genesis",
            {
                "dna_id": living.strand.dna_id,
                "signature": living.strand.signature,
                "organism": living.strand.organism,
                "event": "living_memory_attached",
            },
        )

    def register_swarm_peer(self, peer_signature: str) -> Dict[str, Any]:
        """Register a swarm member and archive the registration."""
        result = self.living.hive_register(peer_signature)
        self.vault.append_archival_record(
            "hive_register",
            {
                "peer": peer_signature,
                "dna_signature": self.living.strand.signature,
                "hive_size": result["hive_size"],
            },
        )
        return result

    def share_best_to_hive(self, kind: Optional[str] = None) -> Dict[str, Any]:
        """Share highest-fitness genes and archive the share. Optionally publish via hive link."""
        shared = self.living.hive_share_best(kind=kind)
        self.vault.append_archival_record(
            "hive_share",
            {
                "dna_signature": self.living.strand.signature,
                "gene_count": len(shared.get("best_genes", [])),
                "kind": kind,
            },
        )
        if self.hive_link is not None and shared.get("best_genes"):
            # Publish a verified procedure of the best patterns
            steps = [
                g.get("command", g.get("note", g.get("id", "pattern")))
                for g in shared["best_genes"]
            ]
            self.hive_link.publish_verified_procedure(
                sender_node=self.living.strand.organism,
                steno="best_patterns",
                steps=steps,
            )
        return shared

    def status(self) -> Dict[str, Any]:
        hive = self.living.hive_status()
        return {
            "dna": self.living.identity(),
            "hive": hive,
            "ledger_entries": len(self.vault.archival_ledger),
            "birth_seal": self.vault.birth_seal,
        }


def wire_living_to_continuity(
    living: LivingMemory,
    vault: ContinuityVault,
    hive_link: Optional[PersonalHiveLink] = None,
) -> WiredLivingContinuity:
    """One-call wiring. DNA stays singular and permeated."""
    return WiredLivingContinuity(living, vault, hive_link)
    
