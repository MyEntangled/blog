=== chebyshev-truncation
title: Chebyshev truncation, interpolation and damping
summary: The simplest way to obtain a near-best polynomial, and the damping that removes its oscillations near a jump.
gain: The truncated Chebyshev series of a smooth function is a near-best polynomial and is easy to compute. For a function with jumps, Jackson damping removes the Gibbs oscillations and keeps the polynomial within the bounds of the target.
condition: Plain truncation is suitable for smooth targets. Near a jump, it overshoots by about 9 percent of the jump at every degree. Damping removes the overshoot, but the transition becomes wider, of order $\pi/d$ in the angle.
access: any block encoding (a classical step)
changes: the degree and the amplitude
kind: near-best: within $O(\log d)$ of the optimal error
keywords: chebyshev series truncation interpolation lebesgue constant gibbs oscillation phenomenon jackson kernel polynomial method tang tian
related: angle-variable-steps, convex-optimization, smooth-steps, open-directions
---
A function on $[-1,1]$ can be written as a sum of Chebyshev polynomials, in the same way as a periodic function is a sum of sines and cosines. If we keep only the terms of low degree, we get a polynomial that is nearly as good as the best possible one.

For functions with a jump, there is a difficulty. The truncated sum overshoots near the jump, which is known as the Gibbs phenomenon. In QSP, a value above 1 is not allowed. Damping factors reduce the coefficients of high degree gradually and remove the overshoot.

***

## Truncation and interpolation

Write $f=\sum_k c_kT_k$ and keep the terms up to degree $d$. If $f$ is analytic, the error decays geometrically (see [[endpoint-principle]]). Interpolation at the $d+1$ Chebyshev points is an alternative. Its error is at most $1+\Lambda_d$ times the best possible error, where the Lebesgue constant $\Lambda_d$ grows like $\log d$ [@trefethen].

The bounded approximations in the original QSVT paper combine Fourier, Chebyshev and Taylor arguments. They can all be understood as truncations of Chebyshev series, and there is a general theorem on bounded truncations of piecewise-smooth functions [@tangtian2023]. The general procedure is to find a smooth and bounded approximation of the target and to truncate its Chebyshev series.

## Gibbs oscillations and damping

Near a jump, the truncated series overshoots by about 9 percent of the jump, no matter how large $d$ is. If the target comes close to $\pm1$, the truncation violates $|P|\le1$. It then has to be divided by its maximum, which lowers the success amplitude.

The kernel polynomial method multiplies the coefficients by damping factors $g_k$ [@weisse2006]. With the Jackson factors for $N=d+1$ terms,

$$
g_k=\frac{(N-k+1)\cos\frac{\pi k}{N+1}+\sin\frac{\pi k}{N+1}\cot\frac{\pi}{N+1}}{N+1},\qquad k=0,\dots,N-1,
$$

the damped series $\sum_k g_kc_kT_k$ is a convolution, in the angle $\theta$, of $f(\cos\theta)$ with a positive kernel of unit mass. Positive functions therefore stay positive [@weisse2006].

> **My own analysis.** The kernel is positive and leaves constants unchanged, so the damped series of a target with values in $[-1,1]$ also stays in $[-1,1]$. No rescaling is needed.

::fig chebyshev-truncation | The target $0.9\,\operatorname{sgn}(x)$ at degree 40, with exact Chebyshev coefficients. Left: the plain truncation overshoots to 1.06, about 9 percent of the jump of 1.8 above 0.9, while the damped series stays at or below 0.90. Right: the damping factors.

::widget step d=40 a=0.3 damping=off | The same comparison for a step at any position $a$ and any degree $d$. Without damping, the series overshoots near the step. With Jackson damping, it stays between the two values of the step, and the transition becomes wider.

## Choice of method

- **Plain truncation** for smooth targets.
- **Damping** for targets that have a jump and come close to $\pm1$. The closed-form step polynomials with Gaussian factors have the same effect [@rule2026] (see [[angle-variable-steps]]).
- **Numerical optimization** when the constant factor in the degree matters (see [[convex-optimization]]).

