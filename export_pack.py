"""One ZIP with the reports, tables, project file and 3D page for a design."""
import io
import zipfile

import design_insights as di
import view3d


def build(inp, min_sf=1.5, min_contact_sf=1.2):
    """Return ZIP bytes."""
    files = {
        "report.md": di.report_markdown(inp, min_sf, min_contact_sf),
        "report_punjabi.md": di.report_punjabi(inp, min_sf, min_contact_sf),
        "project.json": di.save_project(inp),
        "passing_sizes.csv": di.to_csv(di.with_mass(inp, di.fix_options(inp, min_sf, min_contact_sf))),
        "materials.csv": di.to_csv(di.material_options(inp, min_sf, min_contact_sf)),
        "gear_3d.html": view3d.page(inp),
    }
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in files.items():
            if text:
                z.writestr(name, text)
    return out.getvalue()
