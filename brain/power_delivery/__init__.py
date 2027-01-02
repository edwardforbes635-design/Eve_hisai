"""
Blood supply → power delivery network.
"""
class PowerDelivery:
    def status(self) -> dict:
        return {"ok": True, "rails": ["3.3V", "5V", "12V"], "stable": True}
