"""Multi-criteria ranking of gear design candidates.

Scores safety factors, mass, noise proxy, and power density with
user weights. For relative ranking of discrete options only.
"""
from math import isfinite


def _clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def score_candidate(
    bending_sf: float,
    contact_sf: float,
    mass_kg: float,
    sound_power_dba: float = 90.0,
    power_per_mass: float = 1.0,
    target_bend_sf: float = 1.5,
    target_contact_sf: float = 1.0,
    mass_ref_kg: float = 5.0,
    noise_ref_dba: float = 95.0,
    weights: dict = None,
) -> dict:
    """Weighted 0–100 score. Higher is better."""
    vals = (bending_sf, contact_sf, mass_kg, sound_power_dba, power_per_mass)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("All metrics must be finite")
    if mass_kg <= 0 or mass_ref_kg <= 0:
        raise ValueError("Mass values must be positive")

    w = {"safety": 0.35, "mass": 0.20, "noise": 0.20, "density": 0.25}
    if weights:
        w.update(weights)
        s = sum(w.values())
        if s <= 0:
            raise ValueError("Weights must sum positive")
        w = {k: v / s for k, v in w.items()}

    # Safety: saturates above 1.5× target
    sb = _clamp01(bending_sf / (1.5 * target_bend_sf))
    sc = _clamp01(contact_sf / (1.5 * target_contact_sf))
    safety = 0.5 * (sb + sc)

    mass_score = _clamp01(1.0 - (mass_kg / (2.0 * mass_ref_kg)))
    noise_score = _clamp01(1.0 - (sound_power_dba - 70.0) / (noise_ref_dba - 70.0 + 1e-9))
    dens_score = _clamp01(power_per_mass / 5.0)  # 5 kW/kg ≈ excellent for gears alone

    total = 100.0 * (
        w.get("safety", 0) * safety
        + w.get("mass", 0) * mass_score
        + w.get("noise", 0) * noise_score
        + w.get("density", 0) * dens_score
    )
    return {
        "score": round(total, 2),
        "parts": {
            "safety": round(safety, 3),
            "mass": round(mass_score, 3),
            "noise": round(noise_score, 3),
            "density": round(dens_score, 3),
        },
        "weights": w,
    }


def rank_designs(candidates: list) -> list:
    """Sort list of dicts that already contain a 'score' key (desc)."""
    if not candidates:
        raise ValueError("candidates must be non-empty")
    for c in candidates:
        if "score" not in c:
            raise ValueError("Each candidate needs a score")
    return sorted(candidates, key=lambda x: x["score"], reverse=True)


def rank_from_metrics(rows: list, weights: dict = None) -> list:
    """rows: list of dicts with bending_sf, contact_sf, mass_kg, optional noise/density."""
    if not rows:
        raise ValueError("rows must be non-empty")
    scored = []
    for i, row in enumerate(rows):
        s = score_candidate(
            row["bending_sf"],
            row["contact_sf"],
            row["mass_kg"],
            row.get("sound_power_dba", 90.0),
            row.get("power_per_mass", 1.0),
            weights=weights,
        )
        scored.append({**row, **s, "index": i})
    return rank_designs(scored)
