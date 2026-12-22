"""Service-life screening combining safety factors, reliability and duty.

Produces remaining-life style indicators. Not a certified B10 life.
"""
from math import isfinite, log, exp


def hours_from_sf(
    safety_factor: float,
    rpm: float,
    z: int,
    exponent: float = 8.5,
    knee_cycles: float = 1e7,
    cap_hours: float = 1e9,
) -> float:
    """Basquin-style life from stress safety factor (SF>1 → longer life)."""
    vals = (safety_factor, rpm, z, exponent, knee_cycles)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if rpm <= 0 or z < 1 or exponent <= 0 or knee_cycles <= 0:
        raise ValueError("Invalid life parameters")
    if safety_factor <= 0:
        return 0.0
    # N = Nk * SF^b
    cycles = knee_cycles * (safety_factor ** exponent)
    hours = cycles / (rpm * 60.0 * z)
    return float(min(cap_hours, max(0.0, hours)))


def reliability_adjustment(hours: float, reliability: float = 0.99, beta: float = 1.5) -> float:
    """Weibull-ish derate from 50% life toward higher reliability."""
    if not isfinite(hours) or not isfinite(reliability) or not isfinite(beta):
        raise ValueError("Inputs must be finite")
    if hours < 0 or not (0.5 <= reliability < 1.0) or beta <= 0:
        raise ValueError("Invalid hours, reliability or beta")
    # L_R / L_50 ≈ (ln(1/R) / ln(2))^(1/β)
    ratio = (log(1.0 / reliability) / log(2.0)) ** (1.0 / beta)
    return float(hours * ratio)


def miner_remaining(
    block_hours: list,
    block_sf: list,
    rpm: float,
    z: int,
    design_life_hours: float,
    exponent: float = 8.5,
) -> dict:
    """Linear damage sum from duty blocks; remaining fraction of design life."""
    if len(block_hours) != len(block_sf) or not block_hours:
        raise ValueError("block_hours and block_sf must be equal non-empty lengths")
    if design_life_hours <= 0:
        raise ValueError("design_life_hours must be positive")
    damage = 0.0
    details = []
    for h, sf in zip(block_hours, block_sf):
        if h < 0 or sf <= 0:
            raise ValueError("Block hours >= 0 and SF > 0 required")
        life_h = hours_from_sf(sf, rpm, z, exponent)
        d = (h / life_h) if life_h > 0 else float("inf")
        damage += d
        details.append({"hours": h, "sf": sf, "allowable_hours": round(life_h, 1), "damage": round(d, 4)})
    remaining_frac = max(0.0, 1.0 - damage)
    return {
        "total_damage": round(damage, 4),
        "remaining_fraction": round(remaining_frac, 4),
        "remaining_design_hours": round(remaining_frac * design_life_hours, 1),
        "blocks": details,
        "status": (
            "life_exhausted" if damage >= 1.0
            else "life_marginal" if damage >= 0.7
            else "screening_ok"
        ),
        "disclaimer": "Miner linear damage screening only. Calibrate exponents to material data.",
    }


def service_life_summary(
    bending_sf: float,
    contact_sf: float,
    rpm: float,
    z_pinion: int,
    reliability: float = 0.99,
    design_life_hours: float = 20000.0,
) -> dict:
    """Combined bending/pitting life with reliability adjustment."""
    hb = hours_from_sf(bending_sf, rpm, z_pinion)
    hc = hours_from_sf(contact_sf, rpm, z_pinion, exponent=6.0)  # shallower for pitting often
    limiting = min(hb, hc)
    adj = reliability_adjustment(limiting, reliability)
    return {
        "bending_life_hours": round(hb, 1),
        "pitting_life_hours": round(hc, 1),
        "limiting_life_hours": round(limiting, 1),
        "reliability": reliability,
        "reliability_adjusted_hours": round(adj, 1),
        "design_life_hours": float(design_life_hours),
        "meets_design_life": adj >= design_life_hours,
        "disclaimer": "Screening lives from SF only — not ISO 6336 or tested B10 life.",
    }
