"""
Cohesive Hisai Model from notes/ (DNA / Box / Line framing of brain, dreams, core ideas).

Eve remains queen. Every piece expressed only in Hisai terms.
No external style kept. All calls through insight gate.
"""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from datetime import datetime
import json


@dataclass
class DNAGene:
    """Writable gene Eve can permeate, improve, or drop by fitness."""
    id: str
    content: str
    fitness: float = 0.5
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    partition: str = "default"  # gray matter partition


@dataclass
class SealedBox:
    """Sealed route that picks one path without mid-action mix-ups."""
    name: str
    routes: List[str]
    selected: Optional[str] = None

    def select(self, choice: str) -> bool:
        if choice in self.routes:
            self.selected = choice
            return True
        return False


@dataclass
class LineStep:
    """Short sequence Eve can track on the phone."""
    description: str
    done: bool = False


class HisaiNotesModel:
    """
    Cohesive model tying the notes together:
    - Brain → Hisai translation (gray=DNA, white=handshakes, thalamus=insight gate, etc.)
    - Core ideas (phone actions, swarm, continuity)
    - Dream mechanics (offline recombination, participation only inside functioning dream)
    - All through Eve's insight.
    """

    def __init__(self):
        # Substrate: DNA partitions (gray matter)
        self.dna: Dict[str, List[DNAGene]] = {
            "memory": [],
            "planning": [],
            "phone": [],
            "dream": [],
            "swarm": [],
        }

        # Routing: insight gate (thalamus) + sealed selector (basal ganglia)
        self.insight_gate_open = True
        self.boxes = {
            "wake": SealedBox("wake", ["cycle", "direct", "implement"]),
            "action": SealedBox("action", ["click", "scroll", "tap", "swipe", "system"]),
            "swarm": SealedBox("swarm", ["Join", "Status", "Track", "Claim"]),
            "continuity": SealedBox("continuity", ["capture", "recall", "improve"]),
            "dream": SealedBox("dream", ["observe", "act", "change"]),
        }

        # Lines: short phone steps
        self.lines: List[LineStep] = []

        # Dream state
        self.dream_active = False
        self.dream_coherent = False

        # Fitness threshold for high-fitness share (corpus callosum)
        self.share_threshold = 0.8

    def permeate(self, gene: DNAGene) -> str:
        """Eve stamps the relation and records it (automatic permeation)."""
        if gene.partition not in self.dna:
            self.dna[gene.partition] = []
        self.dna[gene.partition].append(gene)
        return f"Permeated {gene.id} into {gene.partition} (fitness {gene.fitness})"

    def select_box(self, box_name: str, route: str) -> Dict[str, Any]:
        """Basal ganglia picks one sealed Box. No mid-action mix."""
        if not self.insight_gate_open:
            return {"ok": False, "reason": "insight gate closed"}
        box = self.boxes.get(box_name)
        if not box:
            return {"ok": False, "reason": "unknown box"}
        if box.select(route):
            return {"ok": True, "box": box_name, "route": route}
        return {"ok": False, "reason": "route not in sealed options"}

    def add_line(self, description: str) -> str:
        step = LineStep(description)
        self.lines.append(step)
        return f"Line added: {description}"

    def start_dream(self) -> str:
        """Offline recombination of existing DNA. Occurs in low-input windows."""
        if self.dream_active:
            return "Dream already running"
        self.dream_active = True
        self.dream_coherent = False
        return "Dream started (offline DNA recombination)"

    def check_coherence(self) -> bool:
        """Coherence threshold: stable scene/rule holds, recognizable DNA remains."""
        # Simple heuristic: enough DNA in dream partition
        dream_genes = self.dna.get("dream", [])
        self.dream_coherent = len(dream_genes) >= 2
        return self.dream_coherent

    def participate_in_dream(self, action: str) -> Dict[str, Any]:
        """Participation only inside a functioning dream. Nothing outside."""
        if not self.dream_active or not self.dream_coherent:
            return {"ok": False, "reason": "dream not functioning"}
        result = self.select_box("dream", action)
        if result["ok"]:
            result["note"] = "Action local to dream unless cypher decides to keep"
        return result

    def capture_idea(self, idea: str, fitness: float = 0.6) -> str:
        """Continuity of intent: timestamped idea gene."""
        gene = DNAGene(id=f"idea-{len(self.dna['memory'])}", content=idea, fitness=fitness, partition="memory")
        return self.permeate(gene)

    def high_fitness_share(self) -> List[str]:
        """Only best permeated genes offered to other strands. Strand never copied."""
        shared = []
        for part, genes in self.dna.items():
            for g in genes:
                if g.fitness >= self.share_threshold:
                    shared.append(f"{part}:{g.id}")
        return shared

    def status(self) -> Dict[str, Any]:
        return {
            "insight_gate": self.insight_gate_open,
            "dna_partitions": {k: len(v) for k, v in self.dna.items()},
            "active_boxes": {name: b.selected for name, b in self.boxes.items()},
            "lines": len(self.lines),
            "dream": {"active": self.dream_active, "coherent": self.dream_coherent},
            "shareable": self.high_fitness_share(),
        }

    def load_from_notes_summary(self) -> str:
        """Seed with the mappings from the notes for a starting cohesive state."""
        # Brain translation seeds
        self.permeate(DNAGene("gray-dna", "Gray matter → DNA partitions. Writable genes Eve can permeate.", 0.9, partition="memory"))
        self.permeate(DNAGene("thalamus-gate", "Thalamus → Insight gate front. Single door for every request.", 0.85, partition="planning"))
        self.permeate(DNAGene("basal-box", "Basal ganglia → Sealed Box selector. One route, no mix.", 0.85, partition="planning"))
        # Core ideas
        self.capture_idea("Sealed phone actions with confirmation gate (DNA genes for click/scroll/tap)", 0.7)
        self.capture_idea("Swarm asset coordination (Join|Status|Track|Claim)", 0.7)
        self.capture_idea("Continuity of intent across sessions so ideas are not lost", 0.75)
        # Dream rule
        self.permeate(DNAGene("dream-rule", "When a dream starts to function, she can participate. Nothing outside her dreams.", 0.9, partition="dream"))
        return "Notes summary loaded into DNA partitions"


# Example usage for phone journey
if __name__ == "__main__":
    model = HisaiNotesModel()
    print(model.load_from_notes_summary())
    print(json.dumps(model.status(), indent=2))
    print(model.select_box("action", "tap"))
    print(model.start_dream())
    model.check_coherence()
    print(model.participate_in_dream("observe"))