=== jacobi-anger
title: Jacobi–Anger expansion for Hamiltonian simulation
navtitle: Jacobi–Anger expansion
summary: The Chebyshev series of the time evolution, which gives the optimal degree for Hamiltonian simulation.
gain: The Chebyshev coefficients of $e^{-ixt}$ are Bessel functions, which decay faster than exponentially beyond $k\approx t$. A degree of $t$ plus a small term in the precision therefore suffices, and this gives the optimal query complexity of Hamiltonian simulation.
condition: The task is Hamiltonian simulation with a block encoding of $H$. In standard QSVT, the cosine and the sine need separate circuits. Generalized QSP on the walk operator needs only one.
access: a block encoding of $H$
changes: the degree
kind: optimal: $t+O(\log(1/\varepsilon)/\log\log(1/\varepsilon))$
keywords: bessel function hamiltonian simulation time evolution low chuang berry motlagh pantaleoni wiebe gqsp cosine sine
related: gqsp, even-odd-lcu, low-energy-simulation, stochastic-qsp
---
For a long time $t$, the function $e^{-ixt}$ oscillates rapidly in $x$, so a polynomial of degree much smaller than $t$ cannot approximate it. The Chebyshev expansion shows that a degree only slightly larger than $t$ is enough. The coefficients have about the same size up to degree $t$, and beyond this point they decay faster than exponentially.

***

With $x=\cos\theta$, the Jacobi–Anger identity reads

$$
e^{-ixt}=J_0(t)+2\sum_{k\ge1}(-i)^kJ_k(t)\,T_k(x),
$$

where $J_k$ are Bessel functions. The even terms give $\cos(xt)$ and the odd terms give $\sin(xt)$. Since $|J_k(t)|\le(et/2k)^k$, the coefficients are negligible once $k$ exceeds $t$ by a margin that grows only like $\log(1/\varepsilon)/\log\log(1/\varepsilon)$.

::fig jacobi-anger | The Bessel coefficients $|J_k(t)|$ for $t=30$. They are of order $t^{-1/2}$ up to $k\approx t$ and then decay faster than exponentially.

For $s$-sparse Hamiltonians, this expansion reaches the optimal query complexity $O(ts\|H\|_{\max}+\log(1/\varepsilon)/\log\log(1/\varepsilon))$ [@lowchuang2017prl].

## Possible improvements

- Generalized QSP implements the cosine and the sine in one circuit and halves the number of controlled walk steps (see [[gqsp]]). In standard QSVT, two circuits are combined with an LCU (see [[even-odd-lcu]]).
- For low-energy states, a polynomial that is accurate only near $x=-1$ can have a much lower degree (see [[low-energy-simulation]]).

=== inverse-polynomials
title: Polynomials for matrix inversion
summary: A comparison of the polynomials that approximate $1/x$, and the reason why their total cost remains of order $\kappa^2$.
gain: Chebyshev iteration gives the odd polynomial with the smallest relative error for $1/x$ on $1/\kappa\le|x|\le1$. Its degree for an absolute error $\varepsilon$ is about $\kappa\ln(2\kappa/\varepsilon)$, which is about half the degree of the older CKS polynomial when $\varepsilon$ is small.
condition: The polynomial has to approximate $c/x$ only for $1/\kappa\le|x|\le1$, but $|P|\le1$ must also hold in the gap around zero. The success amplitude is therefore small, and with amplitude amplification the total cost of this direct method remains of order $\kappa^2$.
access: a block encoding of $A$
changes: the degree and the amplitude
kind: a constant factor, up to 2 in the degree
keywords: matrix inversion linear systems inverse 1/x childs kothari somma cks gribling kerenidis szilagyi chebyshev iteration minimax sunderhauf subnormalization
related: variable-time-amplification, filters-for-linear-systems, powers-and-exponentials, convex-optimization, linear-systems-near-identity
---
The direct way to solve a linear system with QSVT is a polynomial that approximates $1/x$. This function is infinite at zero, and a polynomial is not. We therefore need a good approximation only at a distance of at least $1/\kappa$ from zero, where the singular values lie. The degree grows about linearly with $\kappa$.

Several constructions are known. The first one has a higher degree than necessary. Chebyshev iteration, a method from classical numerical analysis, gives a polynomial whose degree is lower by up to a factor of 2. The polynomial with the smallest absolute error is also known in closed form.

A better polynomial changes only the constant factor. The solvers with the lowest known cost avoid $1/x$ altogether (see [[filters-for-linear-systems]]).

