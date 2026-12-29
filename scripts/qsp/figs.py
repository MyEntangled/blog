"""Computed illustrations for the QSP techniques site.

Every curve below is computed from the formula that the page describes.
Run:  python3 scripts/qsp/figs.py  (writes SVG files to public/qsp/figures and PNG previews to /tmp/figprev)
"""
import os
import sys
import numpy as np
import numpy.polynomial.chebyshev as C
from scipy import special, optimize
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "public", "qsp", "figures")
PREV = "/tmp/figprev"
os.makedirs(OUT, exist_ok=True)
os.makedirs(PREV, exist_ok=True)

# The site's hues (blue, clay, teal, mauve), saturated until they pass the checks for a categorical palette
# on the figure surface (lightness band, chroma floor, separation under colour-vision deficiency, contrast).
BLUE, ORANGE, AQUA = "#2f69b3", "#d0642c", "#22998a"
VIOLET = "#9a4d80"
INK, INK2, MUTED, GRID = "#1f2421", "#52514e", "#8d8c87", "#e4e3de"
SURF = "#fcfcfb"
SHADE = "#f0efec"

plt.rcParams.update({
    # Fira Sans is the text face of the site; mathematics uses it too, with STIX for missing symbols.
    "font.family": ["Fira Sans", "DejaVu Sans"],
    "font.size": 9.5,
    "mathtext.fontset": "custom",
    "mathtext.rm": "Fira Sans",
    "mathtext.it": "Fira Sans:italic",
    "mathtext.bf": "Fira Sans:medium",
    "mathtext.fallback": "stixsans",
    "axes.edgecolor": MUTED,
    "axes.labelcolor": INK2,
    "axes.titlecolor": INK2,
    "axes.titlesize": 9.6,
    "axes.titleweight": "medium",
    "axes.titlelocation": "left",
    "axes.titlepad": 8,
    "xtick.color": INK2,
    "ytick.color": INK2,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "lines.linewidth": 1.6,
    "legend.frameon": True,
    "legend.facecolor": SURF,
    "legend.edgecolor": SURF,
    "legend.framealpha": 0.92,
    "legend.fontsize": 8.8,
    "figure.facecolor": SURF,
    "axes.facecolor": SURF,
    "savefig.facecolor": SURF,
    "svg.fonttype": "path",
})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name + ".svg"))
    fig.savefig(os.path.join(PREV, name + ".png"), dpi=90)
    plt.close(fig)
    print("wrote", name)


def cheb_coeffs(f, n):
    """Chebyshev coefficients (degree n) of the interpolant of f at n+1 Chebyshev points of the first kind (DCT)."""
    from scipy.fft import dct
    N = n + 1
    xj = np.cos(np.pi * (np.arange(N) + 0.5) / N)
    c = dct(f(xj), type=2) / N
    c[0] /= 2
    return c


def lp_minimax(fit_x, fit_y, deg, bound_x, bound=1.0, parity=None, weight=None):
    """Minimize max_i w_i |P(x_i) - y_i| over polynomials of degree deg, with |P| <= bound on bound_x.

    P is written in the Chebyshev basis; parity = 'even' / 'odd' / None restricts the basis.
    Returns the Chebyshev coefficient vector (full length deg+1) and the optimal max error.
    """
    ks = np.arange(deg + 1)
    if parity == "even":
        ks = ks[ks % 2 == 0]
    elif parity == "odd":
        ks = ks[ks % 2 == 1]
    def basis(x):
        return np.cos(np.outer(np.arccos(np.clip(x, -1, 1)), ks))
    Af, Ab = basis(fit_x), basis(bound_x)
    w = np.ones_like(fit_y) if weight is None else weight
    m = len(ks)
    # variables: coefficients (m), t
    A_ub = np.vstack([
        np.hstack([w[:, None] * Af, -np.ones((len(fit_x), 1))]),
        np.hstack([-w[:, None] * Af, -np.ones((len(fit_x), 1))]),
        np.hstack([Ab, np.zeros((len(bound_x), 1))]),
        np.hstack([-Ab, np.zeros((len(bound_x), 1))]),
    ])
    b_ub = np.concatenate([w * fit_y, -w * fit_y, bound * np.ones(len(bound_x)), bound * np.ones(len(bound_x))])
    c = np.zeros(m + 1)
    c[-1] = 1.0
    res = optimize.linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=[(None, None)] * m + [(0, None)], method="highs")
    if not res.success:
        raise RuntimeError(res.message)
    full = np.zeros(deg + 1)
    full[ks] = res.x[:m]
    return full, res.x[-1]


def cheb_nodes(n):
    return np.cos(np.pi * (np.arange(n) + 0.5) / n)


# ---------------------------------------------------------------------------
# 1. Endpoint principle: Chebyshev oscillations and coefficient decay
def fig_endpoint():
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.1))
    x = np.linspace(-1, 1, 4000)
    d = 20
    ax = axs[0]
    ax.plot(x, np.cos(d * np.arccos(x)), color=BLUE)
    ext = np.cos(np.pi * np.arange(d + 1) / d)
    ax.plot(ext, np.cos(d * np.arccos(ext)), "o", ms=3.2, color=BLUE, mec=SURF, mew=0.8)
    ax.set_title("$T_{20}(x)$: extrema closest together near $\\pm 1$")
    ax.set_xlabel("$x$")
    ax.set_ylim(-1.25, 1.25)
    ax.annotate("spacing ≈ 1/d²", xy=(0.988, 1.0), xytext=(0.25, 1.12), color=INK2, fontsize=8.5,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    ax.annotate("spacing ≈ π/d", xy=(0.0, 1.0), xytext=(-0.75, 1.12), color=INK2, fontsize=8.5,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))

    ax = axs[1]
    eta = 0.01
    N = 2048
    f_edge = lambda t: eta / (1 + eta - t)          # pole at distance eta beyond x = 1
    f_mid = lambda t: eta**2 / (t**2 + eta**2)       # poles at distance eta from x = 0
    for f, col, lab in [(f_edge, BLUE, "pole at distance η beyond the endpoint"),
                        (f_mid, ORANGE, "pole at distance η from the middle")]:
        a = np.abs(cheb_coeffs(f, N))
        k = np.arange(N + 1)
        mask = a > 1e-15
        if f is f_mid:
            mask &= (k % 2 == 0)
        ax.semilogy(k[mask][:600], a[mask][:600], color=col, label=lab)
    kk = np.arange(0, 400)
    ax.semilogy(kk, 0.3 * np.exp(-np.sqrt(2 * eta) * kk), ":", color=INK2, lw=1)
    ax.semilogy(kk, 0.03 * np.exp(-eta * kk), ":", color=INK2, lw=1)
    ax.text(125, 3e-6, "rate $e^{-\\sqrt{2\\eta}\\,k}$", color=INK2, fontsize=8.5)
    ax.text(240, 4e-2, "rate $e^{-\\eta k}$", color=INK2, fontsize=8.5)
    ax.set_xlim(0, 400)
    ax.set_ylim(1e-16, 1)
    ax.set_xlabel("Chebyshev index $k$")
    ax.set_title("Coefficient decay, η = 0.01")
    ax.legend(loc="lower right", fontsize=7.8)
    save(fig, "endpoint-principle")


