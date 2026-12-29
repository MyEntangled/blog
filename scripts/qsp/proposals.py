"""Computations and figures for the proposal pages (schemes developed for this site).

Run:  python3 scripts/qsp/proposals.py [window factor extrapolation certified inverse sampling]
Writes SVG figures to public/qsp/figures (PNG previews to /tmp/figprev) and prints the numbers
that the pages quote. Every linear program below keeps |P| <= 1 with a certificate:
|P| <= cos(d*pi/(2m)) at the m Chebyshev nodes implies |P| <= 1 on [-1, 1] (Ehlich-Zeller).
"""
import json
import os
import sys
import time
import numpy as np
import numpy.polynomial.chebyshev as C
from scipy import special, integrate, optimize
from figs import (plt, save, BLUE, ORANGE, AQUA, VIOLET, INK, INK2, MUTED, SURF, SHADE,
                  cheb_coeffs, lp_minimax)

AMP, TOL = 0.9, 1e-4


def cheb_nodes(m):
    """The m Chebyshev nodes of the first kind (zeros of T_m)."""
    return np.cos(np.pi * (np.arange(m) + 0.5) / m)


def ez_bound(d, m):
    """Bound at the m nodes that certifies |P| <= 1 on [-1, 1] for degree d < m."""
    return np.cos(d * np.pi / (2 * m))


def interval_cheb(a, b, n):
    t = np.cos(np.pi * (np.arange(n) + 0.5) / n)
    return (a + b) / 2 + (b - a) / 2 * t


def min_degree(ok, lo, hi):
    """Smallest d in [lo, hi] with ok(d), assuming monotonicity; None if ok(hi) fails."""
    if not ok(hi):
        return None
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def certified_lp(fx, fy, d, m_factor, parity=None):
    m = m_factor * d
    try:
        coef, _ = lp_minimax(fx, fy, d, cheb_nodes(m), bound=ez_bound(d, m), parity=parity)
    except RuntimeError:
        return None
    return coef


CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "proposals_cache.json")


def load_cache():
    if os.path.exists(CACHE):
        with open(CACHE) as fh:
            return json.load(fh)
    return {}


# ---------------------------------------------------------------------------
# 1. Energy-window polynomials for low-energy dynamics
def window_case(tau, g):
    f = lambda x: AMP * np.cos(tau * (x + 1))
    fx = interval_cheb(-1, -1 + g, 300)
    xs = np.linspace(-1, -1 + g, 4000)
    def ok(d):
        coef = certified_lp(fx, f(fx), d, 12)
        return coef is not None and np.max(np.abs(C.chebval(xs, coef) - f(xs))) <= TOL
    d = min_degree(ok, 4, int(2 * tau * np.sqrt(2 * g) + 60))
    return d, certified_lp(fx, f(fx), d, 12)


def full_degree_cos(tau):
    c = cheb_coeffs(lambda x: AMP * np.cos(tau * (x + 1)), 4095)
    xs = np.linspace(-1, 1, 20001)
    fv = AMP * np.cos(tau * (xs + 1))
    return min_degree(lambda d: np.max(np.abs(C.chebval(xs, c[:d + 1]) - fv)) <= TOL, 1, 4000)


def window_lower(tau, g):
    """Finite-error lower bound on the degree from the last full swing of AMP*cos(tau(x+1)) in the window.
    Between neighbouring extrema (tau(x+1) = k*pi) a polynomial within TOL of the target changes by at least
    2(AMP - TOL); by Bernstein's inequality in the angle phi = arccos(-x), |p'(phi)| <= d, so d is at least
    2(AMP - TOL) divided by the angle that the swing spans. Returns 0 if the window holds no full swing."""
    K = int(np.floor(tau * g / np.pi))
    if K < 1:
        return 0.0
    phi = lambda k: np.arccos(1 - k * np.pi / tau)
    return 2 * (AMP - TOL) / (phi(K) - phi(K - 1))