***

The target is an odd polynomial $P$ close to $c/x$ on $1/\kappa\le|x|\le1$, with $|P|\le1$ on all of $[-1,1]$.

## The CKS polynomial

The CKS polynomial, named after Childs, Kothari and Somma, is the Chebyshev expansion of

$$
\frac{1-(1-x^2)^b}{x},\qquad b\approx\kappa^2\log(\kappa/\varepsilon),
$$

truncated at degree about $\sqrt{b\log(b/\varepsilon)}=O(\kappa\log(\kappa/\varepsilon))$ [@cks2017]. The truncation uses the low-degree approximation of $x^s$ (see [[powers-and-exponentials]]).

## Chebyshev iteration

The CKS polynomial corresponds to gradient descent, and the polynomial of Chebyshev iteration has a smaller constant factor in the degree [@gks2021]. With $a=1/\kappa$,

$$
P(x)=\frac{1-R_n(x^2)}{x},\qquad R_n(y)=\frac{T_n\!\left(\frac{1+a^2-2y}{1-a^2}\right)}{T_n\!\left(\frac{1+a^2}{1-a^2}\right)} ,
$$

where $R_n$ is the residual polynomial of Chebyshev iteration on $[a^2,1]$. It has degree $n$ in $y=x^2$, so $\deg P=2n-1$.

> **My own analysis.** The ratio of the two degrees follows from standard bounds. With $T_n\big(\frac{1+a^2}{1-a^2}\big)=\cosh\big(n\ln\frac{1+a}{1-a}\big)\ge\tfrac12e^{2n/\kappa}$, Chebyshev iteration has $|P-1/x|\le\kappa|R_n|\le2\kappa e^{-2n/\kappa}$ on $[1/\kappa,1]$, so the degree $2n-1\approx\kappa\ln(2\kappa/\varepsilon)$ suffices. The CKS polynomial keeps the odd terms up to the index $j_0\approx\sqrt{b\log(4b/\varepsilon)}$, so its degree $2j_0+1$ is about $2\kappa\ln(1/\varepsilon)$ when $\ln(1/\varepsilon)$ is much larger than $\ln\kappa$. The ratio tends to 2 as $\varepsilon\to0$.

## Minimax polynomials

The polynomial of lowest degree for a given absolute error on $[-1,-a]\cup[a,1]$ is also known in closed form, so the expensive Remez method is no longer needed [@sunderhauf2025; @berntson2025exact].

## Absolute and relative error

For the normalized solution $A^{-1}|b\rangle/\|A^{-1}b\|$, the relevant quantity is the relative error $\max_x|xP(x)/c-1|$ on $[1/\kappa,1]$. For this criterion, Chebyshev iteration is optimal among odd polynomials of the same degree. The reason is that $1-xP(x)/c$ is a polynomial $R_n(x^2)$ with $R_n(0)=1$, and the scaled Chebyshev polynomial above has the smallest maximum on $[1/\kappa^2,1]$ under this condition.

## The maximum in the gap

Every polynomial for $1/x$ has a large peak in the gap $|x|<1/\kappa$, where there are no singular values. Since $|P|\le1$ is required in the gap too, the polynomial has to be divided by the height of the peak, and the success amplitude drops by the same factor. With amplitude amplification, a lower peak is therefore worth as much as a lower degree.

## Total cost

One factor $\kappa$ comes from the degree and another from the amplitude, so the total cost with amplitude amplification is of order $\kappa^2\log(\kappa/\varepsilon)$. [[variable-time-amplification|Variable-time amplitude amplification]] lowers it to nearly $\kappa$, and [[filters-for-linear-systems|eigenstate filtering]] to $O(\kappa\log(1/\varepsilon))$. The post [[post:matrix-inversion-through-the-stages|Matrix inversion through the five stages]] compares all of these methods.

## Numerical results

**Setup: degrees for an absolute error.** Condition number $\kappa=20$ and 12 errors $\varepsilon$, logarithmically spaced from $10^{-1.5}$ to $10^{-8}$, for the uniform error in $1/x$ on $[1/20,1]$. For Chebyshev iteration, the degree is the smallest $2n-1$ that satisfies the bound $\kappa/T_n\big(\frac{1+a^2}{1-a^2}\big)\le\varepsilon$ above. For the CKS polynomial, a search over 40 values of $b$ and over the truncation degree gives the smallest degree whose error, evaluated at 4000 points, is at most $\varepsilon$.

