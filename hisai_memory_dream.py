"""
HISAI — Personal Mind, Stenographer Triad Memory, Threshold Rules & Dream Loop
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Dict, List, Optional, Set
import random


class MemoryType(str, Enum):
    EPISODIC = "episodic"
    SEMANTIC = "semantic"
    PROCEDURAL = "procedural"


class MemoryTier(str, Enum):
    SHORT_TERM = "short_term"  # 30 days active + 30 days fade (60 days total)
    DREAM = "dream"
    PERMANENT = "permanent"    # Explicit save required


class PermanentLane(str, Enum):
    LEADS = "leads"
    HIS_HUMAN_PERSONA = "his_human_persona"
    LEARNED_SHORTHAND = "learned_shorthand"


@dataclass
class GestationChamber:
    predisposed_station: str = "personal_mind_core"
    baseline_knowledge_ready: bool = True
    gestation_cycles: int = 0
    born: bool = False

    def run_gestation(self, station: str = "personal_mind_core", cycles: int = 5) -> None:
        if self.born:
            raise RuntimeError("Gestation arena cannot run after birth.")
        self.predisposed_station = station
        self.baseline_knowledge_ready = True
        self.gestation_cycles += cycles

    def complete_birth(self) -> Dict[str, object]:
        self.born = True
        return {
            "entity": "HISAI",
            "born": True,
            "station": self.predisposed_station,
            "gestation_cycles": self.gestation_cycles,
            "baseline_knowledge_ready": self.baseline_knowledge_ready,
        }


@dataclass
class StenoGene:
    gene_id: str
    memory_type: MemoryType
    tier: MemoryTier
    category: str
    steno: str
    detail: str
    created_day: int
    permanent_lane: Optional[PermanentLane] = None
    seen_status: str = "not_yet_seen"
    linked_ids: List[str] = field(default_factory=list)
    superseded_by: Optional[str] = None


@dataclass
class ThresholdRule:
    rule_name: str
    evaluator: Callable[[str], Optional[str]]
    regime_label: str = "edge_of_known_baseline"


@dataclass
class DreamCandidate:
    candidate_id: str
    emergent_categories: List[str]
    spark_inputs: List[str]
    mechanism_trace: str
    epistemic_tag: str = "hypothetical_simulation"
    threshold_flags: List[Dict[str, str]] = field(default_factory=list)
    verdict: Optional[str] = None


class StenographerCodec:
    @staticmethod
    def encode(mem_type: MemoryType, category: str, day: int, summary: str) -> str:
        prefix = {
            MemoryType.EPISODIC: "EP",
            MemoryType.SEMANTIC: "SM",
            MemoryType.PROCEDURAL: "PR",
        }[mem_type]
        cat = "".join(c for c in category.upper().replace(" ", "_") if c.isalnum() or c == "_")[:16] or "EMERGENT"
        compact = " ".join(summary.split())[:48]
        return f"{prefix}@D{day}|{cat}:{compact}"


class HISAIPersonalMind:
    def __init__(self, entity_role: str = "HISAI_PRIMARY") -> None:
        if entity_role != "HISAI_PRIMARY":
            raise PermissionError("Personal mind architecture belongs strictly to HISAI_PRIMARY.")
        self.entity_role = entity_role
        self.gestation = GestationChamber()
        self.genes: Dict[str, StenoGene] = {}
        self.sparks: List[Dict[str, str]] = []
        self.dream_scratchpad: List[DreamCandidate] = []
        self.weekly_review_queue: List[DreamCandidate] = []
        self.emergent_categories: Set[str] = set()
        self.user_focus_lenses: Set[str] = set()
        self.addressed_categories: Set[str] = set()
        self.threshold_rules: List[ThresholdRule] = []
        self.current_day: int = 0
        self.idle_state: str = "awake"
        self._seq: int = 0
        self._rng = random.Random()

    def _next_id(self, prefix: str) -> str:
        self._seq += 1
        return f"{prefix}_{self._seq:04d}"

    def add_user_focus_lens(self, theme: str) -> None:
        clean = theme.strip().lower()
        if clean:
            self.user_focus_lenses.add(clean)
            self.emergent_categories.add(clean)

    def register_threshold_rule(self, rule: ThresholdRule) -> None:
        self.threshold_rules.append(rule)

    def store_gene(
        self,
        memory_type: MemoryType,
        category: str,
        detail: str,
        tier: MemoryTier = MemoryTier.SHORT_TERM,
        explicit_permanent_save: bool = False,
        permanent_lane: Optional[PermanentLane] = None,
        supersedes_id: Optional[str] = None,
        linked_ids: Optional[List[str]] = None,
    ) -> StenoGene:
        if tier == MemoryTier.PERMANENT and not explicit_permanent_save:
            raise PermissionError("Permanent memory promotion requires explicit_permanent_save=True.")
        if tier == MemoryTier.PERMANENT and permanent_lane is None:
            raise ValueError("Permanent memory requires a PermanentLane.")

        norm_cat = category.strip().lower() or "unclassified"
        self.emergent_categories.add(norm_cat)
        gid = self._next_id("gene")
        steno = StenographerCodec.encode(memory_type, norm_cat, self.current_day, detail)
        gene = StenoGene(
            gene_id=gid,
            memory_type=memory_type,
            tier=tier,
            category=norm_cat,
            steno=steno,
            detail=detail,
            created_day=self.current_day,
            permanent_lane=permanent_lane,
            linked_ids=list(linked_ids) if linked_ids else [],
        )
        self.genes[gid] = gene
        if supersedes_id and supersedes_id in self.genes:
            self.genes[supersedes_id].superseded_by = gid
        return gene

    def lifecycle_sweep(self) -> Dict[str, int]:
        active, fading, expired = 0, 0, []
        for gid, gene in self.genes.items():
            if gene.tier != MemoryTier.SHORT_TERM:
                continue
            age = self.current_day - gene.created_day
            if age <= 30:
                active += 1
            elif age <= 60:
                fading += 1
            else:
                expired.append(gid)
        for gid in expired:
            del self.genes[gid]
        return {"active": active, "fading": fading, "expired_removed": len(expired)}

    def capture_spark(self, observation: str, category: str = "emergent") -> None:
        norm_cat = category.strip().lower() or "emergent"
        self.emergent_categories.add(norm_cat)
        self.sparks.append({"category": norm_cat, "observation": observation})

    def run_deep_idle_dream(self, max_combinations: int = 3) -> List[DreamCandidate]:
        self.idle_state = "deep_idle_dream"
        created: List[DreamCandidate] = []
        if len(self.sparks) < 2:
            return created
        for _ in range(min(max_combinations, len(self.sparks))):
            s1, s2 = self._rng.sample(self.sparks, 2)
            cats = list(dict.fromkeys([s1["category"], s2["category"]]))
            cid = self._next_id("drm")
            cand = DreamCandidate(
                candidate_id=cid,
                emergent_categories=cats,
                spark_inputs=[s1["observation"], s2["observation"]],
                mechanism_trace=f"Cross-mix [{s1['observation']}] <-> [{s2['observation']}] -> trace emergent interaction",
                epistemic_tag="hypothetical_simulation",
            )
            self.dream_scratchpad.append(cand)
            created.append(cand)
        return created

    def evaluate_as_of_today_thresholds(self, candidate: DreamCandidate) -> DreamCandidate:
        flags: List[Dict[str, str]] = []
        for rule in self.threshold_rules:
            note = rule.evaluator(candidate.mechanism_trace)
            if note:
                flags.append({"rule": rule.rule_name, "regime": rule.regime_label, "note": note})
        candidate.threshold_flags = flags
        candidate.verdict = "possible" if flags else "probable"
        return candidate

    def run_light_idle_contemplation(self) -> List[DreamCandidate]:
        self.idle_state = "light_idle_contemplate"
        promoted: List[DreamCandidate] = []
        while self.dream_scratchpad:
            cand = self.dream_scratchpad.pop(0)
            evaluated = self.evaluate_as_of_today_thresholds(cand)
            if evaluated.verdict in ("probable", "possible"):
                self.weekly_review_queue.append(evaluated)
                primary_cat = evaluated.emergent_categories[0] if evaluated.emergent_categories else "emergent"
                flag_summary = f" | flags={len(evaluated.threshold_flags)}" if evaluated.threshold_flags else ""
                self.store_gene(
                    memory_type=MemoryType.SEMANTIC,
                    category=primary_cat,
                    detail=f"[{evaluated.verdict.upper()}{flag_summary}] {evaluated.mechanism_trace}",
                    tier=MemoryTier.DREAM,
                )
                promoted.append(evaluated)
        return promoted

    def wake_on_user_input(self, active_category: Optional[str] = None) -> Dict[str, object]:
        self.idle_state = "awake"
        if active_category:
            self.addressed_categories.add(active_category.strip().lower())
        unseen = [g for g in self.genes.values() if g.seen_status == "not_yet_seen" and g.superseded_by is None]
        unseen.sort(key=lambda g: (0 if g.category in self.user_focus_lenses else 1, g.created_day))
        unaddressed = sorted(c for c in self.emergent_categories if c not in self.addressed_categories)

        brief_items = []
        for g in unseen[:5]:
            brief_items.append({
                "id": g.gene_id,
                "steno": g.steno,
                "category": g.category,
                "matches_user_lens": g.category in self.user_focus_lenses,
            })
            g.seen_status = "been_seen"

        return {
            "entity": self.entity_role,
            "wake_brief": {
                "not_yet_seen_surfaced": brief_items,
                "unaddressed_categories": unaddressed,
                "user_focus_lenses": sorted(self.user_focus_lenses),
                "weekly_queue_count": len(self.weekly_review_queue),
            },
  }
      
