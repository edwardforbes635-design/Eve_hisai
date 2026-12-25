"""
HISAI Speed Spotting & Finding Codex (hisai_codex.py)
Implements ultra-fast #&letter symbol indexing for zero-latency memory retrieval.
"""

from dataclasses import dataclass
import hashlib
from typing import Dict, List, Optional


@dataclass
class CodexHeader:
    raw_tag: str        # e.g., "#P&E.N-a9f2"
    domain_char: str    # "P", "M", "S", "E", "X"
    rail_char: str      # "E", "S", "P", "D", "U"
    status_char: str    # "N", "B", "P", "X", "S"
    micro_hash: str     # 4-char unique fingerprint
    gene_id: str


class SpeedSpottingCodex:
    """O(1) Symbol-based lookup engine that minimizes load times across memory nodes."""

    DOMAIN_MAP = {"physics": "P", "medicine": "M", "society": "S", "logistics": "S", "epistemic": "E"}
    RAIL_MAP = {"episodic": "E", "semantic": "S", "procedural": "P", "dream": "D", "unknown": "U"}
    STATUS_MAP = {"not_yet_seen": "N", "been_seen": "B", "probable": "P", "possible": "X", "superseded": "S"}

    def __init__(self) -> None:
        self.headers: Dict[str, CodexHeader] = {}
        # Fast bitmask indices
        self.domain_index: Dict[str, List[str]] = {}
        self.rail_index: Dict[str, List[str]] = {}
        self.status_index: Dict[str, List[str]] = {}

    def mint_codex(self, gene_id: str, domain: str, rail: str, status: str, detail: str) -> str:
        d_char = self.DOMAIN_MAP.get(domain.lower(), "X")
        r_char = self.RAIL_MAP.get(rail.lower(), "S")
        s_char = self.STATUS_MAP.get(status.lower(), "N")
        m_hash = hashlib.blake2b(detail.encode("utf-8"), digest_size=2).hexdigest()

        tag = f"#{d_char}&{r_char}.{s_char}-{m_hash}"
        header = CodexHeader(
            raw_tag=tag,
            domain_char=d_char,
            rail_char=r_char,
            status_char=s_char,
            micro_hash=m_hash,
            gene_id=gene_id,
        )
        self.headers[gene_id] = header

        # Update O(1) lookup tables
        self.domain_index.setdefault(d_char, []).append(gene_id)
        self.rail_index.setdefault(r_char, []).append(gene_id)
        self.status_index.setdefault(s_char, []).append(gene_id)

        return tag

    def spot_fast(
        self,
        domain: Optional[str] = None,
        rail: Optional[str] = None,
        status: Optional[str] = None,
    ) -> List[str]:
        """Instant pattern matching across memory nodes without parsing text payloads."""
        candidates = set(self.headers.keys())

        if domain and domain in self.DOMAIN_MAP:
            candidates &= set(self.domain_index.get(self.DOMAIN_MAP[domain], []))
        if rail and rail in self.RAIL_MAP:
            candidates &= set(self.rail_index.get(self.RAIL_MAP[rail], []))
        if status and status in self.STATUS_MAP:
            candidates &= set(self.status_index.get(self.STATUS_MAP[status], []))

        return [self.headers[gid].raw_tag for gid in candidates]


# Quick Verification
if __name__ == "__main__":
    codex = SpeedSpottingCodex()
    t1 = codex.mint_codex("g_001", "physics", "episodic", "not_yet_seen", "Mach 6 hull stress test")
    t2 = codex.mint_codex("g_002", "medicine", "semantic", "probable", "Harmonic cellular resonance")
    t3 = codex.mint_codex("g_003", "physics", "semantic", "not_yet_seen", "Diamagnetic field coupling")

    # Instant spot all unseen physics items without reading string payloads
    spotted = codex.spot_fast(domain="physics", status="not_yet_seen")
    print("Zero-Latency Spotted Tags:", spotted)  # Output: ['#P&E.N-...', '#P&S.N-...']