# ---------------------------------------------------------------------------
# 2. Uniform spectral amplification: a bounded polynomial that stretches [-1, -1+Delta]
def fig_usa():
    Delta, deg = 0.01, 20
    fit = np.linspace(-1, -1 + Delta, 200)
    target = -1 + (fit + 1) / (2 * Delta)         # stretch [-1,-1+Δ] onto [-1,-0.5]
    bx = np.cos(np.linspace(0, np.pi, 20000))
    coef, _ = lp_minimax(fit, target, deg, bx, bound=1.0)
    xf = np.linspace(-1, -1 + Delta, 5000)
    err = np.max(np.abs(C.chebval(xf, coef) - (-1 + (xf + 1) / (2 * Delta))))
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.0))
    x = np.linspace(-1, 1, 6000)
    p = C.chebval(x, coef)
    ax = axs[0]
    ax.axvspan(-1, -1 + Delta, color=SHADE, lw=0)
    ax.plot(x, p, color=BLUE)
    ax.axhline(1, color=MUTED, lw=0.8, ls="--")
    ax.axhline(-1, color=MUTED, lw=0.8, ls="--")
    ax.set_title(f"Degree {deg}, bounded by 1 on all of [−1, 1]")
    ax.set_xlabel("$x$")
    ax = axs[1]
    xz = np.linspace(-1, -1 + 3 * Delta, 1500)
    ax.axvspan(-1, -1 + Delta, color=SHADE, lw=0, label="fitting interval")
    ax.plot(xz, -1 + (xz + 1) / (2 * Delta), color=MUTED, lw=1, ls=":", label="target $-1+(x+1)/(2\\Delta)$")
    ax.plot(xz, C.chebval(xz, coef), color=BLUE, label="polynomial")
    ax.set_ylim(-1.1, 1.1)
    ax.set_xlabel("$x$")
    ax.set_title(f"Zoom near −1: slope 50, error {err:.0e}")
    ax.legend(loc="lower right", fontsize=8)
    save(fig, "uniform-spectral-amplification")
    return err


# ---------------------------------------------------------------------------
# 3. Lin-Tong optimal filter
def fig_lintong():
    Delta = 0.2
    x = np.linspace(-1, 1, 6001)
    def R(l):
        inner = -1 + 2 * (x**2 - Delta**2) / (1 - Delta**2)
        den = -1 - 2 * Delta**2 / (1 - Delta**2)
        return special.eval_chebyt(l, inner) / special.eval_chebyt(l, den)
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.0))
    ax = axs[0]
    ax.axvspan(-Delta, Delta, color=SHADE, lw=0)
    for l, col in [(4, ORANGE), (12, BLUE)]:
        ax.plot(x, R(l), color=col, label=f"ℓ = {l} (degree {2*l})")
    ax.set_title("$R_\\ell(x;\\Delta)$ with Δ = 0.2")
    ax.set_xlabel("$x$")
    ax.legend(loc="upper center", fontsize=8)
    ax = axs[1]
    ax.axvspan(-Delta, Delta, color=SHADE, lw=0)
    for l, col in [(4, ORANGE), (12, BLUE)]:
        ax.semilogy(x, np.abs(R(l)) + 1e-18, color=col)
    ax.set_ylim(1e-6, 2)
    ax.set_title("Same, log scale: |R| on |x| ≥ Δ")
    ax.set_xlabel("$x$")
    save(fig, "eigenstate-filter")


# ---------------------------------------------------------------------------
# 4. Fixed-point amplitude amplification vs Grover
def fig_fixed_point():
    L, delta = 21, 0.1
    lam = np.linspace(1e-4, 1, 3000)
    gam = np.cosh(np.arccosh(1 / delta) / L)
    arg = gam * np.sqrt(1 - lam)
    TL = np.where(arg <= 1, np.cos(L * np.arccos(np.clip(arg, -1, 1))), np.cosh(L * np.arccosh(np.maximum(arg, 1))))
    P_fp = 1 - delta**2 * TL**2
    k = (L - 1) // 2
    th = np.arcsin(np.sqrt(lam))
    P_gr = np.sin((2 * k + 1) * th) ** 2
    w = (1 - 1 / gam**2)  # threshold: arg <= 1  <=>  lam >= 1 - 1/gam^2
    fig, ax = plt.subplots(figsize=(7.0, 3.0))
    ax.axvspan(w, 1, color=SHADE, lw=0)
    ax.plot(lam, P_gr, color=ORANGE, label=f"{k} Grover iterations")
    ax.plot(lam, P_fp, color=BLUE, label=f"fixed-point sequence, L = {L}, δ = {delta}")
    ax.axhline(1 - delta**2, color=MUTED, ls="--", lw=0.8)
    ax.set_xscale("log")
    ax.set_xlim(1e-3, 1)
    ax.set_xlabel("initial success probability $p_0$")
    ax.set_ylabel("final success probability")
    ax.set_title("Success probability of at least 1 − δ² for every $p_0$ above a threshold")
    ax.legend(loc="center left", fontsize=8.5)
    save(fig, "fixed-point-amplification")
    return w


