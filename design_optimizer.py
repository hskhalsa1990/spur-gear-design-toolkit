"""v30 optimization, CAD interchange and gear-train synthesis helpers."""
import math
import json

def gear_pair_sweep(module_mm, pinion_teeth, gear_teeth_candidates, pressure_angle_deg=20,
                    max_contact_ratio=None):
    """Evaluate candidate ratios and basic contact-ratio screening for a fixed pinion."""
    from parametric_geometry import contact_ratio_approx
    if module_mm<=0 or pinion_teeth<1: raise ValueError("module and pinion teeth must be positive")
    rows=[]
    for z2 in gear_teeth_candidates:
        if int(z2)!=z2 or z2<1: raise ValueError("candidate teeth must be positive integers")
        ratio=z2/pinion_teeth
        cr=contact_ratio_approx(module_mm,pinion_teeth,z2,pressure_angle_deg)
        ok=(max_contact_ratio is None or cr<=max_contact_ratio)
        rows.append({"gear_teeth":int(z2),"ratio":ratio,"centre_distance_mm":module_mm*(pinion_teeth+z2)/2,
                     "approx_contact_ratio":cr,"passes_screen":ok})
    return sorted(rows,key=lambda r:(r["ratio"],r["gear_teeth"]))

def simple_ratio_stage_search(target_ratio, stage_count=2, min_teeth=17, max_teeth=100,
                              max_stage_ratio=6.0):
    """Generate integer tooth-count combinations for approximate multistage ratio targets."""
    if target_ratio<=0 or stage_count<1 or min_teeth<1 or max_teeth<min_teeth:
        raise ValueError("invalid target/stage/tooth bounds")
    # Distribute ratio evenly and search nearby feasible integer pairs per stage.
    per=target_ratio**(1/stage_count)
    stages=[]
    for i in range(stage_count):
        choices=[]
        for p in range(min_teeth,max_teeth+1):
            for g in range(p+1,min(max_teeth,int(p*max_stage_ratio))+1):
                ratio=g/p
                if abs(ratio-per)<=max(.04,per*.08):
                    choices.append({"pinion_teeth":p,"gear_teeth":g,"ratio":ratio})
        if not choices: raise ValueError("no feasible stage candidates in bounds")
        stages.append(sorted(choices,key=lambda x:abs(x["ratio"]-per))[:8])
    return {"target_ratio":target_ratio,"stage_count":stage_count,"candidate_stages":stages,
            "note":"Stage candidates are independently selected; combine and verify total ratio/geometry."}

def gear_mesh_to_json(sample_data, filepath=None):
    """Serialize generated mesh sample data to JSON; optionally write a file."""
    payload=json.dumps(sample_data,indent=2)
    if filepath:
        with open(filepath,"w",encoding="utf-8") as f:f.write(payload)
    return payload

def gear_design_score(contact_ratio, ratio_error_percent, centre_distance_mm,
                      envelope_limit_mm=None, minimum_contact_ratio=1.0):
    """Transparent weighted screening score 0-100 for design alternatives."""
    if contact_ratio<0 or ratio_error_percent<0 or centre_distance_mm<=0:
        raise ValueError("invalid design metrics")
    score=50
    score+=min(25,max(0,(contact_ratio-minimum_contact_ratio)*20))
    score-=min(35,ratio_error_percent*2)
    if envelope_limit_mm is not None:
        if envelope_limit_mm<=0: raise ValueError("envelope limit must be positive")
        if centre_distance_mm>envelope_limit_mm: score-=25
        else: score+=10
    score=max(0,min(100,score))
    return {"score":round(score,2),"grade":"A" if score>=85 else "B" if score>=70 else "C" if score>=50 else "D",
            "note":"Heuristic comparison score; not a strength, safety or standards-compliance rating."}