def fig_window(replot=False):
    """replot=True takes the degrees from scripts/qsp/proposals_cache.json and recomputes only the example."""
    taus = [100, 200, 400]
    gams = [0.005, 0.01, 0.02, 0.04, 0.08]
    cache = load_cache()
    if replot and "window" in cache:
        rows = [tuple(r) for r in cache["window"]]
        d, coef = window_case(200, 0.02)
        example = (d, coef)
    else:
        rows = []
        example = None
        for tau in taus:
            fd = full_degree_cos(tau)
            for g in gams:
                t0 = time.time()
                d, coef = window_case(tau, g)
                rows.append((tau, g, d, fd))
                if tau == 200 and g == 0.02:
                    example = (d, coef)
                print(f"  tau={tau} gamma={g}: window {d}, full {fd}, tau*sqrt(2g)={tau*np.sqrt(2*g):.0f}, "
                      f"lower~{window_lower(tau, g):.0f} ({time.time()-t0:.0f}s)", flush=True)
        cache["window"] = [list(r) for r in rows]
        with open(CACHE, "w") as fh:
            json.dump(cache, fh, indent=1)
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.1))
    tau, g = 200, 0.02
    d, coef = example
    x = np.linspace(-1, -0.9, 6000)
    ax = axs[0]
    ax.axvspan(-1, -1 + g, color=SHADE, lw=0)
    ax.plot(x, AMP * np.cos(tau * (x + 1)), color=MUTED, lw=1.0, ls=":", label="0.9 cos(200(x+1))")
    ax.plot(x, C.chebval(x, coef), color=BLUE, lw=1.5, label=f"low-energy polynomial, degree {d}")
    ax.set_ylim(-1.15, 1.3)
    ax.set_xlabel("$x$ (zoom on $[-1,-0.9]$)")
    ax.set_title("Accurate on [−1, −0.98], bounded elsewhere")
    ax.legend(loc="upper right", fontsize=7.8)
    ax = axs[1]
    cols = {100: ORANGE, 200: AQUA, 400: BLUE}
    gg = np.geomspace(0.004, 0.1, 100)
    for tau in taus:
        pts = [(r[1], r[2]) for r in rows if r[0] == tau]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "o-", color=cols[tau], ms=4, label=f"τ = {tau}")
        ax.plot(gg, tau * np.sqrt(2 * gg), ":", color=cols[tau], lw=1)
        fd = [r[3] for r in rows if r[0] == tau][0]
        ax.plot([0.1], [fd], marker="<", color=cols[tau], ms=7, clip_on=False)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("interval width γ")
    ax.set_ylabel("degree")
    ax.set_title("Degree for error 10⁻⁴")
    ax.legend(loc="lower right", fontsize=8)
    save(fig, "energy-window-polynomials")
    return rows


# ---------------------------------------------------------------------------
# 2. First-order factor: implicit Euler step (I + dt K)^(-1), tau = dt ||K||
def root_degree(tau):
    g = lambda s: AMP / (1 + tau * s * s)
    c = cheb_coeffs(g, 8191)
    c[1::2] = 0
    xs = np.linspace(-1, 1, 40001)
    gv = g(xs)
    return min_degree(lambda d: np.max(np.abs(C.chebval(xs, c[:d + 1]) - gv)) <= TOL, 0, 3000)


def direct_degree(tau):
    h = lambda x: AMP / (1 + tau * x)
    xs = np.linspace(0, 1, 40001)
    def ok(d):
        fx = np.concatenate([interval_cheb(0, 1, max(4 * d, 400)), [0.0, 1.0]])
        coef = certified_lp(fx, h(fx), d, 10)
        return coef is not None and np.max(np.abs(C.chebval(xs, coef) - h(xs))) <= TOL
    return min_degree(ok, 2, int(2.2 * tau * np.log(1 / TOL)) + 40)