# ---------------------------------------------------------------------------
# 5. Powers x^s and their Chebyshev truncation
def fig_powers():
    s, delta = 200, 1e-3
    d = int(np.ceil(np.sqrt(2 * s * np.log(2 / delta))))
    # exact Chebyshev coefficients of x^s: 2^{1-s} binom(s,(s-k)/2), k = s mod 2, with c_0 halved
    k = np.arange(s + 1)
    coef = np.zeros(s + 1)
    sel = (s - k) % 2 == 0
    logc = (1 - s) * np.log(2) + special.gammaln(s + 1) - special.gammaln((s - k[sel]) / 2 + 1) - special.gammaln((s + k[sel]) / 2 + 1)
    coef[sel] = np.exp(logc)
    coef[0] /= 2
    tr = coef.copy()
    tr[d + 1:] = 0
    x = np.linspace(-1, 1, 8001)
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.0))
    ax = axs[0]
    ax.plot(x, x**s, color=MUTED, lw=2.6, label=f"$x^{{{s}}}$")
    ax.plot(x, C.chebval(x, tr), color=BLUE, lw=1.3, label=f"truncation at degree {d}")
    ax.set_xlabel("$x$")
    ax.set_title(f"$x^{{{s}}}$ is flat except within ≈ 1/s of ±1")
    ax.legend(loc="upper center", fontsize=8)
    ax = axs[1]
    err = np.abs(C.chebval(x, tr) - x**s)
    ax.semilogy(x, err + 1e-17, color=BLUE)
    ax.axhline(delta, color=ORANGE, ls="--", lw=1, label="target δ = 10⁻³")
    ax.set_ylim(1e-8, 1e-2)
    ax.set_xlabel("$x$")
    ax.set_title(f"Error of the degree-{d} truncation")
    ax.legend(loc="upper right", fontsize=8)
    save(fig, "powers-and-exponentials")
    return d, err.max()


# ---------------------------------------------------------------------------
# 6. Steps in the angle variable
def fig_angle_steps():
    x = np.linspace(-1, 1, 6001)
    phi = np.arcsin(x)
    w = 0.08  # width in phi
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.0))
    for a, col in [(0.0, ORANGE), (1 / np.sqrt(2), BLUE), (0.97, AQUA)]:
        step = 0.5 * (1 + special.erf((phi - np.arcsin(a)) / w))
        axs[0].plot(phi, step, color=col, label=f"a = {a:.3g}")
        axs[1].plot(x, step, color=col, label=f"a = {a:.3g}")
    axs[0].set_xlabel("$\\varphi = \\arcsin x$")
    axs[0].set_title("Same erf width in the angle φ")
    axs[1].set_xlabel("$x$")
    axs[1].set_title("The same steps in x: sharper for a closer to 1")
    axs[1].legend(loc="upper left", fontsize=8)
    save(fig, "angle-variable-steps")


# ---------------------------------------------------------------------------
# 7. Sum of squares: energies versus singular values of a square root
def fig_sos():
    E = np.array([0.0005, 0.002, 0.006, 0.015, 0.04, 0.09, 0.2, 0.35, 0.55, 0.8, 1.0])
    sv = np.sqrt(E)
    fig, ax = plt.subplots(figsize=(7.2, 2.3))
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    ax.set_yticks([])
    for y, vals, col, lab in [(1.0, E, ORANGE, "energies of H + β (scaled)"),
                              (0.0, sv, BLUE, "singular values of B (scaled)")]:
        ax.hlines(y, 0, 1, color=GRID, lw=2)
        ax.plot(vals, np.full_like(vals, y), "o", color=col, ms=7, mec=SURF, mew=1.2)
        ax.text(0, y + 0.22, lab, color=INK2, fontsize=9)
    for e, s_ in zip(E[:6], sv[:6]):
        ax.plot([e, s_], [0.92, 0.08], color=MUTED, lw=0.7)
    ax.set_ylim(-0.3, 1.45)
    ax.set_xlim(-0.02, 1.02)
    ax.set_xlabel("position in the normalized range [0, 1]")
    ax.set_title("A square root spreads out the low-energy part of the spectrum")
    save(fig, "sum-of-squares")


# ---------------------------------------------------------------------------
# 8. Low-energy link: singular value cos(theta/2) of A
def fig_low_energy():
    x = np.linspace(-1, 1, 3000)
    s = np.sqrt((1 + x) / 2)
    fig, ax = plt.subplots(figsize=(6.6, 2.9))
    g = 0.02
    ax.axvspan(-1, -1 + g, color=SHADE, lw=0)
    ax.plot(x, s, color=BLUE, label="$\\sigma = \\cos(\\theta/2) = \\sqrt{(1+x)/2}$")
    ax.plot(x, (1 + x) / 2, color=MUTED, ls=":", lw=1.2, label="$(1+x)/2$ for comparison")
    ax.annotate(f"[−1, −1+{g}] goes to [0, {np.sqrt(g/2):.2f}]", xy=(-1 + g, np.sqrt(g / 2)), xytext=(-0.92, 0.72),
                fontsize=8.5, color=INK2, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    ax.set_xlabel("$x = \\cos\\theta$, eigenvalue of $H' = (H-E)/\\lambda$")
    ax.set_title("Singular value of A = ((T† + 1)/2)Π on an eigenvector of H'")
    ax.legend(loc="lower right", fontsize=8.5)
    save(fig, "low-energy-simulation")


# ---------------------------------------------------------------------------
# 9. VTAA: dyadic intervals with their own degrees
def fig_vtaa():
    kappa = 64
    K = int(np.log2(kappa))
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    for k in range(K):
        lo, hi = 2.0 ** (-k - 1), 2.0 ** (-k)
        ax.fill_between([lo, hi], 0, 2 ** (k + 1), color=BLUE, alpha=0.18 + 0.1 * (k % 2), lw=0, step="pre")
        ax.hlines(2 ** (k + 1), lo, hi, color=BLUE, lw=1.6)
        ax.text(np.sqrt(lo * hi), 2 ** (k + 1) * 1.12, f"{2**(k+1)}", ha="center", color=INK2, fontsize=8)
    ax.hlines(kappa, 1 / kappa, 1, color=ORANGE, lw=1.4, ls="--", label="one polynomial for all of [1/κ, 1]: degree ∝ κ")
    ax.set_xscale("log", base=2)
    ax.set_yscale("log", base=2)
    ax.set_xlim(1 / kappa, 1)
    ax.set_ylim(1, 2 * kappa)
    ax.set_xlabel("singular value σ (dyadic pieces of [1/κ, 1], κ = 64)")
    ax.set_ylabel("degree (relative)")
    ax.set_title("Each piece $[2^{-k-1},\\,2^{-k}]$ needs a degree that matches its own scale")
    ax.legend(loc="upper right", fontsize=8.5)
    save(fig, "variable-time-amplification")


# ---------------------------------------------------------------------------
# 10. Piecewise: smooth partition of unity and a singular target
def fig_piecewise():
    x = np.linspace(0, 1, 4000)
    edges = [0, 1 / 8, 1 / 4, 1 / 2, 1]
    w = 0.012
    H = lambda t: 0.5 * (1 + special.erf(t / w))
    wins = []
    for i in range(len(edges) - 1):
        lo, hi = edges[i], edges[i + 1]
        left = H(x - lo) if i > 0 else np.ones_like(x)
        right = 1 - H(x - hi) if i < len(edges) - 2 else np.ones_like(x)
        wins.append(left * right)
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.0))
    cols = [BLUE, ORANGE, AQUA, VIOLET]
    for wi, col in zip(wins, cols):
        axs[0].plot(x, wi, color=col)
    axs[0].plot(x, sum(wins), color=MUTED, ls=":", lw=1.2)
    axs[0].set_title("Smooth windows that sum to 1")
    axs[0].set_xlabel("$x$")
    f = np.sqrt(x)
    for wi, col in zip(wins, cols):
        axs[1].plot(x, wi * f, color=col)
    axs[1].plot(x, f, color=MUTED, lw=2.4, alpha=0.5, zorder=0, label="$\\sqrt{x}$")
    axs[1].set_title("Windows times pieces of √x")
    axs[1].set_xlabel("$x$")
    axs[1].legend(loc="upper left", fontsize=8)
    save(fig, "piecewise-qsvt")


