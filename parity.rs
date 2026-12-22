use gear_core::{design, Input};

fn input(helix_deg: f64) -> Input {
    Input {
        power_kw: 5.0, rpm: 1440.0, z1: 20, z2: 40, module: 3.0, face: 30.0,
        allow_mpa: 150.0, allow_contact_mpa: 550.0, young_gpa: 206.0,
        service_factor: 1.0, helix_deg,
    }
}

fn close(a: f64, b: f64) {
    assert!((a - b).abs() < 1e-6 * b.abs(), "{a} != {b}");
}

#[test]
fn matches_python_spur() {
    let r = design(&input(0.0)).unwrap();
    close(r.centre_mm, 90.0);
    close(r.bending_mpa, 90.43933398911116);
    close(r.contact_mpa, 719.6446713950609);
}

#[test]
fn matches_python_helical() {
    let r = design(&input(20.0)).unwrap();
    close(r.centre_mm, 95.77599952283208);
    close(r.bending_mpa, 82.36635286314542);
    close(r.contact_mpa, 673.2211550867162);
}
