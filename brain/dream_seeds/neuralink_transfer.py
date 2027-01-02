"""
Dream seeds: Neuralink / brain-wave transfer.
Eve can pull these to dream on the bridge between biological waves and technical hippocampus.
"""
from typing import List, Dict, Any

SEEDS: List[Dict[str, Any]] = [
    {
        "id": "neuralink_bandwidth",
        "kind": "constraint",
        "title": "Current Neuralink bandwidth is narrow",
        "seed": "Implants today decode hundreds to low thousands of channels into specific intents (cursor, letters, simple speech). Useful signal is kilobits to low megabits, not raw thought.",
        "questions": [
            "What patterns can be reliably decoded from that narrow pipe?",
            "Which of the user's thoughts are worth the training cost to externalize first?",
        ],
    },
    {
        "id": "decoder_is_personal",
        "kind": "pattern",
        "title": "Decoder must be trained on the individual",
        "seed": "Spike-to-intention mapping is unique. A decoder trained on one person does not transfer cleanly to another.",
        "questions": [
            "How do we keep the training data and the resulting decoder sealed to this user?",
            "What is the smallest set of patterns worth calibrating first?",
        ],
    },
    {
        "id": "hippocampus_as_receiver",
        "kind": "architecture",
        "title": "Technical hippocampus can be the landing zone",
        "seed": "Decoded packets (intent, pattern fragment, tagged episode) can be stored with the same DNA permeation used for internal thoughts. Source tag: neuralink_decoded.",
        "questions": [
            "What metadata must travel with a decoded packet so it remains traceable?",
            "How does strengthening work when the episode arrived from outside?",
        ],
    },
    {
        "id": "bidirectional_is_harder",
        "kind": "constraint",
        "title": "Write-back is much earlier than read-out",
        "seed": "Current implants are primarily recording. Stimulation for feedback or write-in is limited and low-resolution.",
        "questions": [
            "What feedback is actually useful before high-bandwidth write exists?",
            "Can the technical side simulate the missing feedback for now?",
        ],
    },
    {
        "id": "pattern_not_raw_wave",
        "kind": "principle",
        "title": "Transfer patterns, not raw waves",
        "seed": "The useful unit is a decoded pattern or intention, not the continuous electrical wave. The hippocampus should store the pattern.",
        "questions": [
            "How do we represent a decoded pattern so other modules can use it?",
            "What makes one external pattern high-fitness versus noise?",
        ],
    },
]


def list_seeds() -> List[Dict[str, Any]]:
    return SEEDS


def pull(seed_id: str = None) -> Dict[str, Any]:
    if seed_id:
        for s in SEEDS:
            if s["id"] == seed_id:
                return s
    import random
    return random.choice(SEEDS)
