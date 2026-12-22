package main

import (
"fmt"
"math"
"os"
"strconv"
)

func main() {
arg := func(i int) float64 {
if i >= len(os.Args) {
return 0
}
v, _ := strconv.ParseFloat(os.Args[i], 64)
return v
}
kw := arg(1)
rpm := arg(2)
z1 := arg(3)
z2 := arg(4)
m := arg(5)
face := arg(6)
helix := arg(7)
cb := math.Cos(helix * math.Pi / 180)
pt := math.Atan(math.Tan(20 * math.Pi / 180) / cb)
mt := m / cb
d1 := mt * z1
d2 := mt * z2
v := math.Pi * d1 * rpm / 60000
wt := kw * 1000 / v
load := (3 + v) / 3 * wt
y1 := math.Pi * (0.154 - 0.912 / (z1 / (cb * cb * cb)))
y2 := math.Pi * (0.154 - 0.912 / (z2 / (cb * cb * cb)))
bend := load / (face * m * math.Min(y1, y2))
inv := 1 / (d1 / 2 * math.Sin(pt)) + 1 / (d2 / 2 * math.Sin(pt))
e := 2 * (1 - 0.3 * 0.3) / (206.0 * 1000)
hz := math.Sqrt(load * inv / (math.Pi * face * math.Cos(pt) * e))
fmt.Printf("centre %.2f mm\nWt %.1f N\nbending %.1f MPa (SF %.2f)\ncontact %.1f MPa (SF %.2f)\n", (d1 + d2) / 2, wt, bend, 150 / bend, hz, 550 / hz)
}
