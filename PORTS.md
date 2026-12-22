# Core gear calculation in other languages
Arguments: power_kw rpm z1 z2 module face_mm [helix_deg]. Fixed: allowables 150 / 550 MPa, steel, Ka = 1.
No profile shift, little input checking: use teeth >= 17 and positive values. (Rust version: lib.rs / main.rs, run `cargo test`)

    node gear.js 5 1440 20 40 3 30
    gcc gear.c -lm -o g && ./g 5 1440 20 40 3 30
    g++ gear.cpp -o g && ./g 5 1440 20 40 3 30
    javac Gear.java && java Gear 5 1440 20 40 3 30
    go run gear.go 5 1440 20 40 3 30
    tsc gear.ts && node gear.js ...   (overwrites gear.js; same program)
    C#: put Gear.cs in a `dotnet new console` project, then dotnet run -- 5 1440 20 40 3 30
