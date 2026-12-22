using System;
using static System.Math;

class Gear {
static void Main(string[] a) {
double kw = double.Parse(a[0]);
double rpm = double.Parse(a[1]);
double z1 = double.Parse(a[2]);
double z2 = double.Parse(a[3]);
double m = double.Parse(a[4]);
double face = double.Parse(a[5]);
double helix = a.Length > 6 ? double.Parse(a[6]) : 0;
double cb = Cos(helix * PI / 180);
double pt = ATan(Tan(20 * PI / 180) / cb);
double mt = m / cb;
double d1 = mt * z1;
double d2 = mt * z2;
double v = PI * d1 * rpm / 60000;
double wt = kw * 1000 / v;
double load = (3 + v) / 3 * wt;
double y1 = PI * (0.154 - 0.912 / (z1 / (cb * cb * cb)));
double y2 = PI * (0.154 - 0.912 / (z2 / (cb * cb * cb)));
double bend = load / (face * m * Min(y1, y2));
double inv = 1 / (d1 / 2 * Sin(pt)) + 1 / (d2 / 2 * Sin(pt));
double e = 2 * (1 - 0.3 * 0.3) / (206.0 * 1000);
double hz = Sqrt(load * inv / (PI * face * Cos(pt) * e));
Console.WriteLine($"centre {(d1 + d2) / 2:F2} mm\nWt {wt:F1} N\nbending {bend:F1} MPa (SF {150 / bend:F2})\ncontact {hz:F1} MPa (SF {550 / hz:F2})");
}
}