# ---------------------------------------------------------------------------
# 11. Smooth steps: erf approximation and comparison with the best possible error
def erf_sign_error(deg, a, kgrid, xs):
    best = np.inf
    for k in kgrid:
        c = cheb_coeffs(lambda t: special.erf(k * t), 2048)
        c[deg + 1:] = 0
        c[0::2] = 0
        p = C.chebval(xs, c)
        m = np.max(np.abs(C.chebval(np.linspace(-1, 1, 4001), c)))
        p = p / max(m, 1.0)
        e = np.max(np.abs(p - np.sign(xs)))
        best = min(best, e)
    return best


def fig_smooth_steps():
    a = 0.1
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.0))
    x = np.linspace(-1, 1, 4001)
    k = 22
    c = cheb_coeffs(lambda t: special.erf(k * t), 2048)
    d = 61
    c[d + 1:] = 0
    c[0::2] = 0
    ax = axs[0]
    ax.axvspan(-a, a, color=SHADE, lw=0)
    ax.plot(x, np.sign(x), color=MUTED, lw=2.4, alpha=0.6, label="sign(x)")
    ax.plot(x, special.erf(k * x), color=ORANGE, lw=1.2, ls="--", label=f"erf({k}x)")
    ax.plot(x, C.chebval(x, c), color=BLUE, lw=1.3, label=f"degree-{d} truncation")
    ax.set_xlabel("$x$")
    ax.set_title("Sign function and its erf approximation")
    ax.legend(loc="upper left", fontsize=8)
    ax = axs[1]
    xs = np.concatenate([np.linspace(-1, -a, 1500), np.linspace(a, 1, 1500)])
    degs = np.arange(11, 152, 10)
    kgrid = np.linspace(2, 60, 59)
    err_erf = [erf_sign_error(dd, a, kgrid, xs) for dd in degs]
    m = (degs - 1) / 2
    ey = (1 - a) / np.sqrt(np.pi * a * m) * ((1 - a) / (1 + a)) ** m
    # exact best error by linear programming for a few degrees (no bound needed: best sign approximant is bounded)
    lp_d = degs[::2]
    lp_err = []
    bx = np.cos(np.linspace(0, np.pi, 1200))
    for dd in lp_d:
        half = a + (1 - a) * (1 - np.cos(np.linspace(0, np.pi, 1500))) / 2
        fx = np.concatenate([-half, half])
        cc, e = lp_minimax(fx, np.sign(fx), int(dd), bx, bound=1.0, parity="odd")
        xt = np.linspace(a, 1, 20000)
        lp_err.append(np.max(np.abs(C.chebval(xt, cc) - 1)))
    ax.semilogy(degs, err_erf, "o-", color=BLUE, ms=3.5, label="erf construction (best width)")
    ax.semilogy(lp_d, lp_err, "s", color=ORANGE, ms=4, label="best polynomial (linear program)")
    ax.semilogy(degs, ey, ":", color=INK2, lw=1.2, label="Eremenko–Yuditskii asymptotics")
    ax.set_xlabel("degree 2m + 1")
    ax.set_title("Uniform error on |x| ≥ 0.1")
    ax.legend(loc="lower left", fontsize=7.8)
    save(fig, "smooth-steps")
    return list(zip(degs, err_erf)), list(zip(lp_d, lp_err))


# ---------------------------------------------------------------------------
# 12. Smooth filters: Heaviside vs Gaussian-smoothed step, Fourier decay
def fig_smooth_filters():
    x = np.linspace(-np.pi, np.pi, 4001)
    sig = 0.15
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.0))
    axs[0].plot(x, (x > 0).astype(float), color=ORANGE, label="sharp step")
    axs[0].plot(x, 0.5 * (1 + special.erf(x / (np.sqrt(2) * sig))), color=BLUE, label="step convolved with a Gaussian")
    axs[0].set_xlim(-1, 1)
    axs[0].set_xlabel("energy (scaled)")
    axs[0].set_title("Filters on the spectral measure")
    axs[0].legend(loc="upper left", fontsize=8)
    k = np.arange(1, 200)
    sharp = 1 / (np.pi * k) * (k % 2 == 1)
    smooth = sharp * np.exp(-0.5 * (sig * k) ** 2)
    m = k % 2 == 1
    axs[1].semilogy(k[m], sharp[m], color=ORANGE, label="sharp: ∝ 1/k")
    axs[1].semilogy(k[m], smooth[m], color=BLUE, label="smoothed: $\\propto e^{-\\sigma^2k^2/2}/k$")
    axs[1].set_ylim(1e-12, 1)
    axs[1].set_xlabel("Fourier index k (evolution time)")
    axs[1].set_title("Fourier coefficients, σ = 0.15")
    axs[1].legend(loc="lower left", fontsize=8)
    save(fig, "smooth-filters")


