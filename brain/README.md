# Eve Technical Brain

Modular code mapping of human brain anatomy to technical capabilities.

## Structure
- `gray_matter/` — processing units / compute cores
- `white_matter/` — interconnects / buses
- `corpus_callosum/` — high-bandwidth inter-hemisphere link
- `lobes/` — specialized modules (frontal, parietal, temporal, occipital)
- `basal_ganglia/` — motor control / action selection
- `hippocampus/` — episodic memory + relevance
- `thalamus/` — I/O router
- `brainstem/` — always-on vital services
- `cerebellum/` — real-time feedback correction
- `plasticity/` — online adaptation
- `power_delivery/` — power rails

## Usage
```python
from brain.brain import TechnicalBrain
b = TechnicalBrain()
print(b.status())
```

Each module is a sealed starting point. Extend inside the folder without rewriting the organism.

## Automatic Synapse
`brain/synapse/` — self-forming connections.
- Forms on first use between any source and target
- Strengthens with repeated firing
- Decays if unused
- Can be pruned below a weight threshold

```python
from brain.brain import TechnicalBrain
b = TechnicalBrain()
b.connect("frontal", "hippocampus", {"episode": "test"})
print(b.synapses.status())
```
