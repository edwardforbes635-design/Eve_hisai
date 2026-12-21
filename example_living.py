"""
Simple example of living DNA memory adapting and changing.
Run this standalone — no full organism needed.
"""
from living_memory import LivingMemory

# Create the living memory
mem = LivingMemory()

# Record a fiber (like an IMPLEMENT request)
gene = mem.record_fiber({
    "command": "IMPLEMENT: add sealed box logging",
    "posture": "constructive",
    "nerve": "focused",
    "type": "code-change-request",
})
print("Recorded gene:", gene["id"], "fitness:", gene["fitness"])

# Improve it because it worked
improved = mem.improve_on(gene["id"], feedback=0.25)
print("After improve:", improved["id"], "fitness:", improved["fitness"])

# Propose a change (mutate)
mutant = mem.propose_change(gene["id"])
print("Mutated gene:", mutant["id"] if mutant else None, "parent:", mutant.get("parent") if mutant else None)

# Show best patterns
best = mem.best_patterns(kind="code-change-request")
print("Best patterns:")
for g in best:
    print(f"  {g['id']} fitness={g.get('fitness')} command={g.get('command', '')[:40]}")
