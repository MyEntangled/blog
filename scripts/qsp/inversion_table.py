"""Numbers for the post "Matrix inversion through the five stages".

Run:  python3 scripts/qsp/inversion_table.py
For a condition number kappa and a relative error eta of the polynomial on [1/kappa, 1], prints the degree and the
maximum on [-1, 1] of the truncated CKS polynomial and of the Chebyshev-iteration polynomial, the worst-case cost
with amplitude amplification, and the published query counts of the filter-based solvers.
"""
import json
import os
import numpy as np
import numpy.polynomial.chebyshev as C
from figs import cheb_coeffs

HERE = os.path.dirname(os.path.abspath(__file__))


def cheb_iteration(kappa, eta):
    a = 1 / kappa
    z0 = (1 + a * a) / (1 - a * a)
    n = 1
    while 1 / np.cosh(n * np.arccosh(z0)) > eta:
        n += 1
    th = np.linspace(0, np.pi, 400001)
    x = np.cos(th)
    arg = (1 + a * a - 2 * x * x) / (1 - a * a)
    Tn = np.where(np.abs(arg) <= 1, np.cos(n * np.arccos(np.clip(arg, -1, 1))), np.cosh(n * np.arccosh(np.maximum(np.abs(arg), 1))))
    Rn = Tn / np.cosh(n * np.arccosh(z0))
    P = (1 - Rn) / np.where(np.abs(x) < 1e-9, 1e-9, x)
    return n, 2 * n - 1, float(np.max(np.abs(P))), float(1 / np.cosh(n * np.arccosh(z0)))


def cks(kappa, eta):
    a = 1 / kappa
    xs = np.linspace(a, 1, 6000)
    best = None
    for fac in [1.0, 1.1, 1.25, 1.5, 2.0]:
        b = int(np.ceil(fac * kappa ** 2 * np.log(1 / eta)))
        if (1 - a * a) ** b > eta:
            continue
        N = 1 << int(np.ceil(np.log2(4 * np.sqrt(b * np.log(4 * b / eta)) + 64)))
        c = cheb_coeffs(lambda t: (1 - (1 - t ** 2) ** b) / np.where(t == 0, 1e-300, t), N)
        rel = lambda m: np.max(np.abs(xs * C.chebval(xs, c[:m + 1]) - 1))
        lo, hi = 1, len(c) - 1
        if rel(hi) > eta:
            continue
        while lo < hi:
            mid = (lo + hi) // 2
            if rel(mid) <= eta:
                hi = mid
            else:
                lo = mid + 1
        d = lo if lo % 2 else lo + 1
        th = np.linspace(0, np.pi, 400001)
        peak = float(np.max(np.abs(C.chebval(np.cos(th), c[:d + 1]))))
        if best is None or d < best[1]:
            best = (b, d, peak)
    return best


if __name__ == "__main__":
    out = {}
    for kappa, eta in [(100, 1e-6), (20, 1e-6), (1000, 1e-6)]:
        n, d_ci, peak_ci, rel = cheb_iteration(kappa, eta)
        row = {"kappa": kappa, "eta": eta, "ci_n": n, "ci_degree": d_ci, "ci_peak_over_kappa": peak_ci / kappa,
               "ci_rel_error": rel}
        row["ci_total"] = d_ci * np.pi * peak_ci / 2
        if kappa <= 100:
            b, d_cks, peak_cks = cks(kappa, eta)
            row.update({"cks_b": b, "cks_degree": d_cks, "cks_peak_over_kappa": peak_cks / kappa,
                        "cks_total": d_cks * np.pi * peak_cks / 2})
        row["filter_degree"] = 2 * int(np.ceil(kappa * np.log(2 / eta) / 2))
        row["shortcut_known_norm"] = kappa * np.log(2 * np.sqrt(2) / eta)
        row["shortcut_optimal_bound"] = 56 * kappa + 1.05 * kappa * np.log(1 / eta)
        out[f"{kappa}"] = row
        print(json.dumps(row))
    json.dump(out, open(os.path.join(HERE, "inversion_table.json"), "w"), indent=1)