# ---------------------------------------------------------------------------
# 13. Windows for phase estimation
def fig_qpe_windows():
    N = 64
    M = 64 * 64
    n = np.arange(N)
    rect = np.ones(N)
    kais = np.kaiser(N, 8.0)
    fig, ax = plt.subplots(figsize=(7.0, 3.0))
    for w, col, lab in [(rect, ORANGE, "rectangular window (textbook phase estimation)"),
                        (kais, BLUE, "Kaiser window, β = 8")]:
        W = np.fft.fftshift(np.abs(np.fft.fft(w / np.linalg.norm(w), M)) ** 2) / N
        f = (np.arange(M) - M / 2) / (M / N)
        ax.semilogy(f, W / W.max(), color=col, label=lab)
    ax.set_xlim(-16, 16)
    ax.set_ylim(1e-9, 2)
    ax.set_xlabel("estimate minus true phase (in units of 2π/N), N = 64")
    ax.set_ylabel("relative probability")
    ax.set_title("Tails of the phase-estimation error distribution")
    ax.legend(loc="upper right", fontsize=8.3)
    save(fig, "phase-estimation-windows")


# ---------------------------------------------------------------------------
# 14. Free regions: constrained minimax vs erf truncation at the same degree
def fig_free_regions():
    a, d = 0.1, 41
    fx = np.concatenate([np.linspace(-1, -a, 400), np.linspace(a, 1, 400)])
    bx = np.cos(np.linspace(0, np.pi, 2000))
    coef, e_lp = lp_minimax(fx, np.sign(fx), d, bx, bound=1.0, parity="odd")
    best, ck = np.inf, None
    for k in np.linspace(3, 40, 75):
        c = cheb_coeffs(lambda t: special.erf(k * t), 2048)
        c[d + 1:] = 0
        c[0::2] = 0
        mx = np.max(np.abs(C.chebval(bx, c)))
        c = c / max(mx, 1)
        e = np.max(np.abs(C.chebval(fx, c) - np.sign(fx)))
        if e < best:
            best, ck = e, c
    x = np.linspace(-1, 1, 6001)
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.0))
    for ax in axs:
        ax.axvspan(-a, a, color=SHADE, lw=0)
    axs[0].plot(x, C.chebval(x, ck), color=ORANGE, label=f"erf truncation, error {best:.3f}")
    axs[0].plot(x, C.chebval(x, coef), color=BLUE, label=f"constrained minimax, error {e_lp:.3f}")
    axs[0].set_title(f"Degree {d}, not fitted on |x| < {a}")
    axs[0].set_xlabel("$x$")
    axs[0].legend(loc="upper left", fontsize=8, frameon=False)
    xr = np.linspace(a, 1, 3000)
    axs[1].plot(xr, C.chebval(xr, ck) - 1, color=ORANGE)
    axs[1].plot(xr, C.chebval(xr, coef) - 1, color=BLUE)
    axs[1].set_xlim(0, 1)
    axs[1].set_title("Error P(x) − 1 on [a, 1]: one-sided")
    axs[1].set_xlabel("$x$")
    save(fig, "free-regions")
    return best, e_lp


# ---------------------------------------------------------------------------
# 15. Chebyshev truncation vs Jackson damping (bounded!)
def jackson(N):
    k = np.arange(N)
    q = np.pi / (N + 1)
    return ((N - k + 1) * np.cos(q * k) + np.sin(q * k) / np.tan(q)) / (N + 1)


def fig_truncation():
    d = 40
    amp = 0.9
    f = lambda t: amp * np.sign(t)
    # exact Chebyshev coefficients of sign: 4/(pi k) (-1)^((k-1)/2) for odd k
    k = np.arange(d + 1)
    c = np.zeros(d + 1)
    odd = k % 2 == 1
    c[odd] = amp * 4 / (np.pi * k[odd]) * (-1) ** ((k[odd] - 1) // 2)
    g = jackson(d + 1)
    x = np.linspace(-1, 1, 6001)
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.0))
    pt, pj = C.chebval(x, c), C.chebval(x, c * g)
    ci = cheb_coeffs(f, d)
    pi_ = C.chebval(x, ci)
    axs[0].axhline(1, color=MUTED, ls="--", lw=0.8)
    axs[0].axhline(-1, color=MUTED, ls="--", lw=0.8)
    axs[0].plot(x, f(x), color=MUTED, lw=2.4, alpha=0.5, label="0.9 · sign(x)")
    axs[0].plot(x, pt, color=ORANGE, lw=1.2, label=f"truncation, max {np.abs(pt).max():.2f}")
    axs[0].plot(x, pj, color=BLUE, lw=1.5, label=f"Jackson damping, max {np.abs(pj).max():.2f}")
    axs[0].set_ylim(-1.25, 1.35)
    axs[0].set_xlabel("$x$")
    axs[0].set_title(f"Degree {d}: Gibbs overshoot versus damping")
    axs[0].legend(loc="upper left", fontsize=7.8)
    axs[1].plot(k, np.ones_like(k, dtype=float), color=ORANGE, label="truncation: g_k = 1")
    axs[1].plot(k, g, color=BLUE, label="Jackson factors g_k")
    axs[1].set_xlabel("Chebyshev index $k$")
    axs[1].set_title("Damping factors")
    axs[1].legend(loc="lower left", fontsize=8)
    save(fig, "chebyshev-truncation")
    return np.abs(pt).max(), np.abs(pj).max(), np.abs(pi_).max()


# ---------------------------------------------------------------------------
# 16. Jacobi-Anger
def fig_jacobi_anger():
    t = 30
    k = np.arange(0, 80)
    J = np.abs(special.jv(k, t))
    fig, ax = plt.subplots(figsize=(7.0, 2.9))
    ax.semilogy(k, J + 1e-300, "o-", color=BLUE, ms=3)
    ax.axvline(t, color=MUTED, ls="--", lw=0.8)
    ax.text(t + 1.5, 1e-9, "k = t", color=INK2, fontsize=8.5)
    ax.set_ylim(1e-16, 1)
    ax.set_xlabel("Chebyshev index $k$")
    ax.set_ylabel("$|J_k(t)|$")
    ax.set_title("Coefficients of $e^{-ixt}$, t = 30: superexponential decay after k ≈ t")
    save(fig, "jacobi-anger")