def fig_factor(replot=False):
    """replot=True draws the figure from scripts/qsp/proposals_cache.json without new linear programs."""
    taus_root = [1, 2, 3, 5, 10, 20, 30, 100, 300, 1000, 3000, 10000]
    taus_direct = [1, 2, 5, 10, 20]
    cache = load_cache()
    if replot and "factor" in cache:
        root = {int(k): v for k, v in cache["factor"]["root"].items()}
        direct = {int(k): v for k, v in cache["factor"]["direct"].items()}
    else:
        root = {t: root_degree(t) for t in taus_root}
        print("  root (D) degrees:", root, flush=True)
        direct = {}
        for t in taus_direct:
            t0 = time.time()
            direct[t] = direct_degree(t)
            print(f"  direct (K) tau={t}: {direct[t]} ({time.time()-t0:.0f}s)", flush=True)
        cache["factor"] = {"root": root, "direct": direct}
        with open(CACHE, "w") as fh:
            json.dump(cache, fh, indent=1)
    taus_root = sorted(root)
    taus_direct = sorted(t for t in direct if direct[t] is not None)
    fig, axs = plt.subplots(1, 3, figsize=(7.8, 2.8), gridspec_kw={"width_ratios": [1, 1, 1.25]})
    tau = 100
    x = np.linspace(-1, 1, 4001)
    ax = axs[0]
    ax.axvspan(-1, 0, color=SHADE, lw=0)
    xp = np.linspace(0, 1, 2000)
    ax.plot(xp, AMP / (1 + tau * xp), color=ORANGE)
    ax.axvline(-1 / tau, color=ORANGE, ls=":", lw=1)
    ax.set_xlim(-0.25, 1)
    ax.set_ylim(-0.05, 1.05)
    ax.set_xlabel("$x$ = eigenvalue of $K/\\|K\\|$")
    ax.set_title("Block encoding of K: pole near 0")
    ax.title.set_fontsize(9)
    ax = axs[1]
    ax.plot(x, AMP / (1 + tau * x * x), color=BLUE)
    ax.set_xlabel("$\\sigma$ = singular value of $D/\\|D\\|$")
    ax.set_title("Block encoding of D: smooth, even")
    ax.title.set_fontsize(9)
    ax = axs[2]
    tr = np.array(taus_root, dtype=float)
    ax.loglog(tr, [root[t] for t in taus_root], "o-", color=BLUE, ms=4, label="D, computed")
    td = np.array(taus_direct, dtype=float)
    ax.loglog(td, [direct[t] for t in taus_direct], "s-", color=ORANGE, ms=4, label="K, computed (linear program)")
    tt = np.geomspace(1, 1e4, 50)
    ax.loglog(tt, 1.4 * tt, "--", color=ORANGE, lw=1, label="K, lower bound 1.4 τ")
    ax.set_xlabel("τ = Δt‖K‖")
    ax.set_ylabel("degree")
    ax.set_title("Degree for error 10⁻⁴")
    ax.title.set_fontsize(9)
    ax.legend(loc="upper left", fontsize=7.4)
    save(fig, "first-order-factor")
    return root, direct


# ---------------------------------------------------------------------------
# 3. Richardson extrapolation in the smoothing width
R_SC, MU = 0.8, 0.3
F_EXACT = 0.5 + MU * np.sqrt(R_SC**2 - MU**2) / (np.pi * R_SC**2) + np.arcsin(MU / R_SC) / np.pi


def rho_sc(E):
    return 2 / (np.pi * R_SC**2) * np.sqrt(np.maximum(R_SC**2 - E**2, 0))


def F_smooth(s):
    val, _ = integrate.quad(lambda E: 0.5 * special.erfc((E - MU) / (np.sqrt(2) * s)) * rho_sc(E),
                            -R_SC, R_SC, points=[MU], limit=400, epsabs=1e-15, epsrel=1e-13)
    return val


def rich_weights(ss):
    k = len(ss)
    M = np.array([[s ** (2 * p) for s in ss] for p in range(k)])
    rhs = np.zeros(k)
    rhs[0] = 1
    return np.linalg.solve(M, rhs)


def step_degree(s, eps):
    f = lambda x: 0.5 * special.erfc((x - MU) / (np.sqrt(2) * s))
    c = cheb_coeffs(f, 8191)
    xs = np.linspace(-1, 1, 40001)
    fv = f(xs)
    return min_degree(lambda d: np.max(np.abs(C.chebval(xs, c[:d + 1]) - fv)) <= eps, 1, 8000)


