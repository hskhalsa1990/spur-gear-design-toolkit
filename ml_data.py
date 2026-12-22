"""pandas dataset, feature engineering and SQL storage (synthetic data from gear.design)."""
import sqlite3

import numpy as np
import pandas as pd

import gear

RAW = ["power_kw", "rpm", "z1", "z2", "module", "face"]


def make_dataset(n=3000, seed=0):
    g = np.random.default_rng(seed)
    rows = []
    for _ in range(n):
        x = [g.uniform(0.5, 30), g.uniform(300, 3000), int(g.integers(17, 40)),
             int(g.integers(30, 90)), float(g.choice([2, 2.5, 3, 4, 5, 6])), g.uniform(15, 80)]
        r = gear.design(*x, 150)
        rows.append([*x, r["safety_factor"], r["contact_safety_factor"]])
    return pd.DataFrame(rows, columns=RAW + ["bending_sf", "contact_sf"])


def features(df):
    """Physics-based features help the model far more than raw inputs."""
    f = df[RAW].copy()
    f["torque"] = df.power_kw / df.rpm
    f["d1"] = df.module * df.z1
    f["velocity"] = np.pi * f.d1 * df.rpm / 60000
    f["ratio"] = df.z2 / df.z1
    f["bend_index"] = np.log(df.power_kw / (f.velocity * df.face * df.module))
    f["hertz_index"] = np.log(df.power_kw / (f.velocity * df.face * f.d1))
    return f


def to_sql(df, path):
    con = sqlite3.connect(path)
    try:
        with con:
            df.to_sql("designs", con, if_exists="replace", index=False)
    finally:
        con.close()


def best_designs(path, limit=10):
    query = """SELECT *, module * module * (z1 * z1 + z2 * z2) * face AS size FROM designs
               WHERE bending_sf >= 1.5 AND contact_sf >= 1.2 ORDER BY size LIMIT ?"""
    con = sqlite3.connect(path)
    try:
        return pd.read_sql_query(query, con, params=(limit,))
    finally:
        con.close()
