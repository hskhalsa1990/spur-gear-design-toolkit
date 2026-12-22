"""Gear-mesh frequency and sideband diagnostic calculator (screening utility)."""
def mesh_frequency(rpm: float, tooth_count: int, harmonics: int = 3,
                   modulation_hz: float = 0.0) -> dict:
    if rpm < 0 or tooth_count <= 0 or harmonics <= 0 or modulation_hz < 0:
        raise ValueError("RPM, tooth count, harmonics and modulation must be valid non-negative values")
    base = rpm * tooth_count / 60.0
    lines = []
    for order in range(1, harmonics + 1):
        f = base * order
        lines.append({"harmonic": order, "frequency_hz": f,
                      "lower_sideband_hz": max(0.0, f - modulation_hz),
                      "upper_sideband_hz": f + modulation_hz})
    return {"mesh_frequency_hz": base, "harmonics": lines,
            "note": "Calculated frequencies are diagnostic references, not fault confirmation."}
