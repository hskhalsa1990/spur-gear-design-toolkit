"""v32 rule-based gearbox condition score and actionable flags."""

def condition_assessment(vibration_rms_mm_s, bearing_temp_c, oil_debris_level,
                         oil_hours, rated_oil_hours, vibration_limit_mm_s=4.5,
                         temp_limit_c=90.0, debris_limit=1.0):
    """Simple configurable screening assessment; not a certified diagnostic."""
    vals=(vibration_rms_mm_s,bearing_temp_c,oil_debris_level,oil_hours,rated_oil_hours,
          vibration_limit_mm_s,temp_limit_c,debris_limit)
    if any(v < 0 for v in vals) or rated_oil_hours <= 0 or min(vibration_limit_mm_s,temp_limit_c,debris_limit)<=0:
        raise ValueError("inputs must be nonnegative and reference limits positive")
    flags=[]; score=100.0
    def penalize(condition, points, msg):
        nonlocal score
        if condition: score-=points; flags.append(msg)
    penalize(vibration_rms_mm_s > vibration_limit_mm_s, 30, "Vibration exceeds configured limit: inspect alignment, looseness and mesh condition.")
    penalize(bearing_temp_c > temp_limit_c, 25, "Bearing temperature exceeds configured limit: check lubrication and load.")
    penalize(oil_debris_level > debris_limit, 25, "Oil debris exceeds configured limit: sample oil and inspect wear sources.")
    penalize(oil_hours >= rated_oil_hours, 20, "Oil service interval reached: plan oil inspection/change.")
    score=max(0.0,score)
    status="healthy" if score>=80 else "watch" if score>=55 else "service soon"
    return {"health_score":score,"status":status,"flags":flags,
            "recommendation":"Continue routine monitoring." if not flags else "Review flags and confirm with inspection / trend data.",
            "disclaimer":"Rule-based indicator only; thresholds are user-configurable and do not replace OEM limits or vibration standards."}
