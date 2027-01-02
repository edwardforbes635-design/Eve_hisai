"""
Assemble the technical brain from its modules.
Gray matter is the writable, partitionable, recoverable substrate
that other modules can plug into as the system grows.
"""
from brain.gray_matter import GrayMatter
from brain.white_matter import WhiteMatter
from brain.synapse import AutomaticSynapseLayer
from brain.hippocampus import Hippocampus
from brain.corpus_callosum import CorpusCallosum
from brain.lobes.frontal import FrontalLobe
from brain.lobes.parietal import ParietalLobe
from brain.lobes.temporal import TemporalLobe
from brain.lobes.occipital import OccipitalLobe
from brain.basal_ganglia import BasalGanglia
from brain.thalamus import Thalamus
from brain.brainstem import Brainstem
from brain.cerebellum import Cerebellum
from brain.plasticity import Plasticity
from brain.power_delivery import PowerDelivery


class TechnicalBrain:
    def __init__(self, name: str = "EveBrain"):
        # Substrate — writable, partitionable, recoverable
        self.gray = GrayMatter(name)

        # Transport and connections
        self.white = WhiteMatter()
        self.synapses = AutomaticSynapseLayer()
        self.callosum = CorpusCallosum()

        # Memory
        self.hippocampus = Hippocampus()

        # Specialized processors (can later write into gray partitions)
        self.lobes = {
            "frontal": FrontalLobe(),
            "parietal": ParietalLobe(),
            "temporal": TemporalLobe(),
            "occipital": OccipitalLobe(),
        }

        # Control and routing
        self.basal_ganglia = BasalGanglia()
        self.thalamus = Thalamus()
        self.cerebellum = Cerebellum()
        self.plasticity = Plasticity()

        # Vitals
        self.brainstem = Brainstem()
        self.power = PowerDelivery()

        # Give each major module a default gray partition it can grow into
        for lobe_name in self.lobes:
            self.gray.create_partition(lobe_name)
        self.gray.create_partition("memory")
        self.gray.create_partition("routing")
        self.gray.create_partition("control")

    def plug(self, module_name: str, key: str, value, partition: str = None) -> bool:
        """
        Generic plug point.
        Any growing module can write into gray matter.
        Partition defaults to the module name.
        """
        part = partition or module_name
        return self.gray.write(key, value, part)

    def connect(self, source: str, target: str, payload: dict = None) -> dict:
        """Synapse + optional white-matter sealed send."""
        syn_result = self.synapses.fire(source, target, payload or {})
        if payload:
            wm_result = self.white.send(source, target, payload, seal=True)
            syn_result["white_matter"] = {
                "packet_id": wm_result.get("id"),
                "sealed": wm_result.get("sealed"),
                "myelination": wm_result.get("myelination"),
            }
        return syn_result

    def snapshot(self, label: str = "") -> dict:
        return self.gray.snapshot(label)

    def restore(self, label: str) -> bool:
        return self.gray.restore(label)

    def status(self) -> dict:
        return {
            "ok": True,
            "gray_partitions": self.gray.list_partitions(),
            "synapse_count": len(self.synapses.synapses),
            "white_packets": self.white.matrix.tick,
            "hippocampus_episodes": len(self.hippocampus.episodes),
            "vitals": self.brainstem.vital_status(),
            "modules_ready": True,
        }


if __name__ == "__main__":
    b = TechnicalBrain()
    print("Status:", b.status())
    b.plug("frontal", "plan_1", {"goal": "move arm"})
    b.plug("memory", "episode_ref", {"id": "e1"})
    print("After plugs:", b.gray.read("plan_1", "frontal"))
    b.connect("frontal", "basal_ganglia", {"cmd": "execute"})
    print("Final status:", b.status())
