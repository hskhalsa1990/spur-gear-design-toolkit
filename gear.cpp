#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#define PI 3.14159265358979323846

int main(int argc, char **argv) {
if (argc < 7) { fprintf(stderr, "need: kw rpm z1 z2 module face [helix]\n"); return 2; }
double kw = atof(argv[1]);
double rpm = atof(argv[2]);
double z1 = atof(argv[3]);
double z2 = atof(argv[4]);
double m = atof(argv[5]);
double face = atof(argv[6]);
double helix = argc > 7 ? atof(argv[7]) : 0;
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
double bend = load / (face * m * fmin(y1, y2));
double inv = 1 / (d1 / 2 * sin(pt)) + 1 / (d2 / 2 * sin(pt));
double e = 2 * (1 - 0.3 * 0.3) / (206.0 * 1000);
double hz = sqrt(load * inv / (PI * face * cos(pt) * e));
printf("centre %.2f mm\nWt %.1f N\nbending %.1f MPa (SF %.2f)\ncontact %.1f MPa (SF %.2f)\n", (d1 + d2) / 2, wt, bend, 150 / bend, hz, 550 / hz);
return 0;
}