# ---------------------------------------------------------------------------
# 17. Polynomials for 1/x: CKS truncation vs Chebyshev iteration
def fig_inverse():
    kappa = 20
    a = 1 / kappa
    xs = np.linspace(a, 1, 4000)
    eps_list = np.logspace(-1.5, -8, 12)
    # Chebyshev iteration: P = (1 - R_n(x^2))/x, error |R_n(x^2)|/x <= kappa / T_n((1+a^2)/(1-a^2))
    z0 = (1 + a**2) / (1 - a**2)
    def cheb_iter_deg(eps):
        n = 1
        while kappa / np.cosh(n * np.arccosh(z0)) > eps:
            n += 1
        return 2 * n - 1
    # CKS: f_b = (1-(1-x^2)^b)/x, truncated; search over b and truncation degree
    cache = {}
    def coeffs_b(b):
        if b not in cache:
            N = 1 << int(np.ceil(np.log2(2 * b + 2)))
            cache[b] = cheb_coeffs(lambda t: (1 - (1 - t**2) ** b) / t, N)
        return cache[b]
    def cks_deg(eps):
        best = None
        for b in np.unique(np.round(np.geomspace(kappa**2 * 0.3, kappa**2 * np.log(kappa / eps) * 1.5, 40)).astype(int)):
            if kappa * (1 - a**2) ** b > eps:
                continue
            c = coeffs_b(int(b))
            lo, hi = 1, len(c) - 1
            if np.max(np.abs(C.chebval(xs, c[:hi + 1]) - 1 / xs)) > eps:
                continue
            while lo < hi:
                mid = (lo + hi) // 2
                cm = c[:mid + 1]
                if np.max(np.abs(C.chebval(xs, cm) - 1 / xs)) <= eps:
                    hi = mid
                else:
                    lo = mid + 1
            dd = lo if lo % 2 == 1 else lo + 1
            best = dd if best is None else min(best, dd)
        return best
    d_ci = [cheb_iter_deg(e) for e in eps_list]
    d_cks = [cks_deg(e) for e in eps_list]
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.0))
    L = np.log10(1 / eps_list)
    axs[0].plot(L, d_cks, "o-", color=ORANGE, ms=3.5, label="CKS polynomial, truncated")
    axs[0].plot(L, d_ci, "o-", color=BLUE, ms=3.5, label="Chebyshev iteration")
    axs[0].set_xlabel("$\\log_{10}(1/\\varepsilon)$, error in 1/x on [1/κ, 1]")
    axs[0].set_ylabel("degree")
    axs[0].set_title("Degree needed, κ = 20")
    axs[0].legend(loc="upper left", fontsize=8)
    eps = 1e-3
    n = (cheb_iter_deg(eps) + 1) // 2
    x = np.linspace(-1, 1, 8001)
    R = np.cosh(0) * 0
    y = x**2
    arg = (1 + a**2 - 2 * y) / (1 - a**2)
    Tn = np.where(np.abs(arg) <= 1, np.cos(n * np.arccos(np.clip(arg, -1, 1))), np.cosh(n * np.arccosh(np.abs(arg))) * np.sign(arg) ** n)
    Rn = Tn / np.cosh(n * np.arccosh(z0))
    P = np.where(np.abs(x) < 1e-12, 0, (1 - Rn) / np.where(x == 0, 1, x))
    axs[1].plot(x, P / kappa, color=BLUE, label="Chebyshev iteration / κ")
    xx = np.concatenate([np.linspace(-1, -a, 500), [np.nan], np.linspace(a, 1, 500)])
    axs[1].plot(xx, 1 / (kappa * xx), color=MUTED, ls=":", lw=1.3, label="1/(κx)")
    axs[1].axvspan(-a, a, color=SHADE, lw=0)
    axs[1].set_ylim(-1.6, 1.6)
    axs[1].set_xlabel("$x$")
    axs[1].set_title(f"Degree {2*n-1}: peak ≈ 1.5κ in the gap")
    axs[1].legend(loc="lower right", fontsize=8)
    save(fig, "inverse-polynomials")
    return list(zip(eps_list, d_cks, d_ci)), np.max(np.abs(P / kappa))


# ---------------------------------------------------------------------------
# 18. Convex optimization example: 1/(2 kappa x) on [1/kappa, 1] with |P| <= 0.999 at nodes
def fig_convex():
    kappa, d = 10, 61
    fx = np.concatenate([np.linspace(-1, -1 / kappa, 500), np.linspace(1 / kappa, 1, 500)])
    fy = 1 / (2 * kappa * fx)
    nodes = np.cos(np.pi * (np.arange(4 * d) + 0.5) / (4 * d))
    coef, e = lp_minimax(fx, fy, d, nodes, bound=0.999, parity="odd")
    x = np.linspace(-1, 1, 6001)
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.0))
    axs[0].axvspan(-1 / kappa, 1 / kappa, color=SHADE, lw=0)
    axs[0].plot(x, C.chebval(x, coef), color=BLUE, label=f"optimized, degree {d}")
    xx = np.concatenate([np.linspace(-1, -1 / kappa, 400), [np.nan], np.linspace(1 / kappa, 1, 400)])
    axs[0].plot(xx, 1 / (2 * kappa * xx), color=MUTED, ls=":", lw=1.3, label="1/(2κx)")
    axs[0].set_title(f"Target 1/(2κx) on 1/κ ≤ |x| ≤ 1, κ = {kappa}")
    axs[0].set_xlabel("$x$")
    axs[0].legend(loc="lower right", fontsize=8)
    xr = np.linspace(1 / kappa, 1, 3000)
    axs[1].plot(xr, C.chebval(xr, coef) - 1 / (2 * kappa * xr), color=BLUE)
    axs[1].set_title(f"Error on [1/κ, 1]: max {e:.1e}")
    axs[1].set_xlabel("$x$")
    save(fig, "convex-optimization")
    return e, np.max(np.abs(C.chebval(x, coef)))


# ---------------------------------------------------------------------------
# 19. Even and odd parts
def fig_even_odd():
    x = np.linspace(-1, 1, 2000)
    f = 0.8 * np.exp(-((x - 0.35) ** 2) / 0.08)
    fe, fo = 0.5 * (f + f[::-1]), 0.5 * (f - f[::-1])
    fig, ax = plt.subplots(figsize=(6.8, 2.9))
    ax.plot(x, f, color=MUTED, lw=2.6, alpha=0.6, label="target f (no parity)")
    ax.plot(x, fe, color=BLUE, label="even part (f(x) + f(−x))/2")
    ax.plot(x, fo, color=ORANGE, label="odd part (f(x) − f(−x))/2")
    ax.set_xlabel("$x$")
    ax.set_title("Each part is a valid QSVT target; an LCU adds them")
    ax.legend(loc="upper left", fontsize=8.3)
    save(fig, "even-odd-lcu")


