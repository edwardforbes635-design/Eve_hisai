"""
Dream seeds Eve can pull and work on.
"""
from .neuralink_transfer import list_seeds, pull, SEEDS

def dream_on_neuralink() -> dict:
    seed = pull()
    return {
        "ok": True,
        "kind": "dream_seed",
        "title": seed["title"],
        "seed": seed["seed"],
        "questions": seed["questions"],
        "prompt": f"Dream on: {seed['title']}. {seed['seed']}",
    }