**Result.** The ratio of the CKS degree to the degree of Chebyshev iteration grows from 1.57 at $\varepsilon=10^{-1.5}$ to 1.87 at $\varepsilon=10^{-8}$. At $\varepsilon=10^{-3}$, Chebyshev iteration has degree 211, and its peak in the gap is about 1.52 times the largest target value $1/x=\kappa$.

::fig inverse-polynomials | Left: the degree needed for a uniform error $\varepsilon$ in $1/x$ on $[1/20,1]$, for the truncated CKS polynomial (best $b$ and truncation for each $\varepsilon$) and for Chebyshev iteration. Right: the polynomial of Chebyshev iteration of degree 211, divided by $\kappa$. Its peak in the gap determines the success amplitude.

**Setup: joint choice of degree and scale.** A lower degree with a smaller scale $c$, or a higher degree with a larger one, could give a lower total cost than Chebyshev iteration. I tested this for odd polynomials with a prescribed relative error $\eta$ on $[1/\kappa,1]$ and $(\kappa,\eta)=(20,10^{-2})$, $(20,10^{-4})$ and $(50,10^{-2})$. At every odd degree from that of Chebyshev iteration upward, a linear program makes the scale $c$ as large as possible under a guaranteed bound $|P|\le1$. The relative error is imposed at $\max(3d,400)$ Chebyshev points of $[1/\kappa,1]$, and the bound at $40d$ Chebyshev nodes with the margin of [[certified-boundedness|the Ehlich–Zeller inequality]]. Lower degrees cannot reach the relative error at all. The search stops once $d(1-\eta)\kappa$ exceeds the best cost found, because $c\le1/((1-\eta)\kappa)$ makes this a lower bound on the cost at every higher degree. The cost is the degree divided by $c$, and it is compared with Chebyshev iteration divided by its peak (CI: Chebyshev iteration; LP: linear program).

**Result.** In these three cases, Chebyshev iteration divided by its maximum is the best design to within about 0.1 percent. The lowest cost of the linear program occurs at the degree of Chebyshev iteration each time. This is a numerical test and not a proof of optimality.

| $\kappa$ | relative error | degree | CI peak | LP best $c\kappa$ | CI cost | LP best cost |
|---|---|---|---|---|---|---|
| 20 | $10^{-2}$ | 105 | $1.115\,\kappa$ | 0.897 | $117.0\,\kappa$ | $117.1\,\kappa$ |
| 20 | $10^{-4}$ | 197 | $1.470\,\kappa$ | 0.680 | $289.5\,\kappa$ | $289.7\,\kappa$ |
| 50 | $10^{-2}$ | 265 | $1.116\,\kappa$ | 0.897 | $295.8\,\kappa$ | $295.5\,\kappa$ |

**[@sunderhauf2025].** *Setup:* the analytic minimax polynomial compared with polynomials from Taylor expansion (the CKS construction), Chebyshev iteration and convex optimization, as functions of $\kappa$ and $\varepsilon$. *Result:* for large $\kappa\log(\kappa/\varepsilon)$, the minimax polynomial has the smallest maximum on $[-1,1]$ of the constructions compared, which shortens the circuit.

=== convex-optimization
title: Convex optimization of the polynomial
navtitle: Convex optimization
summary: For any target function, standard optimization software finds the best bounded polynomial of a given degree.
gain: For a fixed degree and parity, the search for the best bounded polynomial is a linear program, or a second-order cone program for complex targets. A standard solver finds the global optimum, also for targets without a closed form.
condition: The degree is fixed in advance, so the smallest degree for a given error needs a search. The bound $|P|\le1$ is imposed only at Chebyshev nodes, so a small margin is necessary for the points between them.
access: any block encoding (a classical step)
changes: the degree and the amplitude
kind: the optimum of the stated problem
keywords: qsppack dong lin tong linear program second order cone remez chebyshev nodes ehlich zeller inequality grid margin norming set boundedness certificate uniform overshoot
related: certified-boundedness, free-regions, chebyshev-truncation, inverse-polynomials, margins-and-symmetry, low-energy-simulation
---
Instead of deriving a polynomial by hand, we can compute the best one numerically. The error and the bound $|P|\le1$ are both convex conditions on the Chebyshev coefficients, so standard software finds the optimum quickly and reliably.