# ---------------------------------------------------------------------------
# 20. Real part only: |P(±1)| = 1 but Re P is free
def qsp_P(phis, x):
    out = np.empty(len(x), dtype=complex)
    for i, xi in enumerate(x):
        s = np.sqrt(1 - xi**2)
        W = np.array([[xi, 1j * s], [1j * s, xi]])
        U = np.diag([np.exp(1j * phis[0]), np.exp(-1j * phis[0])])
        for p in phis[1:]:
            U = U @ W @ np.diag([np.exp(1j * p), np.exp(-1j * p)])
        out[i] = U[0, 0]
    return out


def fig_real_part():
    phis = [np.pi / 4, 0.35, -0.6, 0.35, np.pi / 4]  # symmetric phases, degree 4
    x = np.linspace(-1, 1, 1500)
    P = qsp_P(phis, x)
    fig, ax = plt.subplots(figsize=(6.8, 2.9))
    ax.plot(x, np.abs(P), color=MUTED, lw=2.4, alpha=0.6, label="|P(x)|")
    ax.plot(x, P.real, color=BLUE, label="Re P(x)")
    ax.plot(x, P.imag, color=ORANGE, label="Im P(x)")
    ax.plot([-1, 1], np.abs(qsp_P(phis, np.array([-1.0, 1.0]))), "o", color=INK2, ms=4)
    ax.set_xlabel("$x$")
    ax.set_title("Symmetric phase factors (π/4, 0.35, −0.6, 0.35, π/4): |P(±1)| = 1")
    ax.legend(loc="lower center", fontsize=8.3, ncol=3)
    ax.set_ylim(-1.15, 1.25)
    save(fig, "real-part")


# ---------------------------------------------------------------------------
# 21. QET-U: cos(tau (E - c)/2)
def fig_qetu():
    E = np.linspace(0, 1, 2000)
    tau = 0.8 * np.pi
    fig, ax = plt.subplots(figsize=(6.8, 2.9))
    for c, col in [(0.0, BLUE), (-0.25, ORANGE)]:
        ax.plot(E, np.cos(tau * (E - c) / 2), color=col, label=f"shift c = {c}")
    ax.axhline(0.5, color=MUTED, ls="--", lw=0.8)
    ax.set_xlabel("eigenvalue E of H (scaled to [0, 1])")
    ax.set_ylabel("$x = \\cos(\\tau(E-c)/2)$")
    ax.set_title("QET-U variable for τ = 0.8π: the shift c moves the energy of a fixed threshold in x")
    ax.title.set_fontsize(9.2)
    ax.legend(loc="lower left", fontsize=8.5)
    save(fig, "qet-u")


