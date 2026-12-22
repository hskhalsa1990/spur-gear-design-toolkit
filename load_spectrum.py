"""Load-spectrum fatigue screening using a simple Basquin curve and Miner rule.

Screening only: requires calibrated material S-N data for engineering decisions.
"""
from dataclasses import dataclass
from typing import Iterable

@dataclass(frozen=True)
class LoadBlock:
    stress_mpa: float
    cycles: float

def fatigue_spectrum(blocks: Iterable[LoadBlock], reference_stress_mpa: float = 300.0,
                     reference_cycles: float = 1e6, exponent: float = 5.0) -> dict:
    """Calculate per-block life, Miner damage, and nominal remaining life fraction."""
    blocks = list(blocks)
    if not blocks:
        raise ValueError("At least one load block is required")
    if reference_stress_mpa <= 0 or reference_cycles <= 0 or exponent <= 0:
        raise ValueError("S-N reference values and exponent must be positive")
    total_damage = 0.0
    details = []
    for block in blocks:
        if block.stress_mpa < 0 or block.cycles < 0:
            raise ValueError("Stress and cycles must be non-negative")
        if block.stress_mpa == 0 or block.cycles == 0:
            life = float("inf")
            damage = 0.0
        else:
            life = reference_cycles * (reference_stress_mpa / block.stress_mpa) ** exponent
            damage = block.cycles / life
        total_damage += damage
        details.append({"stress_mpa": block.stress_mpa, "cycles": block.cycles,
                        "estimated_cycles_to_failure": life, "miner_damage": damage})
    return {"blocks": details, "miner_damage": total_damage,
            "damage_percent": 100.0 * total_damage,
            "screening_status": "REVIEW" if total_damage >= 0.8 else "MONITOR" if total_damage >= 0.5 else "LOW",
            "remaining_damage_fraction": max(0.0, 1.0 - total_damage),
            "model": "Basquin S-N proxy + linear Miner rule",
            "disclaimer": "Screening estimate only; not a certified fatigue-life prediction."}
