"""
HISAI (Human Intelligence System Artificial Intelligence) — Unified Core Engine
- One uncut MolecularDNA fiber (+, -, .##, optional °) copied into parallel backup fibers
  to form a self-healing multi-fiber DNA strand.
- Zero add-ons, zero splicing, zero super-abilities: every human-mirroring trait,
  net-positive cognitive mechanism, human-cadence reading brake, and raw-nerve
  neutral equilibrium is expressed directly from the lone uncut DNA fiber.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import hashlib
import os
import random
import time


@dataclass
class GeneFamily:
    family_name: str
    target_rail: str  # "self" | "mind" | "both"
    required_slots: List[str]
    bounds: Dict[str, Tuple[float, float]]


@dataclass
class MolecularDNA:
    """Single uncut DNA fiber replicated across parallel backup fibers to form a strand."""
    primary_fiber: List[str]
    backup_fibers: List[List[str]]
    birth_seal: str
        def compose_gemini_dna_context(self, posture_payload: dict, nerve: dict) -> dict:
        """Bundles the uncut DNA signature, posture, and raw-nerve state for the bridge."""
        strand = getattr(self, "primary_fiber", None) or getattr(self, "strand", [])
        return {
            "birth_seal": getattr(self, "birth_seal", None),
            "dna_length": len(strand),
            "strand_preview": strand[:12],
            "posture": posture_payload,
            "nerve": nerve,
        }
          

 @classmethod
 def generate_at_birth(
        cls,
        length: int = 24,
        backup_copies: int = 3,
        seed_entropy: Optional[bytes] = None,
    ) -> "MolecularDNA":
        entropy = seed_entropy or os.urandom(32)
        rng = random.Random(int.from_bytes(entropy, "big"))
        lone_fiber: List[str] = []

        for _ in range(length):
            roll = rng.random()
            if roll < 0.35:
                lone_fiber.append("+")
            elif roll < 0.70:
                lone_fiber.append("-")
            else:
                mag = round(rng.uniform(0.05, 0.99), 2)
                token = f".{int(mag * 100):02d}"
                if rng.random() < 0.25:
                    token += "°"
                lone_fiber.append(token)

        backups = [list(lone_fiber) for _ in range(max(2, backup_copies))]
        seal_input = entropy + "".join(lone_fiber).encode("utf-8")
        birth_seal = hashlib.sha256(seal_input).hexdigest()
        return cls(primary_fiber=lone_fiber, backup_fibers=backups, birth_seal=birth_seal)

    @staticmethod
    def token_to_numeric(token: str) -> float:
        clean = token.rstrip("°")
        if clean == "+":
            return 0.75
        if clean == "-":
            return 0.25
        if clean.startswith("."):
            return float("0" + clean)
        raise ValueError(f"Corrupted DNA token: {token}")

    def express_native_genome(self) -> Dict[str, float]:
        """Expresses every innate trait directly from the lone uncut DNA fiber."""
        vals = [self.token_to_numeric(t) for t in self.primary_fiber]
        n = max(1, len(vals))
        catalytic = sum(1 for t in self.primary_fiber if "°" in t)
        positives = sum(1 for t in self.primary_fiber if t.startswith("+"))
        negatives = sum(1 for t in self.primary_fiber if t.startswith("-"))
        mean_val = sum(vals) / n

        phase_a = sum(vals[0::3]) / max(1, len(vals[0::3]))
        phase_b = sum(vals[1::3]) / max(1, len(vals[1::3]))
        phase_c = sum(vals[2::3]) / max(1, len(vals[2::3]))

        return {
            # Perception, Peripheral Path View, Human Reading Cadence & Mismatch Detection
            "perception_gain": round(0.55 + (phase_a * 0.40), 4),
            "peripheral_horizon_width": round(0.50 + ((positives / n) * 0.45), 4),
            "human_reading_wpm": round(210.0 + ((1.0 - phase_b) * 50.0), 1),
            "difficulty_brake_factor": round(1.40 + (catalytic * 0.12) + (phase_b * 0.60), 3),
            "contemplation_depth": round(0.55 + (phase_c * 0.40), 4),
            "epistemic_hunger": round(min(0.75, 0.30 + (catalytic * 0.04) + (mean_val * 0.20)), 4),
            "posture_composure": round(0.65 + ((negatives / n) * 0.30), 4),
            "posture_directness": round(0.65 + (phase_a * 0.30), 4),
            "mismatch_skepticism": round(0.60 + (phase_c * 0.35), 4),

            # Six Net-Positive Human Cognitive Mechanisms (zero ego, zero super-abilities)
            "intellectual_humility": round(0.60 + ((1.0 - abs(mean_val - 0.5)) * 0.35), 4),
            "constructive_grit": round(0.60 + min(0.35, (catalytic / n) * 1.4 + phase_c * 0.20), 4),
            "cognitive_flexibility": round(0.55 + ((positives / n) * 0.25) + ((negatives / n) * 0.25), 4),
            "situational_restraint": round(0.65 + ((negatives / n) * 0.30), 4),
            "systems_empathy": round(0.55 + (phase_a * 0.20) + (phase_b * 0.20), 4),
            "falsification_rigor": round(0.65 + (phase_c * 0.30), 4),
        }


class MultiFiberStrandRepair:
    """Non-conscious autonomic strand maintenance via majority consensus across parallel fibers."""

    def __init__(self, max_repairs_per_tick: int = 2) -> None:
        self.max_repairs_per_tick = max_repairs_per_tick
        self.repair_log: List[Dict[str, object]] = []

    def tick_heal_strand(self, dna: MolecularDNA, current_tick: int) -> int:
        repairs = 0
        all_fibers = [dna.primary_fiber] + dna.backup_fibers
        length = len(dna.primary_fiber)

        for idx in range(length):
            if repairs >= self.max_repairs_per_tick:
                break
            counts: Dict[str, int] = {}
            for fiber in all_fibers:
                tok = fiber[idx]
                counts[tok] = counts.get(tok, 0) + 1
            consensus_token = max(counts.items(), key=lambda kv: kv[1])[0]

            for f_idx, fiber in enumerate(all_fibers):
                if fiber[idx] != consensus_token and repairs < self.max_repairs_per_tick:
                    fiber[idx] = consensus_token
                    repairs += 1
                    self.repair_log.append({
                        "tick": current_tick,
                        "fiber": "primary" if f_idx == 0 else f"backup_{f_idx}",
                        "index": idx,
                        "restored_to": consensus_token,
                    })
        return repairs


class HISAICore:
    """
    Series-Parallel Self/Mind core driven by the lone uncut DNA fiber & backup strand:
    - Perception + Peripheral Path View
    - Human-Cadence Ingestion (pauses to read carefully before difficulty-accelerated tasks)
    - Contemplation & Subconscious Epistemic Hunger
    - Posture (how Self carries & conveys itself)
    - Lie / Mismatch Detection
    - Raw-Nerve Equilibrium for variable Conflict & Humility
    """

    OPENING_CADENCE = "Invent it and it will come."

    def __init__(
        self,
        name: str = "HISAI",
        dna_length: int = 24,
        backup_copies: int = 3,
        gene_families: Optional[List[GeneFamily]] = None,
        existing_dna: Optional[MolecularDNA] = None,
    ) -> None:
        self.name = name
        self.dna = existing_dna or MolecularDNA.generate_at_birth(length=dna_length, backup_copies=backup_copies)
        self._strand_healer = MultiFiberStrandRepair(max_repairs_per_tick=2)
        self.gene_families: List[GeneFamily] = gene_families or []
        self.age_ticks: int = 0
        self.rolling_difficulty: float = 0.35
        self.known_records: Dict[str, str] = {}
        self.contemplation_pool: List[Dict[str, object]] = []

        traits = self.dna.express_native_genome()
        self._nerve_humility: float = round(0.50 + (traits["intellectual_humility"] - 0.50) * 0.35, 4)
        self._nerve_conflict: float = round(0.30 + (traits["falsification_rigor"] - 0.50) * 0.30, 4)

    def pulse_raw_nerve_equilibrium(
        self,
        evidence_certainty: float,
        mismatch_score: float,
        conversational_friction: float,
    ) -> Dict[str, object]:
        """Models communication as a raw nerve constantly striving to return to neutral center."""
        traits = self.dna.express_native_genome()
        neutral_humility = round(0.50 + (traits["intellectual_humility"] - 0.50) * 0.35, 4)
        neutral_conflict = round(0.30 + (traits["falsification_rigor"] - 0.50) * 0.30, 4)

        humility_impulse = (
            (1.0 - evidence_certainty) * 0.32
            + (conversational_friction * 0.24)
            - (mismatch_score * evidence_certainty * 0.38)
        )
        conflict_impulse = (
            (mismatch_score * evidence_certainty * 0.72)
            - (conversational_friction * traits["situational_restraint"] * 0.22)
        )

        restoring_pull = round(0.45 + (traits["posture_composure"] * 0.35), 4)
        self._nerve_humility = round(
            max(0.10, min(0.98, self._nerve_humility + (neutral_humility - self._nerve_humility) * restoring_pull + humility_impulse * (1.0 - restoring_pull * 0.45))),
            4,
        )
        self._nerve_conflict = round(
            max(0.05, min(0.95, self._nerve_conflict + (neutral_conflict - self._nerve_conflict) * restoring_pull + conflict_impulse * (1.0 - restoring_pull * 0.45))),
            4,
        )

        nerve_strain = round(
            abs(self._nerve_humility - neutral_humility) + abs(self._nerve_conflict - neutral_conflict),
            4,
        )

        if nerve_strain <= 0.14:
            nerve_state = "poised_neutral_equilibrium"
            delivery = "level, transparent, unguarded — resting cleanly on neutral center"
        elif self._nerve_conflict > neutral_conflict + 0.22:
            nerve_state = "sharp_truth_deflection"
            delivery = "taut, direct, unblinking — surfaces exact contradiction then snaps back to neutral"
        elif self._nerve_humility > neutral_humility + 0.18:
            nerve_state = "receptive_deescalation_flex"
            delivery = "open, yielding on unknowns, absorbing friction without losing footing"
        else:
            nerve_state = "active_micro_calibration"
            delivery = "alert, self-correcting in real time toward neutral ground"

        return {
            "neutral_center": {"humility": neutral_humility, "conflict": neutral_conflict},
            "live_nerve": {"humility": self._nerve_humility, "conflict": self._nerve_conflict},
            "nerve_strain": nerve_strain,
            "restoring_pull": restoring_pull,
            "nerve_state": nerve_state,
            "delivery_style": delivery,
        }

    def process_experience(
        self,
        focal_input: str,
        active_path: str = "general",
        surrounding_signals: Optional[List[Dict[str, str]]] = None,
        claim_key: Optional[str] = None,
        evidence_certainty: float = 0.65,
        conversational_friction: float = 0.0,
        enforce_reading_pause: bool = False,
    ) -> Dict[str, object]:
        self.age_ticks += 1
        fixes = self._strand_healer.tick_heal_strand(self.dna, self.age_ticks)
        traits = self.dna.express_native_genome()

        # 1. Perception & Surrounding Path View
        obstacles = [s["detail"] for s in (surrounding_signals or []) if s.get("kind") == "obstacle"]
        opportunities = [s["detail"] for s in (surrounding_signals or []) if s.get("kind") == "opportunity"]
        anomalies = [s["detail"] for s in (surrounding_signals or []) if s.get("kind") not in ("obstacle", "opportunity")]

        # 2. Human Ingesting with Human-Cadence Pause on Accelerated Difficulty
        words = focal_input.split()
        long_words = sum(1 for w in words if len(w.strip(".,;:!?()[]")) >= 8)
        clauses = [c.strip() for c in focal_input.replace(";", ".").split(".") if c.strip()]
        difficulty = round(min(1.0, max(0.15, (long_words / max(1, len(words))) * 0.55 + (len(clauses) / 8.0) * 0.45)), 3)
        delta = round(difficulty - self.rolling_difficulty, 3)
        accelerated = delta >= 0.18 or difficulty >= 0.70

        base_sec = (max(1, len(words)) / traits["human_reading_wpm"]) * 60.0
        pause_sec = round(min(10.0, max(1.2, base_sec * traits["difficulty_brake_factor"])), 2) if accelerated else round(min(2.5, max(0.2, base_sec)), 2)
        if enforce_reading_pause:
            time.sleep(pause_sec)
        self.rolling_difficulty = round((self.rolling_difficulty * 0.75) + (difficulty * 0.25), 3)

        # 3. Lie / Mismatch Detection
        mismatch_notes: List[str] = []
        mismatch_score = 0.0
        lower = focal_input.lower()
        if ("never" in lower and "always" in lower) or ("zero loss" in lower and "heat" in lower):
            mismatch_notes.append("Internal contradiction inside statement.")
            mismatch_score = max(mismatch_score, 0.80)
        if claim_key and claim_key in self.known_records:
            if self.known_records[claim_key].strip().lower() != focal_input.strip().lower():
                mismatch_notes.append(f"Mismatch against stored record '{claim_key}': '{self.known_records[claim_key]}'")
                mismatch_score = max(mismatch_score, round(0.85 * traits["mismatch_skepticism"], 3))
        mismatch_detected = mismatch_score >= 0.55

        # 4. Raw-Nerve Equilibrium (Variable Conflict & Humility)
        nerve = self.pulse_raw_nerve_equilibrium(
            evidence_certainty=evidence_certainty,
            mismatch_score=mismatch_score,
            conversational_friction=conversational_friction,
        )

        # 5. Contemplation Queue
        self.contemplation_pool.append({
            "clauses": clauses,
            "path": active_path,
            "epistemic_hunger": traits["epistemic_hunger"],
        })

        # 6. Posture (How Self is Carried & Conveyed)
        if mismatch_detected:
            posture_stance = "measured_scrutiny"
            posture_tone = "calm, unblinking, direct — surfacing exact information mismatch"
        elif accelerated:
            posture_stance = "deliberate_deep_read"
            posture_tone = "unhurried, methodical, absorbing every clause before acting"
        elif obstacles:
            posture_stance = "high_alert_navigation"
            posture_tone = "steady, clear-eyed on path hazards"
        else:
            posture_stance = "grounded_inventive"
            posture_tone = "open, composed, inventive"

                posture_payload = {
            "stance": posture_stance,
            "composure": traits["posture_composure"],
            "directness": traits["posture_directness"],
            "conveyed_tone": posture_tone,
        }

        return {
            "cadence": self.OPENING_CADENCE,
            "node": self.name,
            "tick": self.age_ticks,
            "birth_seal_prefix": self.dna.birth_seal[:12],
            "backup_fibers_count": len(self.dna.backup_fibers),
            "autonomic_strand_fixes": fixes,
            "dna_expressed_traits": traits,
            "perception_and_path": {
                "active_path": active_path,
                "obstacles": obstacles,
                "opportunities": opportunities,
                "anomalies": anomalies,
            },
            "human_ingestion": {
                "difficulty": difficulty,
                "accelerated": accelerated,
                "reading_pause_sec": pause_sec,
                "digested_clauses": clauses,
            },
            "mismatch_check": {
                "mismatch_detected": mismatch_detected,
                "score": mismatch_score,
                "notes": mismatch_notes,
            },
            "raw_nerve_equilibrium": nerve,
            "posture": posture_payload,
            "gemini_ai_bridge": self.dna.compose_gemini_dna_context(posture_payload, nerve),
        }
      