SCHEMES = {"one width": [1.0], "two widths": [1.0, 2.0], "three widths": [1.0, 2.0, 3.0]}


def fig_extrapolation():
    sig = np.geomspace(5e-4, 0.15, 90)
    cache = {}
    def Fs(s):
        key = round(s, 14)
        if key not in cache:
            cache[key] = F_smooth(s)
        return cache[key]
    bias = {}
    for name, ss in SCHEMES.items():
        w = rich_weights(ss)
        bias[name] = np.array([abs(sum(wi * Fs(s * si) for wi, si in zip(w, ss)) - F_EXACT) for s in sig])
    targets = [1e-2, 1e-3, 1e-4, 1e-5, 1e-6]
    degs = {name: [] for name in SCHEMES}
    table = []
    for eb in targets:
        row = [eb]
        q_one = None
        for name, ss in SCHEMES.items():
            w = rich_weights(ss)
            okb = bias[name] <= eb / 2
            s_ok = None
            for s, good in zip(sig, okb):
                if good:
                    s_ok = s
                else:
                    break
            eps = eb / (2 * np.abs(w).sum())
            d_all = [step_degree(s_ok * si, eps) for si in ss] if s_ok else None
            d = d_all[0] if d_all else None
            degs[name].append(d)
            # Total queries for a fixed statistical error, equal variance per shot, shots split as
            # n_i ~ |w_i| / sqrt(d_i) (the split that minimizes the total): proportional to (sum |w_i| sqrt(d_i))^2.
            q = (np.abs(w) @ np.sqrt(d_all)) ** 2 if d_all else None
            if q_one is None:
                q_one = q
            row += [s_ok, d, np.abs(w).sum() ** 2]
            print(f"    bias {eb:.0e} {name}: degrees {d_all}, total queries relative to one width "
                  f"{q / q_one:.2f}, shot factor at fixed total shots {np.abs(w).sum() ** 2:.2f}", flush=True)
        table.append(row)
        print("  bias", eb, " ".join(f"{name}: sigma={row[1+3*i]:.4f} deg={row[2+3*i]} shots={row[3+3*i]:.2f}" for i, name in enumerate(SCHEMES)), flush=True)
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.0))
    cols = {"one width": ORANGE, "two widths": AQUA, "three widths": BLUE}
    for name in SCHEMES:
        axs[0].loglog(sig, bias[name] + 1e-17, color=cols[name], label=name)
    axs[0].set_ylim(1e-12, 1e-1)
    axs[0].set_xlabel("smallest smoothing width σ")
    axs[0].set_ylabel("|bias| of the estimate")
    axs[0].set_title("Bias: σ², σ⁴ and σ⁶")
    axs[0].legend(loc="lower right", fontsize=8)
    for name in SCHEMES:
        axs[1].loglog(targets, degs[name], "o-", color=cols[name], ms=4, label=name)
    axs[1].invert_xaxis()
    axs[1].set_xlabel("target bias")
    axs[1].set_ylabel("degree of the deepest circuit")
    axs[1].set_title("Circuit depth for a given bias")
    save(fig, "smoothing-width-extrapolation")
    return table