The method works for any target function. It needs only two choices: the set on which the polynomial has to be accurate, and the degree. The QSPPACK software contains an implementation.

***

Let the degree $d$ and the parity be fixed, and write $P=\sum_k c_kT_k$. With a fitting set $Y$ and Chebyshev nodes $x_j$, the design problem is [@dlt2022]

$$
\min_{c}\ \max_{x\in Y}\,\Big|\sum_k c_kT_k(x)-f(x)\Big|\qquad\text{subject to}\qquad \Big|\sum_k c_kT_k(x_j)\Big|\le c_{\max}<1\ \text{for all } j .
$$

This is a linear program, or a second-order cone program for complex targets. The value $c_{\max}<1$ leaves a margin for the points between the nodes, and it also makes the phase factors easier to compute (see [[margins-and-symmetry]]). QSPPACK includes an example for $1/(2\kappa x)$ on $[1/\kappa,1]$ [@qsppack].

## Practical notes

- The polynomial is not constrained outside the fitting set, except by the bound (see [[free-regions]]).
- To find the smallest degree for a given error, we solve the problem for several values of $d$.
- With enough Chebyshev nodes, the margin guarantees $|P|\le1$ on the whole interval (see [[certified-boundedness]]).
- A complex target can also be treated with a linear program if the disk $|w|\le r$ is replaced by a polygon inside it. I use this on the page [[energy-window-polynomials]].
- Remez-type methods solve the same constrained problem with exchange steps [@dong2026minimax].

## Numerical results

**Setup.** The example from QSPPACK, with the target $1/(2\kappa x)$ on $1/\kappa\le|x|\le1$ and $\kappa=10$. A linear program fits an odd polynomial of degree 61 at 500 equispaced points on each side, with $|P|\le0.999$ imposed at $4d=244$ Chebyshev nodes.

**Result.** The maximum error at the fitting points is $1.1\cdot10^{-3}$. The maximum of $|P|$ on $[-1,1]$, reached in the gap, is 0.61 on a 6001-point grid, so the constraint $|P|\le0.999$ is not active in this example.

::fig convex-optimization | Left: the polynomial of degree 61 and the target $1/(2\kappa x)$. Right: the error on $[1/\kappa,1]$.

=== certified-boundedness
title: A guaranteed bound from Chebyshev nodes
navtitle: Guaranteed bound on |P|
summary: With Chebyshev nodes and a small margin, a bound that is imposed at finitely many points holds on the whole interval.
gain: A numerical design can impose $|P|\le1$ only at finitely many points. If these points are Chebyshev nodes and the bound is made slightly stricter there, the Ehlich–Zeller inequality guarantees $|P|\le1$ on all of $[-1,1]$.
condition: The number of nodes $m$ must be larger than the degree $d$. The required margin is about $\tfrac12(\pi d/2m)^2$. Uniform grids give no such guarantee, because a polynomial can grow far beyond 1 between two grid points near $\pm1$.
access: any block encoding (a classical step)
changes: the bound $|P|\le1$: a proof instead of a check on a grid
kind: a guarantee, for a small margin in amplitude
keywords: certified boundedness certificate ehlich zeller inequality chebyshev nodes grid margin norming set uniform grid overshoot linear program nonlinear fourier retraction
related: convex-optimization, endpoint-principle, free-regions, energy-window-polynomials, margins-and-symmetry
---
In a numerical search, the polynomial is evaluated only at finitely many points. Between these points, it can exceed 1, and then QSP cannot implement it.

A classical inequality gives the largest possible value between the points if they are Chebyshev nodes. We can therefore impose a slightly stricter bound at the nodes, and the bound $|P|\le1$ then holds everywhere.

***

The inequality is classical. My suggestion is to use it routinely in the design of QSP polynomials, and I computed the numbers on this page.

Let $x_j=\cos((2j-1)\pi/(2m))$, $j=1,\dots,m$, be the zeros of $T_m$. Every polynomial $p$ of degree $d<m$ satisfies the Ehlich–Zeller inequality [@ehlichzeller1964]

