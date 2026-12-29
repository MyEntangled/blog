"""Energy-window polynomials: the chain from the target to the circuit.

Run:  python3 scripts/qsp/window_chain.py [sweep complex phases plot]
Results go to scripts/qsp/window_chain.json (every step reads what the earlier steps stored), the
figures to public/qsp/figures. The guide page "Polynomials for the energy window of a state" quotes them.

  sweep    smallest degree of the real-part design against the error, for a small and a large window
  complex  the complex target 0.9 exp(-i tau (x+1)) on the window under a certified bound |P| <= 0.98
  phases   generalized-QSP rotations for z^d P((z + 1/z)/2) and a check of the whole chain
  plot     the two figures
"""
import json
import os
import sys
import time
import numpy as np
import numpy.polynomial.chebyshev as C
from scipy import optimize
from figs import plt, save, BLUE, ORANGE, AQUA, VIOLET, INK2, MUTED, SHADE, lp_minimax
from proposals import cheb_nodes, ez_bound, interval_cheb, min_degree

AMP = 0.9
HERE = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(HERE, "window_chain.json")


def load():
    if os.path.exists(STORE):
        with open(STORE) as fh:
            return json.load(fh)
    return {}


def dump(data):
    with open(STORE, "w") as fh:
        json.dump(data, fh, indent=1)


# ---------------------------------------------------------------------------
# 1. Degree of the real-part design against the error
def real_degree(tau, g, tol, hi=None):
    f = lambda x: AMP * np.cos(tau * (x + 1))
    fx = interval_cheb(-1, -1 + g, 300)
    xs = np.linspace(-1, -1 + g, 4000)

    def ok(d):
        m = 12 * d
        try:
            coef, _ = lp_minimax(fx, f(fx), d, cheb_nodes(m), bound=ez_bound(d, m))
        except RuntimeError:
            return False
        return np.max(np.abs(C.chebval(xs, coef) - f(xs))) <= tol

    return min_degree(ok, 2, hi or int(2 * tau * np.sqrt(2 * g) + 90))


def sweep():
    data = load()
    rows = data.get("sweep", [])
    done = {(r[0], r[1], r[2]) for r in rows}
    cases = [(200, 0.005), (200, 0.08), (400, 0.005), (400, 0.04)]
    for tau, g in cases:
        for k in [2, 3, 4, 5, 6]:
            if (tau, g, k) in done:
                continue
            t0 = time.time()
            d = real_degree(tau, g, 10.0 ** (-k))
            rows.append([tau, g, k, d])
            data["sweep"] = rows
            dump(data)
            print(f"  tau={tau} gamma={g} eps=1e-{k}: degree {d}  ({time.time()-t0:.0f}s)", flush=True)
    return rows


# ---------------------------------------------------------------------------
# 2. The complex target under a certified bound
def lp_complex(fx, fz, d, m_factor=12, rho=0.98, K=16):
    """Minimize max |P(x_i) - f_i| over complex polynomials P of degree d, with |P| <= rho on [-1, 1].

    The disk is replaced by a regular K-gon inside it: Re(e^{-i phi} w) <= r cos(pi/K) for the K directions
    phi implies |w| <= r. For the bound, r = rho cos(d pi / 2m) at the m Chebyshev nodes, and the
    Ehlich-Zeller inequality (applied to Re(e^{-i phi} P) for every phi) gives |P| <= rho on [-1, 1].
    Returns the complex Chebyshev coefficients and the value of the linear program.
    """
    m = m_factor * d
    xb = cheb_nodes(m)
    ks = np.arange(d + 1)
    Tf = np.cos(np.outer(np.arccos(np.clip(fx, -1, 1)), ks))
    Tb = np.cos(np.outer(np.arccos(xb), ks))
    phis = 2 * np.pi * np.arange(K) / K
    n = d + 1
    rows, rhs = [], []
    for ph in phis:
        c, s = np.cos(ph), np.sin(ph)
        rows.append(np.hstack([c * Tf, s * Tf, -np.ones((len(fx), 1))]))
        rhs.append(c * fz.real + s * fz.imag)
        rows.append(np.hstack([c * Tb, s * Tb, np.zeros((m, 1))]))
        rhs.append(np.full(m, rho * ez_bound(d, m) * np.cos(np.pi / K)))
    cost = np.zeros(2 * n + 1)
    cost[-1] = 1.0
    res = optimize.linprog(cost, A_ub=np.vstack(rows), b_ub=np.concatenate(rhs),
                           bounds=[(None, None)] * (2 * n) + [(0, None)], method="highs")
    if not res.success:
        raise RuntimeError(res.message)
    return res.x[:n] + 1j * res.x[n:2 * n], res.x[-1]


