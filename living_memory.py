"""
HISAI / Eve — Living DNA Memory
One-of-a-kind, permeated DNA.
The strand is unique to this organism and is woven into every gene and every action.
"""
from __future__ import annotations
from typing import Dict, Any, List, Optional
from datetime import datetime
import copy
import random
import hashlib
import uuid


class LivingStrand:
    """One-of-a-kind living DNA strand. Permeated into every gene."""

    def __init__(self, organism_name: str = "Eve", max_genes: int = 32) -> None:
        # Unique identity — one of a kind
        self.dna_id: str = str(uuid.uuid4())
        self.signature: str = hashlib.sha256(
            f"{organism_name}:{self.dna_id}:{datetime.utcnow().isoformat()}".encode()
        ).hexdigest()[:16]
        self.organism: str = organism_name
        self.tick: int = 0
        self.genes: List[Dict[str, Any]] = []
        self.max_genes = max_genes
        self.fitness: Dict[str, float] = {}

    def permeate(self, gene: Dict[str, Any]) -> Dict[str, Any]:
        """Weave the unique DNA signature into the gene so it is permeated."""
        gene["dna_id"] = self.dna_id
        gene["signature"] = self.signature
        gene["organism"] = self.organism
        gene["permeated"] = True
        return gene

    def append_gene(self, gene: Dict[str, Any]) -> Dict[str, Any]:
        """Add a gene and permeate the unique DNA into it."""
        self.tick += 1
        gene = self.permeate({
            "id": f"{self.signature[:4]}-g{self.tick}",
            "tick": self.tick,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "fitness": 0.5,
            **gene,
        })
        self.genes.append(gene)
        self.fitness[gene["id"]] = gene["fitness"]
        if len(self.genes) > self.max_genes:
            weakest = min(self.genes, key=lambda g: self.fitness.get(g["id"], 0))
            self.genes.remove(weakest)
            self.fitness.pop(weakest["id"], None)
        return gene

    def adapt(self, gene_id: str, delta: float = 0.1) -> Optional[Dict[str, Any]]:
        for g in self.genes:
            if g["id"] == gene_id:
                new_fit = max(0.0, min(1.0, self.fitness.get(gene_id, 0.5) + delta))
                self.fitness[gene_id] = new_fit
                g["fitness"] = new_fit
                g["last_adapted"] = datetime.utcnow().isoformat() + "Z"
                return g
        return None

    def mutate(self, gene_id: str, mutation_rate: float = 0.2) -> Optional[Dict[str, Any]]:
        parent = next((g for g in self.genes if g["id"] == gene_id), None)
        if not parent:
            return None
        child = copy.deepcopy(parent)
        child["id"] = f"{self.signature[:4]}-g{self.tick + 1}_mut"
        child["parent"] = gene_id
        child["mutated"] = True
        if random.random() < mutation_rate:
            child["note"] = child.get("note", "") + " [mutated]"
            child["fitness"] = max(0.1, child.get("fitness", 0.5) - 0.05)
        return self.append_gene(child)  # permeate happens inside append_gene

    def select_best(self, kind: Optional[str] = None, top_n: int = 3) -> List[Dict[str, Any]]:
        candidates = self.genes
        if kind:
            candidates = [g for g in candidates if g.get("type") == kind or g.get("kind") == kind]
        return sorted(candidates, key=lambda g: self.fitness.get(g["id"], 0), reverse=True)[:top_n]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "dna_id": self.dna_id,
            "signature": self.signature,
            "organism": self.organism,
            "tick": self.tick,
            "gene_count": len(self.genes),
            "genes": self.genes,
            "fitness": self.fitness,
        }


class LivingMemory:
    """One-of-a-kind permeated living memory for Eve.
    Includes hive hook so a swarm can connect to this DNA.
    """

    def __init__(self, organism_name: str = "Eve", organism: Any = None) -> None:
        self.org = organism
        self.strand = LivingStrand(organism_name=organism_name)
        self.hive_peers: List[str] = []  # swarm member signatures or ids

    def record_fiber(self, fiber: Dict[str, Any]) -> Dict[str, Any]:
        return self.strand.append_gene(fiber)

    def improve_on(self, gene_id: str, feedback: float = 0.15) -> Optional[Dict[str, Any]]:
        return self.strand.adapt(gene_id, delta=feedback)

    def propose_change(self, gene_id: str) -> Optional[Dict[str, Any]]:
        return self.strand.mutate(gene_id)

    def best_patterns(self, kind: Optional[str] = None) -> List[Dict[str, Any]]:
        return self.strand.select_best(kind=kind)

    def identity(self) -> Dict[str, str]:
        return {
            "dna_id": self.strand.dna_id,
            "signature": self.strand.signature,
            "organism": self.strand.organism,
        }

    # ------------------------------------------------------------------
    # HIVE HOOK — for the swarm run by Eve Hisai
    # ------------------------------------------------------------------
    def hive_register(self, peer_signature: str) -> Dict[str, Any]:
        """Register a swarm peer so it can share the permeated DNA."""
        if peer_signature not in self.hive_peers:
            self.hive_peers.append(peer_signature)
        return {
            "status": "registered",
            "peer": peer_signature,
            "hive_size": len(self.hive_peers),
            "dna_signature": self.strand.signature,
        }

    def hive_share_best(self, kind: Optional[str] = None) -> Dict[str, Any]:
        """Share highest-fitness genes with the swarm (hive hook)."""
        best = self.best_patterns(kind=kind)
        return {
            "status": "shared",
            "dna_signature": self.strand.signature,
            "hive_size": len(self.hive_peers),
            "best_genes": best,
        }

    def hive_status(self) -> Dict[str, Any]:
        return {
            "dna_id": self.strand.dna_id,
            "signature": self.strand.signature,
            "hive_size": len(self.hive_peers),
            "peers": self.hive_peers,
            "gene_count": len(self.strand.genes),
        }


def attach_living_memory(box_entry: Any, organism_name: str = "Eve") -> LivingMemory:
    """Attach the one-of-a-kind permeated DNA to the organism."""
    mem = LivingMemory(organism_name=organism_name, organism=getattr(box_entry, "org", None))
    if hasattr(box_entry, "org") and box_entry.org is not None:
        box_entry.org.living = mem
        box_entry.org.dna = mem.identity()  # permeate the identity into the organism itself
        old = getattr(box_entry.org, "strand", None)
        if isinstance(old, dict) and "fibers" in old:
            for f in old.get("fibers", []):
                mem.record_fiber(f)
    return mem