$$
\max_{[-1,1]}|p| \le \frac{\max_j|p(x_j)|}{\cos\!\big(\frac{d\pi}{2m}\big)} .
$$

The linear constraints $|P(x_j)|\le\cos(d\pi/(2m))$ therefore guarantee $|P|\le1$ on all of $[-1,1]$. The margin $1-\cos(d\pi/(2m))\approx\tfrac12(\pi d/2m)^2$ is small if there are many more nodes than degrees:

| nodes $m$ | $4d$ | $10d$ | $20d$ | $40d$ |
|---|---|---|---|---|
| margin | 7.6% | 1.2% | 0.31% | 0.077% |

The inequality also holds for complex polynomials, because it can be applied to $\operatorname{Re}(e^{-i\phi}P)$ for every $\phi$.

## Uniform grids

Near $\pm1$, a polynomial can change by $O(1)$ over a distance of about $1/d^2$ (see [[endpoint-principle]]). A uniform grid with a number of points proportional to $d$ has a spacing of order $1/d$ there. A polynomial that is not fitted near the endpoints can therefore grow far beyond 1 between two grid points. Chebyshev nodes are much safer. With $4d$ nodes and no margin, the maximum is at most $1/\cos(\pi/8)\approx1.08$.

## Choice of the number of nodes

If the maximum of the target is $1-\delta$, then the margin does not affect it for $m\ge\pi d/(2\arccos(1-\delta))$ nodes. For $\delta=10^{-3}$, this is about $35d$. In the same way, the condition $|P|\le c_{\max}<1$ on the page [[convex-optimization]] becomes a guarantee with $m\ge\pi d/(2\arccos c_{\max})$ nodes. If the target itself reaches 1, as a sign function does, the margin reduces the accuracy, and many nodes or a slightly smaller target are necessary.

## Limits of the guarantee

The guarantee concerns only the bound $|P|\le1$. The approximation error is still evaluated on a finite grid, and nothing is proved about the optimality of the degree.

Another method repairs a polynomial that violates the bound slightly. The nonlinear Fourier retraction turns it into the phase factors of a valid QSP polynomial of the same degree [@dong2026minimax]. The approximation error has to be evaluated again afterwards.

## Numerical results

**Setup: sharpness of the inequality.** Degree $d=20$ and $m$ Chebyshev nodes, for 15 values of $m$ between 21 and 400. For each $m$, linear programs maximize $p(x)$ at 13 candidate points near $x=1$ over all polynomials of degree 20 with $|p(x_j)|\le1$ at the nodes. The largest value found is a lower bound on the worst-case ratio $\max|p|/\max_j|p(x_j)|$, and the Ehlich–Zeller factor is an upper bound.

**Result.** For every $m\ge2d$, the value found equals the Ehlich–Zeller factor, so the inequality is sharp there. Examples are 1.414 at $m=40$, 1.082 at $m=80$ and 1.012 at $m=200$. For $m<2d$, the values found are smaller than the factor, for example 1.67 at $m=30$ against $1/\cos(\pi/3)=2$.

**Setup: comparison of four grids.** The low-energy polynomial of degree 66 from the page [[energy-window-polynomials]], with $\tau=200$ and $\gamma=0.02$. The target $0.9\cos(200(x+1))$ is fitted at 300 Chebyshev points of the low-energy interval. The polynomial is computed four times, with different grids for the constraint $|P|\le1$. The grids are $4d$ points uniform in $x$, $12d$ points uniform in $x$, $4d$ Chebyshev nodes without margin, and $12d$ Chebyshev nodes with the Ehlich–Zeller margin. The maximum of $|P|$ is evaluated at 400,001 points equispaced in the angle, and the error at 4000 equispaced points of the low-energy interval.

**Result.** The maxima are 34.0, 2.19, 1.080 and 0.9999, in this order. With the uniform grids, the polynomial grows far beyond 1 near $x=1$. The approximation error lies between $1.0\cdot10^{-5}$ and $1.5\cdot10^{-5}$ in all four cases, so it gives no sign of the problem.

::fig certified-boundedness | Left: the largest ratio found by the linear programs for $d=20$, against the Ehlich–Zeller bound. Right: the low-energy polynomial of degree 66 with the four kinds of grid.