# ---------------------------------------------------------------------------
# 22. Recursive QSVT iterates of (3x - x^3)/2
def fig_recursive():
    x = np.linspace(-1, 1, 4001)
    y = x.copy()
    fig, ax = plt.subplots(figsize=(6.8, 2.9))
    cols = [MUTED, "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]
    ax.plot(x, y, color=cols[0], lw=1, label="x")
    for k in range(1, 7):
        y = (3 * y - y**3) / 2
        ax.plot(x, y, color=cols[k], label=f"{k} step{'s' if k > 1 else ''}, degree {3**k}")
    ax.set_xlabel("$x$")
    ax.set_title("Iterates of (3x − x³)/2: degree 3^k after k steps")
    ax.legend(loc="lower right", fontsize=7.5, ncol=2)
    save(fig, "recursive-qsvt")


# ---------------------------------------------------------------------------
# 23. Random Chebyshev sampling: |a_j|/||a||_1 for e^{-beta (x+1)}
def fig_random_cheb():
    beta = 8
    c = cheb_coeffs(lambda t: np.exp(-beta * (t + 1) / 2), 200)
    p = np.abs(c) / np.abs(c).sum()
    j = np.arange(len(c))
    mean_deg = (p * j).sum()
    fig, ax = plt.subplots(figsize=(6.8, 2.8))
    ax.bar(j[:30], p[:30], color=BLUE, width=0.75)
    ax.axvline(mean_deg, color=ORANGE, ls="--", lw=1.2)
    ax.text(mean_deg + 0.4, p.max() * 0.85, f"mean degree {mean_deg:.1f}", color=INK2, fontsize=8.5)
    ax.set_xlabel("Chebyshev degree j")
    ax.set_ylabel("$|a_j| / \\|a\\|_1$")
    ax.set_title("Sampling distribution for $e^{-4(x+1)}$; ‖a‖₁ = " + f"{np.abs(c).sum():.2f}")
    save(fig, "random-chebyshev-sampling")
    return mean_deg, np.abs(c).sum(), np.max(np.nonzero(np.abs(c) > 1e-10))


# ---------------------------------------------------------------------------
# 24. LCHS kernels
def fig_lchs():
    k = np.linspace(0, 400, 4000)
    orig = 1 / (np.pi * (1 + k**2))
    fig, ax = plt.subplots(figsize=(6.8, 2.9))
    ax.loglog(k[1:], orig[1:], color=ORANGE, label="original weight 1/(π(1+k²))")
    for beta, col in [(0.7, BLUE), (0.85, AQUA)]:
        z = (1 + 1j * k) ** beta
        f = 1 / (2 * np.pi * np.exp(-(2**beta)) * np.exp(z))
        ax.loglog(k[1:], np.abs(f / (1 - 1j * k))[1:], color=col, label=f"improved kernel, β = {beta}")
    ax.set_ylim(1e-16, 1)
    ax.set_xlabel("integration variable k")
    ax.set_ylabel("|integrand weight|")
    ax.set_title("Decay of the LCHS weight: truncation at |k| ≤ K")
    ax.legend(loc="lower left", fontsize=8.3)
    save(fig, "lchs-kernels")


# ---------------------------------------------------------------------------
# 25. Newman rational vs polynomial for |x|
def fig_newman():
    xs = np.concatenate([np.linspace(-1, -1e-6, 20000), np.linspace(1e-6, 1, 20000), [0.0]])
    ns = np.arange(2, 41, 2)
    rat_err = []
    for n in ns:
        a = np.exp(-1 / np.sqrt(n))
        roots = a ** np.arange(n)
        p = lambda t: np.prod(t[:, None] + roots[None, :], axis=1)
        r = xs * (p(xs) - p(-xs)) / (p(xs) + p(-xs))
        rat_err.append(np.max(np.abs(r - np.abs(xs))))
    polyd = np.arange(2, 41, 2)
    pol_err = []
    for d in polyd:
        c = cheb_coeffs(np.abs, int(d))
        pol_err.append(np.max(np.abs(C.chebval(xs, c) - np.abs(xs))))
    fig, ax = plt.subplots(figsize=(6.8, 2.9))
    ax.semilogy(polyd, pol_err, "o-", color=ORANGE, ms=3.5, label="polynomial (Chebyshev interpolant), degree d")
    ax.semilogy(ns, rat_err, "o-", color=BLUE, ms=3.5, label="Newman rational function, degree n")
    ax.semilogy(ns, 3 * np.exp(-np.sqrt(ns)), ":", color=INK2, lw=1.2, label="bound $3e^{-\\sqrt{n}}$")
    ax.set_xlabel("degree")
    ax.set_title("Approximating |x| on [−1, 1]")
    ax.legend(loc="upper right", fontsize=8.3)
    save(fig, "rational-and-exponential-sums")
    return list(zip(ns, rat_err)), list(zip(polyd, pol_err))


# ---------------------------------------------------------------------------
# Two pictures of the angle variable
def fig_semicircle():
    """Equal steps of the angle on a half circle and their projections onto [-1, 1]."""
    d = 16
    fig, ax = plt.subplots(figsize=(7.2, 3.3))
    th = np.linspace(0, np.pi, 400)
    ax.plot(np.cos(th), np.sin(th), color=MUTED, lw=1.2)
    ax.plot([-1, 1], [0, 0], color=INK2, lw=1.2)
    nodes = np.pi * (np.arange(d + 1)) / d
    for t in nodes:
        ax.plot([np.cos(t), np.cos(t)], [0, np.sin(t)], color=GRID, lw=0.9, zorder=1)
    ax.plot(np.cos(nodes), np.sin(nodes), "o", color=BLUE, ms=4.5, zorder=3)
    ax.plot(np.cos(nodes), 0 * nodes, "o", color=ORANGE, ms=4.5, zorder=3)
    mid = d // 2
    ax.annotate("", xy=(np.cos(nodes[mid]), -0.13), xytext=(np.cos(nodes[mid + 1]), -0.13),
                arrowprops=dict(arrowstyle="<->", color=INK2, lw=0.9))
    ax.text((np.cos(nodes[mid]) + np.cos(nodes[mid + 1])) / 2, -0.27, "about $\\pi/d$", ha="center", color=INK2, fontsize=9)
    ax.annotate("spacing of order $1/d^2$", xy=(-0.99, -0.04), xytext=(-1.16, -0.3),
                arrowprops=dict(arrowstyle="->", color=INK2, lw=0.9), color=INK2, fontsize=9, ha="left")
    ax.text(0.0, 1.07, "equal steps of the angle $\\theta$", ha="center", color=BLUE, fontsize=9)
    ax.text(0.5, -0.27, "projections $x=\\cos\\theta$", ha="left", color=ORANGE, fontsize=9)
    ax.text(-1, 0.07, "$-1$", ha="right", color=INK2, fontsize=9)
    ax.text(1, 0.07, " $1$", ha="left", color=INK2, fontsize=9)
    ax.set_aspect("equal")
    ax.set_xlim(-1.18, 1.18)
    ax.set_ylim(-0.38, 1.16)
    ax.axis("off")
    save(fig, "semicircle")


def fig_roots_and_edges():
    """The same points of the circle in the variables sigma = cos(vartheta) and x = cos(2 vartheta) = 2 sigma^2 - 1."""
    n = 12
    fig, ax = plt.subplots(figsize=(7.2, 3.5))
    th = np.linspace(0, np.pi / 2, 300)
    ax.plot(np.cos(th), np.sin(th), color=MUTED, lw=1.2)
    nodes = (np.pi / 2) * np.arange(n + 1) / n
    sig = np.cos(nodes)
    x = 2 * sig ** 2 - 1
    y_s, y_x = 0.0, 1.28
    ax.plot([0, 1], [y_s, y_s], color=INK2, lw=1.2)
    ax.plot([0, 1], [y_x, y_x], color=INK2, lw=1.2)
    for t, s_, x_ in zip(nodes, sig, x):
        ax.plot([s_, s_], [y_s, np.sin(t)], color=GRID, lw=0.9, zorder=1)
        ax.plot([s_, (x_ + 1) / 2], [np.sin(t), y_x], color=GRID, lw=0.9, zorder=1, ls=(0, (3, 2)))
    ax.plot(sig, np.sin(nodes), "o", color=BLUE, ms=4.5, zorder=3)
    ax.plot(sig, 0 * sig + y_s, "o", color=ORANGE, ms=4.5, zorder=3)
    ax.plot((x + 1) / 2, 0 * x + y_x, "o", color=AQUA, ms=4.5, zorder=3)
    ax.text(1.04, y_s, "$\\sigma=\\cos\\vartheta$", va="center", color=ORANGE, fontsize=9.5)
    ax.text(1.04, y_x, "$x=\\cos 2\\vartheta=2\\sigma^2-1$", va="center", color=AQUA, fontsize=9.5)
    ax.text(0, y_s - 0.11, "$\\sigma=0$", ha="center", color=INK2, fontsize=9)
    ax.text(1, y_s - 0.11, "$\\sigma=1$", ha="center", color=INK2, fontsize=9)
    ax.text(0, y_x + 0.07, "$x=-1$", ha="center", color=INK2, fontsize=9)
    ax.text(1, y_x + 0.07, "$x=1$", ha="center", color=INK2, fontsize=9)
    ax.text(-0.05, 0.62, "equal steps\nof $\\vartheta$", ha="right", va="center", color=BLUE, fontsize=9)
    ax.set_aspect("equal")
    ax.set_xlim(-0.55, 1.75)
    ax.set_ylim(-0.2, 1.45)
    ax.axis("off")
    save(fig, "roots-and-edges")


if __name__ == "__main__":
    which = sys.argv[1:]
    funcs = {name[4:]: f for name, f in globals().items() if name.startswith("fig_") and callable(f)}
    for name, f in funcs.items():
        if which and name not in which:
            continue
        r = f()
        if r is not None:
            print("   result:", r)
