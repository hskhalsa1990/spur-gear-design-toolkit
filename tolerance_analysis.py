"""v32 Monte Carlo tolerance / backlash robustness screening."""
import random
import statistics

def monte_carlo_mesh(z1, z2, module_mm, nominal_center_mm=None, module_sigma_mm=0.0,
                     center_sigma_mm=0.0, backlash_nominal_mm=0.10, backlash_sigma_mm=0.02,
                     samples=10000, seed=1):
    """Sample dimensional variation; reports approximate backlash and geometry spread.

    This is a simple independent-normal screening model, not a manufacturing
    tolerance standard or a substitute for detailed tooth contact analysis.
    """
    if z1 < 6 or z2 < 6 or module_mm <= 0 or samples < 1:
        raise ValueError("tooth counts >=6, positive module and samples required")
    if min(module_sigma_mm, center_sigma_mm, backlash_sigma_mm) < 0:
        raise ValueError("standard deviations cannot be negative")
    nominal_center_mm = nominal_center_mm if nominal_center_mm is not None else module_mm*(z1+z2)/2
    if nominal_center_mm <= 0:
        raise ValueError("center distance must be positive")
    rng=random.Random(seed); vals=[]; modules=[]; centers=[]
    for _ in range(samples):
        m=max(1e-9,rng.gauss(module_mm,module_sigma_mm))
        c=max(1e-9,rng.gauss(nominal_center_mm,center_sigma_mm))
        b=rng.gauss(backlash_nominal_mm,backlash_sigma_mm) + 2*(c-m*(z1+z2)/2)
        vals.append(b); modules.append(m); centers.append(c)
    vals.sort(); fail=sum(v < 0 for v in vals)
    def pct(p): return vals[min(len(vals)-1, int((len(vals)-1)*p))]
    return {"samples":samples,"seed":seed,"nominal_center_mm":nominal_center_mm,
            "module_mean_mm":statistics.mean(modules),"center_mean_mm":statistics.mean(centers),
            "backlash_mean_mm":statistics.mean(vals),"backlash_std_mm":statistics.pstdev(vals),
            "backlash_p05_mm":pct(.05),"backlash_median_mm":pct(.50),"backlash_p95_mm":pct(.95),
            "negative_backlash_probability":fail/samples,
            "warning":"Independent Gaussian screening model; validate against drawing tolerances and tooth-contact analysis."}