# ---------------------------------------------------------------------------
# 4. Certified boundedness
def fig_certified():
    n = 20
    ratios = []
    ms = [21, 22, 24, 26, 30, 35, 40, 50, 60, 80, 100, 140, 200, 300, 400]
    ks = np.arange(n + 1)
    for m in ms:
        nodes = cheb_nodes(m)
        A = np.cos(np.outer(np.arccos(nodes), ks))
        cands = [1.0] + list(np.cos(np.linspace(0, 1.5 * np.pi / m, 8)[1:]))
        cands += list(np.cos((np.arange(1, 6) * np.pi) / m))
        best = 0
        for xs in cands:
            r = optimize.linprog(-np.cos(ks * np.arccos(np.clip(xs, -1, 1))), A_ub=np.vstack([A, -A]),
                                 b_ub=np.ones(2 * m), bounds=[(None, None)] * (n + 1), method="highs")
            best = max(best, -r.fun)
        ratios.append(best)
    print("  worst-case ratios:", list(zip(ms, np.round(ratios, 4))), flush=True)
    # practical comparison: the energy-window design (tau = 200, gamma = 0.02, degree 66)
    tau, g, d = 200, 0.02, 66
    f = lambda x: AMP * np.cos(tau * (x + 1))
    fx = interval_cheb(-1, -1 + g, 300)
    xw = np.linspace(-1, -1 + g, 4000)
    xfine = np.cos(np.linspace(0, np.pi, 400001))
    variants = {
        "uniform in x, 4d points": (np.linspace(-1, 1, 4 * d), 1.0),
        "uniform in x, 12d points": (np.linspace(-1, 1, 12 * d), 1.0),
        "4d Chebyshev nodes, no margin": (cheb_nodes(4 * d), 1.0),
        "12d Chebyshev nodes with margin": (cheb_nodes(12 * d), ez_bound(d, 12 * d)),
    }
    stats = {}
    coefs = {}
    for k, (bx, b) in variants.items():
        cf, _ = lp_minimax(fx, f(fx), d, bx, bound=b)
        coefs[k] = cf
        stats[k] = (np.max(np.abs(C.chebval(xfine, cf))), np.max(np.abs(C.chebval(xw, cf) - f(xw))))
        print(f"  {k}: max|P| = {stats[k][0]:.4f}, window error = {stats[k][1]:.2e}", flush=True)
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.0))
    mm = np.linspace(21, 400, 800)
    axs[0].semilogx(mm / n, 1 / np.cos(n * np.pi / (2 * mm)), color=MUTED, lw=1.4, label="Ehlich–Zeller bound 1/cos(dπ/2m)")
    axs[0].semilogx(np.array(ms) / n, ratios, "o", color=BLUE, ms=4, label="worst case found (LP), d = 20")
    axs[0].set_ylim(0.95, 3.2)
    axs[0].set_xlabel("nodes per degree, m/d")
    axs[0].set_ylabel("max|P| / max over nodes")
    axs[0].set_title("Grid constraint versus true maximum")
    axs[0].legend(loc="upper right", fontsize=7.8)
    xz = np.cos(np.linspace(0, np.arccos(0.985), 20000))
    colsv = [ORANGE, VIOLET, AQUA, BLUE]
    for (k, cf), col in zip(coefs.items(), colsv):
        axs[1].semilogy(xz, np.abs(C.chebval(xz, cf)) + 1e-12, color=col, lw=1.2, label=f"{k}: max {stats[k][0]:.4g}")
    axs[1].axhline(1, color=MUTED, ls="--", lw=0.8)
    axs[1].set_ylim(1e-3, 80)
    axs[1].set_xticks([0.985, 0.99, 0.995, 1.0])
    axs[1].set_xlabel("$x$ (zoom on [0.985, 1])")
    axs[1].set_title("|P| near x = 1, degree 66")
    axs[1].legend(loc="lower left", fontsize=6.6)
    save(fig, "certified-boundedness")
    return ratios, stats


# ---------------------------------------------------------------------------
# 5. Relative-error 1/x: Chebyshev iteration against an amplitude-optimizing LP (no figure)
def ci_poly(kappa, eta):
    a = 1 / kappa
    z0 = (1 + a * a) / (1 - a * a)
    n = 1
    while 1 / np.cosh(n * np.arccosh(z0)) > eta:
        n += 1
    x = np.linspace(1e-9, 1, 400001)
    arg = (1 + a * a - 2 * x * x) / (1 - a * a)
    T = np.where(np.abs(arg) <= 1, np.cos(n * np.arccos(np.clip(arg, -1, 1))),
                 np.cosh(n * np.arccosh(np.maximum(np.abs(arg), 1))) * np.sign(arg) ** n)
    P = (1 - T / np.cosh(n * np.arccosh(z0))) / x
    return 2 * n - 1, np.max(np.abs(P))


