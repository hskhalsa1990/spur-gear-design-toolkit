"""Simple bill-of-materials generator for a single-stage gear pair assembly."""
from math import isfinite


def gear_pair_bom(
    z1: int,
    z2: int,
    module_mm: float,
    face_mm: float,
    material: str = "C45",
    helix_deg: float = 0.0,
    pinion_bore_mm: float = 0.0,
    gear_bore_mm: float = 0.0,
    include_bearings: bool = True,
    include_keys: bool = True,
    include_seals: bool = True,
    include_housing: bool = False,
    quantity_pairs: int = 1,
) -> dict:
    """Return structured BOM lines for one or more identical pairs."""
    if min(z1, z2) < 6 or module_mm <= 0 or face_mm <= 0 or quantity_pairs < 1:
        raise ValueError("Invalid gear geometry or quantity")
    if not isfinite(helix_deg):
        raise ValueError("Helix must be finite")

    gear_type = "helical" if abs(helix_deg) > 0.5 else "spur"
    lines = [
        {
            "item": "PINION",
            "desc": f"{gear_type} pinion z={z1} m={module_mm} b={face_mm} mm",
            "material": material,
            "qty": quantity_pairs,
            "notes": f"bore={pinion_bore_mm} mm" if pinion_bore_mm else "solid blank",
        },
        {
            "item": "GEAR",
            "desc": f"{gear_type} gear z={z2} m={module_mm} b={face_mm} mm",
            "material": material,
            "qty": quantity_pairs,
            "notes": f"bore={gear_bore_mm} mm" if gear_bore_mm else "solid blank",
        },
    ]
    if include_keys:
        lines.append({
            "item": "KEY_PINION",
            "desc": "Rectangular key for pinion shaft",
            "material": "key steel",
            "qty": quantity_pairs,
            "notes": "size per shaft diameter standard",
        })
        lines.append({
            "item": "KEY_GEAR",
            "desc": "Rectangular key for gear shaft",
            "material": "key steel",
            "qty": quantity_pairs,
            "notes": "size per shaft diameter standard",
        })
    if include_bearings:
        lines.append({
            "item": "BEARING",
            "desc": "Deep-groove ball or roller bearing",
            "material": "bearing steel",
            "qty": 4 * quantity_pairs,
            "notes": "2 per shaft; select by load & life",
        })
    if include_seals:
        lines.append({
            "item": "SEAL",
            "desc": "Rotary shaft seal",
            "material": "NBR/FKM",
            "qty": 2 * quantity_pairs,
            "notes": "match shaft diameter",
        })
    if include_housing:
        lines.append({
            "item": "HOUSING",
            "desc": "Gearbox housing / casing",
            "material": "cast iron or aluminum",
            "qty": quantity_pairs,
            "notes": "centre distance from design",
        })
        lines.append({
            "item": "COVER",
            "desc": "Inspection / end cover",
            "material": "same as housing",
            "qty": quantity_pairs,
            "notes": "",
        })
        lines.append({
            "item": "FASTENERS",
            "desc": "Housing bolts, washers, dowels",
            "material": "steel",
            "qty": 1 * quantity_pairs,
            "notes": "kit",
        })
        lines.append({
            "item": "LUBE",
            "desc": "Gear oil fill",
            "material": "ISO VG per recommendation",
            "qty": quantity_pairs,
            "notes": "volume per housing design",
        })

    return {
        "lines": lines,
        "line_count": len(lines),
        "quantity_pairs": quantity_pairs,
        "summary": f"{quantity_pairs}× {gear_type} pair z{z1}/{z2} m{module_mm}",
    }


def bom_to_csv(bom: dict) -> str:
    """Flat CSV text for download."""
    rows = ["item,description,material,qty,notes"]
    for ln in bom["lines"]:
        notes = str(ln.get("notes", "")).replace(",", ";")
        desc = str(ln["desc"]).replace(",", ";")
        rows.append(f"{ln['item']},{desc},{ln['material']},{ln['qty']},{notes}")
    return "\n".join(rows) + "\n"


def bom_to_markdown(bom: dict) -> str:
    lines = [f"# BOM — {bom['summary']}", "", "| Item | Description | Material | Qty | Notes |",
             "|------|-------------|----------|-----|-------|"]
    for ln in bom["lines"]:
        lines.append(
            f"| {ln['item']} | {ln['desc']} | {ln['material']} | {ln['qty']} | {ln.get('notes', '')} |"
        )
    return "\n".join(lines) + "\n"
