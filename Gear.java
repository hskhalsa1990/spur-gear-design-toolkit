import static java.lang.Math.*;

public class Gear {
public static void main(String[] a) {
double kw = Double.parseDouble(a[0]);
double rpm = Double.parseDouble(a[1]);
double z1 = Double.parseDouble(a[2]);
double z2 = Double.parseDouble(a[3]);
double m = Double.parseDouble(a[4]);
double face = Double.parseDouble(a[5]);
double helix = a.length > 6 ? Double.parseDouble(a[6]) : 0;
double cb = cos(helix * PI / 180);
double pt = atan(tan(20 * PI / 180) / cb);
double mt = m / cb;
double d1 = mt * z1;
double d2 = mt * z2;
double v = PI * d1 * rpm / 60000;
double wt = kw * 1000 / v;
double load = (3 + v) / 3 * wt;
double y1 = PI * (0.154 - 0.912 / (z1 / (cb * cb * cb)));
double y2 = PI * (0.154 - 0.912 / (z2 / (cb * cb * cb)));
double bend = load / (face * m * min(y1, y2));
double inv = 1 / (d1 / 2 * sin(pt)) + 1 / (d2 / 2 * sin(pt));
double e = 2 * (1 - 0.3 * 0.3) / (206.0 * 1000);
double hz = sqrt(load * inv / (PI * face * cos(pt) * e));
System.out.printf("centre %.2f mm\nWt %.1f N\nbending %.1f MPa (SF %.2f)\ncontact %.1f MPa (SF %.2f)\n", (d1 + d2) / 2, wt, bend, 150 / bend, hz, 550 / hz);
}
}
