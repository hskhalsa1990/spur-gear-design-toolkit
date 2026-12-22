use gear_core::{design, Input};

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let nums: Result<Vec<f64>, _> = args.iter().map(|a| a.parse::<f64>()).collect();
    let n = match nums {
        Ok(n) if n.len() == 6 && n[2].fract() == 0.0 && n[3].fract() == 0.0 => n,
        _ => {
            eprintln!("usage: gear_core <power_kw> <rpm> <z1> <z2> <module> <face_mm>");
            std::process::exit(2);
        }
    };
    let input = Input {
        power_kw: n[0], rpm: n[1], z1: n[2] as u32, z2: n[3] as u32, module: n[4], face: n[5],
        allow_mpa: 150.0, allow_contact_mpa: 550.0, young_gpa: 206.0,
        service_factor: 1.0, helix_deg: 0.0,
    };
    match design(&input) {
        Ok(r) => println!(
            "centre {:.2} mm\nWt {:.1} N\nbending {:.1} MPa (SF {:.2})\ncontact {:.1} MPa (SF {:.2})",
            r.centre_mm, r.tangential_n, r.bending_mpa, r.bending_sf, r.contact_mpa, r.contact_sf
        ),
        Err(e) => {
            eprintln!("error: {e}");
            std::process::exit(1);
        }
    }
}