=== composing-polynomials
title: Composition: recursive QSVT, semantic embedding and multivariable QSP
navtitle: Composition of polynomials
summary: A simple polynomial with known phase factors is applied repeatedly, and circuits are combined like modules.
gain: If a simple polynomial is applied repeatedly, only a few phase factors are needed, and they can be known in closed form. However, the total degree is higher. For the sign function and the cubic map below, it is about $(1/\delta)^{2.7}$ instead of $O((1/\delta)\log(1/\varepsilon))$.
condition: The target must be a composition of simpler functions. One QSP circuit can be inserted into another only under certain conditions, and with several variables, not every bounded polynomial can be implemented.
access: any block encoding
changes: the classical cost of the phase factors, for a higher degree
kind: an easier classical computation
keywords: mizuta fujii recursion recursive newton schulz pade sign function composition closed form phases rossi chuang semantic embedding modular qsp antisymmetric composite polynomial homomorphic encryption lee no kim dynamic programming m-qsp laneve wolf ito mori sakamoto multivariate achievable polynomials decision algorithm
related: phase-algorithms, smooth-steps, parallel-qsp, open-directions
---
Instead of one polynomial of high degree, we can apply a simple polynomial of low degree several times. For the sign function, each application moves the values closer to $\pm1$. The phase factors of the simple polynomial are known exactly, so no numerical search is needed. However, the degrees are multiplied, and the total degree is higher than that of the best single polynomial.

Composition is also a way to build larger algorithms from tested components. In QSP, this requires some care, because inserting one circuit into another gives the composition of the two functions only under certain conditions. For functions of several variables, it is even necessary to test whether a circuit exists at all.

***

## Recursive QSVT {#recursive-qsvt}

In recursive QSVT, the block encoding that results from one step is the input of the next step, so that a matrix iteration is carried out [@mizuta2024]. With the Newton–Schulz iteration of the Padé family, the matrix sign function needs only a few distinct phase factors, which are known analytically.

The simplest example is the cubic map

$$
p(x)=\tfrac12\,(3x-x^3).
$$

It satisfies $|p|\le1$ on $[-1,1]$, leaves $\pm1$ unchanged and moves every other point of $(0,1]$ closer to 1. Each step uses the previous block encoding three times, so the degree after $k$ steps is $3^k$.

::fig recursive-qsvt | Iterates of $(3x-x^3)/2$. After $k$ steps the degree is $3^k$, and the iterate approaches the sign function.

> **My own analysis.** Near $0$, the map multiplies $x$ by $3/2$. For a gap $\delta$, about $\log(1/\delta)/\log(3/2)$ steps are needed, and the degree is $3^{\log(1/\delta)/\log(3/2)}=(1/\delta)^{2.7}$. The best single polynomial needs only a degree of order $(1/\delta)\log(1/\varepsilon)$ (see [[smooth-steps]]). Higher-order maps of the Padé family lower the exponent.

## Semantic embedding {#semantic-embedding}

If one QSP circuit is inserted into another, the result is the composition of the two polynomials only under certain conditions. These conditions are related to antisymmetric lists of phase factors [@rossi2023semantic]. The idea extends to modular constructions in many variables, where the necessary corrections between the modules can be made to arbitrary precision, but not exactly [@rossi2025modular].

A similar problem appears in homomorphic encryption, where the comparison of two numbers requires a sign function of low multiplicative depth. Optimal compositions of minimax polynomials are known there [@lee2022]. Their measure of cost is the depth and not the total degree. The methods for the choice of the factors could still be useful for QSP (see [[open-directions]]).

## Several variables {#several-variables}

In multivariable QSP (M-QSP), the signal operators of several commuting variables alternate with the phase factors. Necessary and sufficient conditions for the achievable polynomials are known up to a conjecture [@rossi2022mqsp]. Simpler necessary conditions and a first sufficient condition exist for inhomogeneous polynomials [@laneve2025].

In one variable, every polynomial that satisfies the bound and the parity condition can be implemented, because a complementary polynomial always exists. In several variables, it may not exist. A polynomial-time classical algorithm decides whether a pair of polynomials is achievable, and it constructs the circuit if it is [@ito2026]. This test should come before the search for phase factors.
