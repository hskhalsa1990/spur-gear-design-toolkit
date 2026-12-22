"""Build 3D gear, stress surface, rotating GIFs and a 2D meshing animation.

Run `python visuals.py mesh` for just the quick 2D mesh animation."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

import gear


def save(fig, ax, name):
    FuncAnimation(fig, lambda a: ax.view_init(30, a), frames=range(0, 360, 12)).save(
        f"{name}.gif", writer=PillowWriter(fps=10), dpi=70)
    plt.close(fig)




def mesh_gif(z1=20, z2=40, m=3, name="mesh_2d"):
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-m * z1 / 2 - 8, m * (z1 + z2) / 2 + m * z2 / 2 + 8); ax.set_ylim(-m * z2 / 2 - 8, m * z2 / 2 + 8)
    step = 2 * np.pi / z1 / 12
    a, b = (ax.fill([0], [0], color=c)[0] for c in ("steelblue", "orange"))

    def draw(i):
        p1, p2 = gear.mesh_profiles(z1, z2, m, i * step)
        a.set_xy(np.array(p1)); b.set_xy(np.array(p2))
    FuncAnimation(fig, draw, frames=24).save(f"{name}.gif", writer=PillowWriter(fps=12), dpi=70)
    plt.close(fig)


def main():
    if "mesh" in sys.argv:
        return mesh_gif()
    mesh_gif()
    fig = plt.figure(figsize=(6, 6))
    ax = fig.add_subplot(projection="3d")
    for z, cx, colour, turn in [(20, 0, "steelblue", 0), (40, 90, "orange", np.pi / 40)]:
        pts = np.array(gear.profile(z, 3))
        c, s = np.cos(turn), np.sin(turn)
        pts = pts @ np.array([[c, s], [-s, c]]) + [cx, 0]
        low = [(x, y, 0) for x, y in pts]
        high = [(x, y, 15) for x, y in pts]
        sides = [[low[i], low[i - 1], high[i - 1], high[i]] for i in range(len(pts))]
        ax.add_collection3d(Poly3DCollection(sides + [low, high], facecolor=colour, edgecolor="black", linewidth=0.3))
    ax.set_xlim(-35, 155); ax.set_ylim(-95, 95); ax.set_zlim(-60, 70); ax.set_box_aspect((1, 1, 0.68), zoom=1.4)
    ax.set_axis_off()
    save(fig, ax, "gears_360")

    M, B = np.meshgrid(np.linspace(2, 6, 25), np.linspace(20, 60, 25))
    S = np.vectorize(lambda m, b: gear.design(5, 1440, 20, 40, m, b, 150)["bending_stress_MPa"])(M, B)
    fig = plt.figure(figsize=(7, 6))
    ax = fig.add_subplot(projection="3d")
    ax.plot_surface(M, B, S, cmap="viridis")
    ax.set_xlabel("module (mm)"); ax.set_ylabel("face width (mm)"); ax.set_zlabel("bending stress (MPa)")
    save(fig, ax, "stress_360")


if __name__ == "__main__":
    main()