def complex_case(tau=200, g=0.02, tol=1e-4, rho=0.98):
    f = lambda x: AMP * np.exp(-1j * tau * (x + 1))
    fx = interval_cheb(-1, -1 + g, 300)
    xs = np.linspace(-1, -1 + g, 4000)
    best = {}

    def ok(d):
        try:
            coef, _ = lp_complex(fx, f(fx), d, rho=rho)
        except RuntimeError:
            return False
        err = np.max(np.abs(C.chebval(xs, coef) - f(xs)))
        if err <= tol:
            best[d] = coef
        return err <= tol

    d = min_degree(ok, 8, int(2 * tau * np.sqrt(2 * g) + 90))
    coef = best[d]
    th = np.linspace(0, np.pi, 400001)
    pmax = np.max(np.abs(C.chebval(np.cos(th), coef)))
    err = np.max(np.abs(C.chebval(xs, coef) - f(xs)))
    return d, coef, err, pmax


def complex_step():
    data = load()
    t0 = time.time()
    tau, g = 200, 0.02
    d, coef, err, pmax = complex_case(tau, g)
    data["complex"] = {"tau": tau, "gamma": g, "degree": int(d), "error": float(err), "max_abs": float(pmax),
                       "rho": 0.98, "re": coef.real.tolist(), "im": coef.imag.tolist()}
    dump(data)
    print(f"  complex target tau={tau} gamma={g}: degree {d}, error {err:.2e}, max|P| {pmax:.5f} ({time.time()-t0:.0f}s)")


# ---------------------------------------------------------------------------
# 3. Generalized-QSP rotations and a check of the chain
def laurent_to_poly(coef):
    """F(z) = z^d P((z + 1/z)/2) as coefficients f_0..f_2d, for P = sum_k c_k T_k."""
    d = len(coef) - 1
    f = np.zeros(2 * d + 1, dtype=complex)
    f[d] = coef[0]
    for k in range(1, d + 1):
        f[d + k] += coef[k] / 2
        f[d - k] += coef[k] / 2
    return f


