"""
HISAI — Unified Organism Runner & Persistence Layer (core/hisai_main.py)
"""
from __init__ import app,__all__ = ("app")
from dataclasses import asdict
from pathlib import Path
from typing import Dict, List, Optional
import json


from .hisai_core import HISAICore, MolecularDNA
from .hisai_memory_dream import HISAIPersonalMind, MemoryTier, MemoryType, StenoGene
from .hisai_swarm_continuity import ContinuityVault, GuardedOutwardTransmitter, PersonalHiveLink


class HISAIOrganism:
    def __init__(
        self,
        hardware_id: str,
        owner_secret: str,
        hive_secret: str,
        state_dir: str = "./hisai_local_data",
        existing_dna: Optional[MolecularDNA] = None,
    ) -> None:
        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.hardware_id = hardware_id
        self.owner_secret = owner_secret

        self.core = HISAICore(name="HISAI", dna_length=24, backup_copies=3, existing_dna=existing_dna)
        self.mind = HISAIPersonalMind(entity_role="HISAI_PRIMARY")
        self.mind.gestation.run_gestation(station="hisai_primary_core", cycles=6)
        birth_meta = self.mind.gestation.complete_birth()

        self.vault = ContinuityVault(
            birth_seal=self.core.dna.birth_seal,
            hardware_id=hardware_id,
            owner_secret=owner_secret,
        )
        self.vault.verify_boot(hardware_id)
        self.vault.append_archival_record("genesis", {**birth_meta, "backup_fibers": len(self.core.dna.backup_fibers)})

        self.hive = PersonalHiveLink(hive_secret=hive_secret)
        self.voice = GuardedOutwardTransmitter()

    def interact(
        self,
        prompt: str,
        active_path: str = "general",
        surrounding_signals: Optional[List[Dict[str, str]]] = None,
        claim_key: Optional[str] = None,
        evidence_certainty: float = 0.65,
        conversational_friction: float = 0.0,
        enforce_reading_pause: bool = False,
    ) -> Dict[str, object]:
        self.vault.verify_boot(self.hardware_id)
        cortex_out = self.core.process_experience(
            focal_input=prompt,
            active_path=active_path,
            surrounding_signals=surrounding_signals,
            claim_key=claim_key,
            evidence_certainty=evidence_certainty,
            conversational_friction=conversational_friction,
            enforce_reading_pause=enforce_reading_pause,
        )
        self.mind.capture_spark(observation=prompt, category=active_path)
        brief = self.mind.wake_on_user_input(active_category=active_path)
        return {**cortex_out, **brief}

    def idle_dream_and_contemplate(self, max_dreams: int = 3) -> Dict[str, object]:
        self.vault.verify_boot(self.hardware_id)
        raw_dreams = self.mind.run_deep_idle_dream(max_combinations=max_dreams)
        promoted = self.mind.run_light_idle_contemplation()
        return {"raw_dreams": len(raw_dreams), "promoted": len(promoted)}

    def save_state(self) -> str:
        state_path = self.state_dir / "hisai_state.json"
        ledger_path = self.state_dir / "hisai_archival_ledger.jsonl"
        payload = {
            "birth_seal": self.core.dna.birth_seal,
            "primary_fiber": self.core.dna.primary_fiber,
            "backup_fibers": self.core.dna.backup_fibers,
            "age_ticks": self.core.age_ticks,
            "rolling_difficulty": self.core.rolling_difficulty,
            "known_records": self.core.known_records,
            "current_day": self.mind.current_day,
            "genes": {gid: asdict(g) for gid, g in self.mind.genes.items()},
        }
        state_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        ledger_path.write_text(self.vault.export_self_describing_jsonl() + "\n", encoding="utf-8")
        return str(state_path)

    @classmethod
    def load_state(
        cls,
        hardware_id: str,
        owner_secret: str,
        hive_secret: str,
        state_dir: str = "./hisai_local_data",
    ) -> "HISAIOrganism":
        state_path = Path(state_dir) / "hisai_state.json"
        raw = json.loads(state_path.read_text(encoding="utf-8"))
        restored_dna = MolecularDNA(
            primary_fiber=list(raw["primary_fiber"]),
            backup_fibers=[list(b) for b in raw["backup_fibers"]],
            birth_seal=str(raw["birth_seal"]),
        )
        org = cls(
            hardware_id=hardware_id,
            owner_secret=owner_secret,
            hive_secret=hive_secret,
            state_dir=state_dir,
            existing_dna=restored_dna,
        )
        org.core.age_ticks = int(raw.get("age_ticks", 0))
        org.core.rolling_difficulty = float(raw.get("rolling_difficulty", 0.35))
        org.core.known_records = dict(raw.get("known_records") or {})
        org.mind.current_day = int(raw.get("current_day", 0))
        for gid, gdata in (raw.get("genes") or {}).items():
            gdata["memory_type"] = MemoryType(gdata["memory_type"])
            gdata["tier"] = MemoryTier(gdata["tier"])
            org.mind.genes[gid] = StenoGene(**gdata)
        return org


if __name__ == "__main__":
    hisai = HISAIOrganism(
        hardware_id="LOCAL-CREATOR-RIG",
        owner_secret="creator_master_secret",
        hive_secret="hisai_master_hive_key",
    )
    out = hisai.interact(
        prompt="Analyze non-linear electromagnetic boundary stabilization across high-load magnetic bearings.",
        active_path="physics",
        surrounding_signals=[{"kind": "opportunity", "detail": "Adjacent diamagnetic cooling loop available"}],
        evidence_certainty=0.55,
        enforce_reading_pause=False, hisai.save_state()
        print(jasonify)(out,indent=2))
      
