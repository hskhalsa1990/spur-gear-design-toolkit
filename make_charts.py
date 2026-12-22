"""Regenerate the README charts and the interactive 3D page: python make_charts.py"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter

import design_insights as di
import gear
import view3d

BASE = dict(power_kw=5, rpm=1440, z1=20, z2=40, module=3, face=30, allow_mpa=150)


def png(name):
    plt.tight_layout()
    plt.savefig(name, dpi=100)
    plt.close()


def spin(name, x, y, z, labels, title):
    fig = plt.figure(figsize=(6, 5))
    ax = fig.add_subplot(projection="3d")
    ax.plot_surface(*np.meshgrid(x, y), np.array(z), cmap="turbo")
    ax.set_xlabel(labels[0]); ax.set_ylabel(labels[1]); ax.set_zlabel(labels[2]); ax.set_title(title)
    FuncAnimation(fig, lambda a: ax.view_init(28, a), frames=range(0, 360, 10)).save(
        name, writer=PillowWriter(fps=10), dpi=70)
    plt.close(fig)


def main():
    rows = di.speed_curve(BASE)
    x = [r["rpm"] for r in rows]
    for key, label in (("bending_limit_kw", "Bending limit"), ("pitting_limit_kw", "Pitting limit")):
        plt.plot(x, [r[key] for r in rows], label=label)
    plt.axhline(BASE["power_kw"], ls="--", c="grey", label="Design power")
    plt.xlabel("Pinion rpm"); plt.ylabel("kW"); plt.title("Power limit vs speed"); plt.legend()
    png("chart_power_speed.png")

    s = di.sensitivity(BASE)[::-1]
    y = range(len(s))
    plt.barh(y, [r["low_%"] for r in s], label="input -10%")
    plt.barh(y, [r["high_%"] for r in s], label="input +10%")
    plt.yticks(y, [r["input"] for r in s]); plt.xlabel("% change in bending SF")
    plt.title("Sensitivity"); plt.legend()
    png("chart_sensitivity.png")

    names = list(gear.MATERIALS)
    res = [gear.design(5, 1440, 20, 40, 3, 30, b, allow_contact_mpa=c, young_gpa=e)
           for b, c, e in gear.MATERIALS.values()]
    i = np.arange(len(names))
    plt.figure(figsize=(8, 4.5))
    plt.bar(i - 0.2, [r["safety_factor"] for r in res], 0.4, label="Bending SF")
    plt.bar(i + 0.2, [r["contact_safety_factor"] for r in res], 0.4, label="Pitting SF")
    plt.xticks(i, [n.replace("Steel ", "").replace(" ", "\n", 1) for n in names])
    plt.axhline(1, c="red", lw=1); plt.title("Material comparison"); plt.legend()
    png("chart_materials.png")

    mods = np.linspace(2, 6, 20)
    faces = np.linspace(20, 60, 20)
    run = lambda m, b: gear.design(5, 1440, 20, 40, m, b, 150)
    for key, file, title in (("safety_factor", "safety_360.gif", "Bending safety factor"),
                             ("contact_stress_MPa", "contact_360.gif", "Contact stress (MPa)")):
        spin(file, mods, faces, [[run(m, b)[key] for m in mods] for b in faces],
             ("module", "face mm", ""), title)
    speeds = np.linspace(360, 2160, 20)
    spin("power_360.gif", speeds, faces,
         [[di.power_capacity({**BASE, "rpm": n, "face": b})["max_power_kw"] for n in speeds] for b in faces],
         ("rpm", "face mm", "kW"), "Maximum power")

    with open("gear_3d_studio.html", "w", encoding="utf-8") as f:
        f.write(view3d.page(BASE))


if __name__ == "__main__":
    main()