def complementary(f, N=1 << 16):
    """A polynomial G of the same degree with |F|^2 + |G|^2 = 1 on the unit circle (the outer one).

    log|G| = (1/2) log(1 - |F|^2) on the circle; the analytic function with this real part is
    s_0 + 2 sum_{k>=1} s_k z^k, where s_k are the Fourier coefficients of log|G|.
    """
    n = len(f) - 1
    z = np.exp(2j * np.pi * np.arange(N) / N)
    Fz = np.polyval(f[::-1], z)
    S = 0.5 * np.log(1 - np.abs(Fz) ** 2)
    s = np.fft.fft(S) / N
    a = np.zeros(N, dtype=complex)
    a[0] = s[0]
    a[1:N // 2] = 2 * s[1:N // 2]
    G = np.exp(np.fft.ifft(a) * N)
    g = np.fft.fft(G) / N
    tail = np.max(np.abs(g[n + 1:N // 2])) if N // 2 > n + 1 else 0.0
    return g[:n + 1], tail


def gqsp_rotations(f, g):
    """Layer stripping. The circuit is v(z) = R_n A R_{n-1} A ... A R_0 e_0 with A = diag(z, 1),
    and v = (F, G). Returns the unitaries R_0..R_n (2x2 arrays)."""
    n = len(f) - 1
    v = np.vstack([f, g]).astype(complex)        # 2 x (n+1), column k is the coefficient of z^k
    Rs = []
    for deg in range(n, 0, -1):
        hi, lo = v[:, deg].copy(), v[:, 0].copy()
        nh, nl = np.linalg.norm(hi), np.linalg.norm(lo)
        if nh < 1e-14 and nl < 1e-14:
            raise RuntimeError("degenerate layer")
        if nh >= nl:
            r1 = hi / nh
            r2 = np.array([-np.conj(r1[1]), np.conj(r1[0])])
        else:
            r2 = lo / nl
            r1 = np.array([np.conj(r2[1]), -np.conj(r2[0])])
        R = np.column_stack([r1, r2])            # columns r1, r2; R^dagger has rows r1^dagger, r2^dagger
        w = R.conj().T @ v[:, :deg + 1]
        # top row: no constant term, divide by z; bottom row: no z^deg term
        v = np.vstack([w[0, 1:deg + 1], w[1, 0:deg]])
        Rs.append(R)
    v0 = v[:, 0]
    v0 = v0 / np.linalg.norm(v0)
    R0 = np.column_stack([v0, np.array([-np.conj(v0[1]), np.conj(v0[0])])])
    Rs.append(R0)
    return Rs[::-1]


def circuit_top(Rs, z):
    """Top-left entry and bottom-left entry of R_n A ... A R_0 for the numbers z (array)."""
    top = np.empty(len(z), dtype=complex)
    bot = np.empty(len(z), dtype=complex)
    for i, zz in enumerate(z):
        v = Rs[0][:, 0].copy()
        for R in Rs[1:]:
            v = R @ (np.array([zz, 1.0]) * v)
        top[i], bot[i] = v
    return top, bot


def phases_step():
    data = load()
    c = data["complex"]
    tau, g, d = c["tau"], c["gamma"], c["degree"]
    coef = np.array(c["re"]) + 1j * np.array(c["im"])
    f = laurent_to_poly(coef)
    gco, tail = complementary(f)
    z = np.exp(1j * np.linspace(0, 2 * np.pi, 4001))
    unit = np.max(np.abs(np.abs(np.polyval(f[::-1], z)) ** 2 + np.abs(np.polyval(gco[::-1], z)) ** 2 - 1))
    Rs = gqsp_rotations(f, gco)
    top, bot = circuit_top(Rs, z)
    rec = np.max(np.abs(top - np.polyval(f[::-1], z)))
    # the whole chain on the window: z^{-d} * (top entry) against 0.9 exp(-i tau (x+1))
    xs = np.linspace(-1, -1 + g, 2001)
    zw = np.exp(1j * np.arccos(xs))
    topw, _ = circuit_top(Rs, zw)
    chain = np.max(np.abs(zw ** (-d) * topw - AMP * np.exp(-1j * tau * (xs + 1))))
    # same with the other eigenvalue of the walk operator
    topw2, _ = circuit_top(Rs, 1 / zw)
    chain2 = np.max(np.abs((1 / zw) ** (-d) * topw2 - AMP * np.exp(-1j * tau * (xs + 1))))
    thetas = [float(np.arctan2(abs(R[1, 0]), abs(R[0, 0]))) for R in Rs]
    data["phases"] = {"rotations": len(Rs), "controlled_steps": 2 * d, "uncontrolled_steps": d,
                      "tail_of_G": float(tail), "unitarity_defect": float(unit), "reconstruction_error": float(rec),
                      "chain_error": float(max(chain, chain2)), "min_success_probability": float((AMP - c["error"]) ** 2),
                      "theta": thetas}
    dump(data)
    print(f"  GQSP: {len(Rs)} rotations for degree {2*d}; tail of G {tail:.1e}; |F|^2+|G|^2-1 {unit:.1e}; "
          f"reconstruction {rec:.1e}; chain error on the window {max(chain, chain2):.2e}")


# ---------------------------------------------------------------------------
# 4. Figures
def plot():
    data = load()
    # (a) degree against the error
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.1))
    ax = axs[0]
    cols = [ORANGE, BLUE, AQUA, VIOLET]
    cases = sorted({(r[0], r[1]) for r in data["sweep"]})
    for (tau, g), col in zip(cases, cols):
        pts = sorted((r[2], r[3]) for r in data["sweep"] if r[0] == tau and r[1] == g and r[3])
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "o-", color=col, ms=4,
                label=f"τ = {tau}, γ = {g:g}  (τγ = {tau*g:g})")
        ax.axhline(tau * np.sqrt(2 * g), color=col, lw=0.9, ls=":")
    ax.set_xlabel("$\\log_{10}(1/\\varepsilon)$")
    ax.set_ylabel("degree")
    ax.set_title("Degree against the error")
    ax.legend(loc="upper left", fontsize=7.4)
    ax = axs[1]
    for (tau, g), col in zip(cases, cols):
        pts = sorted((r[2], r[3]) for r in data["sweep"] if r[0] == tau and r[1] == g and r[3])
        L = np.array([p[0] for p in pts]) * np.log(10)
        dd = np.array([p[1] for p in pts], dtype=float)
        ax.plot(L, dd / np.sqrt(tau * L), "o-", color=col, ms=4)
    ax.set_xlabel("$\\ln(1/\\varepsilon)$")
    ax.set_ylabel("degree / $\\sqrt{\\tau\\ln(1/\\varepsilon)}$")
    ax.set_title("Degree relative to the scale for small τγ")
    save(fig, "energy-window-error")

    # (b) the polynomial for the complex target and its rotations
    c = data["complex"]
    coef = np.array(c["re"]) + 1j * np.array(c["im"])
    tau, g, d = c["tau"], c["gamma"], c["degree"]
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.1))
    ax = axs[0]
    x = np.linspace(-1, -0.9, 6000)
    P = C.chebval(x, coef)
    ax.axvspan(-1, -1 + g, color=SHADE, lw=0)
    ax.plot(x, P.real, color=BLUE, label="Re $P$")
    ax.plot(x, P.imag, color=ORANGE, label="Im $P$")
    ax.plot(x, np.abs(P), color=INK2, lw=1.0, ls="--", label="$|P|$")
    ax.set_ylim(-1.15, 1.45)
    ax.set_xlabel("$x$ (zoom on $[-1,-0.9]$)")
    ax.set_title(f"Polynomial for the complex target, degree {d}")
    ax.legend(loc="upper right", fontsize=7.8, ncol=3)
    ax = axs[1]
    th = np.array(data["phases"]["theta"])
    ax.plot(np.arange(len(th)), th, ".", color=VIOLET, ms=4)
    ax.set_xlabel("index $j$ of the rotation")
    ax.set_ylabel("rotation angle $\\theta_j$")
    ax.set_title(f"The {len(th)} rotations of the circuit")
    save(fig, "energy-window-chain")


if __name__ == "__main__":
    which = sys.argv[1:] or ["sweep", "complex", "phases", "plot"]
    jobs = {"sweep": sweep, "complex": complex_step, "phases": phases_step, "plot": plot}
    for name in which:
        print(f"== {name}", flush=True)
        jobs[name]()
