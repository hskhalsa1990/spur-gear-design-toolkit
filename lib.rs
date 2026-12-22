//! Spur / helical gear screening, ported from gear.py `design()`.
use std::f64::consts::PI;

const POISSON: f64 = 0.3;

pub struct Input {
    pub power_kw: f64,
    pub rpm: f64,
    pub z1: u32,
    pub z2: u32,
    pub module: f64,
    pub face: f64,
    pub allow_mpa: f64,
    pub allow_contact_mpa: f64,
    pub young_gpa: f64,
    pub service_factor: f64,
    pub helix_deg: f64,
}

pub struct Output {
    pub centre_mm: f64,
    pub tangential_n: f64,
    pub bending_mpa: f64,
    pub bending_sf: f64,
    pub contact_mpa: f64,
    pub contact_sf: f64,
}

fn lewis_y(z: f64) -> f64 {
    PI * (0.154 - 0.912 / z)
}

pub fn design(i: &Input) -> Result<Output, &'static str> {
    let positive = [i.power_kw, i.rpm, i.module, i.face, i.allow_mpa,
                    i.allow_contact_mpa, i.young_gpa, i.service_factor];
    if !positive.iter().all(|v| v.is_finite() && *v > 0.0) {
        return Err("inputs must be positive numbers");
    }
    if i.z1 < 17 || i.z2 < 17 {
        return Err("teeth must be 17 or more");
    }
    if !(0.0..=45.0).contains(&i.helix_deg) {
        return Err("helix angle must be 0 to 45 degrees");
    }
    let beta = i.helix_deg.to_radians();
    let cb = beta.cos();
    let phi_t = (20f64.to_radians().tan() / cb).atan();
    let mt = i.module / cb;
    let (z1, z2) = (f64::from(i.z1), f64::from(i.z2));
    let (d1, d2) = (mt * z1, mt * z2);
    let v = PI * d1 * i.rpm / 60000.0;
    let wt = i.power_kw * 1000.0 / v;
    let load = i.service_factor * (3.0 + v) / 3.0 * wt;
    let y = lewis_y(z1 / cb.powi(3)).min(lewis_y(z2 / cb.powi(3)));
    let bending = load / (i.face * i.module * y);
    let rho1 = d1 / 2.0 * phi_t.cos() * phi_t.tan();
    let rho2 = d2 / 2.0 * phi_t.cos() * phi_t.tan();
    let e_term = 2.0 * (1.0 - POISSON * POISSON) / (i.young_gpa * 1000.0);
    let contact = (load * (1.0 / rho1 + 1.0 / rho2) / (PI * i.face * phi_t.cos() * e_term)).sqrt();
    Ok(Output {
        centre_mm: (d1 + d2) / 2.0,
        tangential_n: wt,
        bending_mpa: bending,
        bending_sf: i.allow_mpa / bending,
        contact_mpa: contact,
        contact_sf: i.allow_contact_mpa / contact,
    })
}