def lp_cmax(kappa, eta, d, m_factor=40):
    """Largest c such that |P(x) - c/x| <= eta c/x on [1/kappa, 1] and |P| <= 1 (certified)."""
    a = 1 / kappa
    ks = np.arange(1, d + 1, 2)
    fx = np.concatenate([interval_cheb(a, 1, max(3 * d, 400)), [a, 1.0]])
    m = m_factor * d
    bx = cheb_nodes(m)
    bx = bx[bx >= 0]
    Af = np.cos(np.outer(np.arccos(fx), ks))
    Ab = np.cos(np.outer(np.arccos(bx), ks))
    mk = len(ks)
    A_ub = np.vstack([np.hstack([Af, -((1 + eta) / fx)[:, None]]),
                      np.hstack([-Af, ((1 - eta) / fx)[:, None]]),
                      np.hstack([Ab, np.zeros((len(bx), 1))]),
                      np.hstack([-Ab, np.zeros((len(bx), 1))])])
    b_ub = np.concatenate([np.zeros(2 * len(fx)), ez_bound(d, m) * np.ones(2 * len(bx))])
    obj = np.zeros(mk + 1)
    obj[-1] = -1
    r = optimize.linprog(obj, A_ub=A_ub, b_ub=b_ub, bounds=[(None, None)] * mk + [(0, None)], method="highs")
    return r.x[-1] if r.success else 0.0


def table_inverse():
    out = []
    for kappa, eta in [(20, 1e-2), (20, 1e-4), (50, 1e-2)]:
        t0 = time.time()
        dci, M = ci_poly(kappa, eta)
        cost_ci = dci * M
        c_same = lp_cmax(kappa, eta, dci)
        best = (dci, dci / c_same if c_same > 0 else np.inf)
        # Every odd degree above the CI degree (lower degrees cannot reach the relative error), until
        # d (1 - eta) kappa, a lower bound on the cost at degree d since c <= 1/((1 - eta) kappa), exceeds the best cost.
        d = dci + 2
        while d * kappa * (1 - eta) < best[1]:
            c = lp_cmax(kappa, eta, d)
            if c > 0 and d / c < best[1]:
                best = (d, d / c)
            d += 2
        out.append((kappa, eta, dci, M / kappa, kappa / M, c_same * kappa, cost_ci / kappa, best[0], best[1] / kappa))
        print(f"  kappa={kappa} eta={eta}: CI degree {dci}, peak {M/kappa:.3f} kappa, CI amplitude {kappa/M:.3f}/kappa, "
              f"LP amplitude at same degree {c_same*kappa:.3f}/kappa; CI cost {cost_ci/kappa:.1f} kappa; "
              f"best LP cost {best[1]/kappa:.1f} kappa at degree {best[0]} ({time.time()-t0:.0f}s)", flush=True)
    return out


# ---------------------------------------------------------------------------
# 6. Cost-aware sampling of Chebyshev terms (no figure)
def table_sampling():
    targets = {
        "e^{-8(x+1)}": lambda x: np.exp(-8 * (x + 1)),
        "e^{-40(x+1)}": lambda x: np.exp(-40 * (x + 1)),
        "\\cos(20x)": lambda x: np.cos(20 * x),
        "\\cos(100x)": lambda x: np.cos(100 * x),
        "\\operatorname{erf}(20x)": lambda x: special.erf(20 * x),
    }
    out = []
    for name, f in targets.items():
        a = np.abs(cheb_coeffs(f, 1023))
        a[a < 1e-14] = 0
        j = np.arange(len(a))
        row = [name]
        for c0 in [1, 10]:
            c = j + c0
            G = a.sum() * (a * c).sum() / ((a * np.sqrt(c)).sum()) ** 2
            row.append(G)
        out.append(row)
        print(f"  {name}: gain {row[1]:.2f} (overhead 1), {row[2]:.2f} (overhead 10)", flush=True)
    return out


if __name__ == "__main__":
    which = sys.argv[1:] or ["window", "factor", "extrapolation", "certified", "inverse", "sampling"]
    jobs = {"window": fig_window, "factor": fig_factor, "extrapolation": fig_extrapolation,
            "certified": fig_certified, "inverse": table_inverse, "sampling": table_sampling,
            "factor-plot": lambda: fig_factor(replot=True), "window-plot": lambda: fig_window(replot=True)}
    for name in which:
        print(f"== {name}", flush=True)
        jobs[name]()
