"""Case-hardening depth and surface hardness screening for gears.

Rule-of-thumb case depth vs module and recommended HRC/HV for
carburized / nitrided flanks. Not a heat-treat process specification.
"""
from math import isfinite


def recommended_case_depth_mm(module_mm: float, duty: str = "normal") -> dict:
    """Effective case depth (mm) bands by module."""
    if not isfinite(module_mm) or module_mm <= 0:
        raise ValueError("Module must be positive")
    duty = duty.lower()
    if duty not in ("light", "normal", "heavy"):
        raise ValueError("duty must be light, normal or heavy")
    # Typical ECD ≈ 0.15–0.3 × module
    mult = {"light": 0.15, "normal": 0.22, "heavy": 0.30}[duty]
    ecd = module_mm * mult
    ecd = max(0.3, min(2.5, ecd))
    return {
        "effective_case_depth_mm": round(ecd, 2),
        "tolerance_mm": round(max(0.1, ecd * 0.2), 2),
        "duty": duty,
        "module_mm": float(module_mm),
    }


def recommended_surface_hardness(process: str = "carburize") -> dict:
    """Target surface and core hardness by process."""
    process = process.lower()
    table = {
        "carburize": {"surface_HRC": (58, 62), "surface_HV": (655, 746), "core_HRC": (30, 45)},
        "carbonitride": {"surface_HRC": (57, 62), "surface_HV": (633, 746), "core_HRC": (28, 40)},
        "nitride": {"surface_HRC": (58, 65), "surface_HV": (655, 830), "core_HRC": (25, 35)},
        "induction": {"surface_HRC": (50, 58), "surface_HV": (513, 655), "core_HRC": (20, 35)},
        "through_hard": {"surface_HRC": (28, 34), "surface_HV": (280, 340), "core_HRC": (28, 34)},
    }
    if process not in table:
        raise ValueError(f"process must be one of {list(table)}")
    return {"process": process, **table[process]}


def case_hardening_plan(
    module_mm: float,
    process: str = "carburize",
    duty: str = "normal",
    contact_stress_mpa: float = None,
) -> dict:
    """Combined case depth + hardness recommendation with optional stress note."""
    depth = recommended_case_depth_mm(module_mm, duty)
    hard = recommended_surface_hardness(process)
    note = None
    if contact_stress_mpa is not None:
        if not isfinite(contact_stress_mpa) or contact_stress_mpa < 0:
            raise ValueError("contact_stress_mpa invalid")
        if contact_stress_mpa > 1500 and process in ("through_hard",):
            note = "High contact stress — prefer carburize/nitride over through-hardening."
        elif contact_stress_mpa > 1800:
            note = "Very high contact stress — verify case depth and residual stress with metallurgy."
    return {
        **depth,
        **hard,
        "contact_stress_MPa": contact_stress_mpa,
        "stress_note": note,
        "disclaimer": "Handbook screening only. Specify heat-treat per material grade and OEM standards.",
    }
