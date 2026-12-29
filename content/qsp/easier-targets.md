=== smooth-steps
title: Smooth approximations of step and sign functions
navtitle: Smooth step and sign functions
summary: The standard construction for step functions, in which a smooth error function with a good polynomial approximation replaces the jump.
gain: A step or sign function is replaced by the smooth function $\operatorname{erf}(kx)$. A polynomial of degree $O((1/\delta)\log(1/\varepsilon))$ is then within $\varepsilon$ of the step at distance $\delta$ or more from the jump. This degree is within a constant factor of the optimum.
condition: There should be no eigenvalues within $\delta$ of the jump, or only a small and known weight there. In this transition region, the value of the polynomial lies between the values on the two sides.
access: any block encoding
changes: the degree
kind: the standard construction, about 1.5 to 1.7 times the optimal degree
keywords: erf error function sign function step projector threshold eremenko yuditskii best approximation
related: angle-variable-steps, free-regions, bisection-thresholds, eigenstate-filter
---
A polynomial cannot jump, so it cannot reproduce a step function exactly. It can approximate a steep but smooth ramp. If there are no eigenvalues near the jump, the ramp serves the same purpose as the step.

The usual choice for the ramp is the error function. The degree of the polynomial is inversely proportional to the width of the ramp and grows only logarithmically with the precision.

***

## The standard construction

We replace $\operatorname{sgn}(x)$ by $\operatorname{erf}(kx)$ with $k$ of order $(1/\delta)\sqrt{\log(1/\varepsilon)}$, so that the two functions agree up to $\varepsilon$ for $|x|\ge\delta$. The function $\operatorname{erf}(kx)$ is entire, and its Chebyshev coefficients decay rapidly beyond a degree of order $k$. A truncation at degree $O((1/\delta)\log(1/\varepsilon))$ suffices. For an even step, the erf is shifted and combined with its mirror image [@dlt2022]. For steps away from $x=0$, an erf in the angle has a smaller constant (see [[angle-variable-steps]]).

## Comparison with the best polynomial

Let $L_m(a)$ be the best uniform error of an odd polynomial of degree $2m+1$ for $\operatorname{sgn}(x)$ on $[-1,-a]\cup[a,1]$. Its exact asymptotic behaviour is known [@ey2007]:

$$
\lim_{m\to\infty}\sqrt{m}\left(\frac{1+a}{1-a}\right)^{m}L_m(a) = \frac{1-a}{\sqrt{\pi a}} .
$$

For small $a$, the best error therefore decays like $e^{-2am}$. The erf construction has the same scaling, so its degree is larger only by a constant factor. If this factor matters, a minimax polynomial is better (see [[free-regions]]).

## Numerical results

**Setup.** The sign function on $|x|\ge a$ with $a=0.1$, approximated by odd polynomials.

- *Erf construction:* for each odd degree from 11 to 151 in steps of 10, the odd truncation of $\operatorname{erf}(kx)$ for 59 values of $k$ in $[2,60]$. The Chebyshev coefficients come from interpolation at 2048 points. Each polynomial is scaled down if its maximum on a 4001-point grid exceeds 1, and for each degree the best $k$ is kept. Errors are evaluated at 1500 equispaced points on each side, $-1\le x\le-0.1$ and $0.1\le x\le1$.
- *Best polynomial:* a linear program at the odd degrees 11, 31, …, 151, with $|P|\le1$ imposed at 1200 points equispaced in the angle. Its error is evaluated again at 20,000 points.

**Result.** For the same error, the erf construction needs about 1.6 times the degree of the best polynomial at an error of $10^{-2}$, about 1.5 times at $10^{-3}$ and about 1.7 times at $10^{-4}$. (These ratios are interpolated between the computed degrees.)

::fig smooth-steps | Left: the sign function, its erf approximation and the truncation of the latter at degree 61. Right: the uniform error on $|x|\ge0.1$ of the erf construction (best $k$ for each degree, scaled to keep $|P|\le1$), of the best polynomial from the linear program, and the Eremenko–Yuditskii asymptotics.

=== smooth-filters
title: Gaussian filters for ground-state energy estimation
navtitle: Gaussian filters
summary: With a Gaussian filter in place of a sharp step, much shorter circuits suffice to estimate the ground-state energy.
gain: With a sharp step in the energy, the circuit depth for the ground-state energy grows like $1/\varepsilon$. With a Gaussian derivative as the filter, it grows only like $1/\Delta$, up to polylogarithmic factors, where $\Delta$ is a lower bound on the spectral gap.
condition: We need a lower bound $\Delta\ge\varepsilon$ on the gap and an initial state with a known overlap with the ground state. The precision is recovered from many short runs, so the number of repetitions grows.
access: controlled time evolution
changes: depth against repetitions
kind: a shorter circuit: $1/\varepsilon\to1/\Delta$
keywords: wang franca zhang zhu johnson gaussian derivative filter smooth spectral measure early fault tolerant ground state energy richardson extrapolation broadening smoothing width density cumulative distribution of states
related: smoothing-width-extrapolation, phase-estimation-windows, smooth-steps, polynomials-of-a-unitary, random-chebyshev-sampling
---
Many algorithms for the ground-state energy apply a sharp step function to the energy distribution of an initial state. Fine details in energy require long evolution times, so the circuits are deep.

A Gaussian filter smooths the distribution and requires only short evolution times. The shape of the filter is known, so the ground-state energy can still be determined precisely from many measurements of the smoothed distribution. The circuits become shorter, which suits early fault-tolerant quantum computers, and the number of repetitions becomes larger.

***

Let $p(E)$ be the spectral measure of the initial state with respect to $H$. Many algorithms for the ground-state energy evaluate the cumulative distribution of $p$ with a sharp step. The Fourier series of a step decays like $1/k$, so the evolution times grow like $1/\varepsilon$. The alternative is a convolution of the spectral measure with the derivative of a Gaussian, whose Fourier transform decays much faster. The circuit depth then grows like $O((1/\Delta)\operatorname{polylog}(\Delta/\varepsilon))$ instead of $O((1/\varepsilon)\operatorname{polylog}(1/\varepsilon))$ [@wang2023filter].

::fig smooth-filters | Left: a sharp step and the same step convolved with a Gaussian of width $\sigma=0.15$. Right: their Fourier coefficients. The sharp step decays like $1/k$ and the smoothed one like $e^{-\sigma^2k^2/2}/k$, so the longest evolution time is much shorter.

## Relation to QSP

A Fourier series in $e^{-iH\tau}$ is a Laurent polynomial in this unitary. The design problem is therefore the same as in QSP. We need a function of the energy that has a short expansion and still contains the answer. A circuit with a single ancilla qubit can apply such filters as polynomials (see [[qet-u]]). The windows on the page [[phase-estimation-windows]] solve a similar problem for phase estimation.

If the spectrum is dense instead of gapped, the smoothing causes a bias. An extrapolation in the width of the filter removes its leading terms (see [[smoothing-width-extrapolation]]).

=== smoothing-width-extrapolation
title: Richardson extrapolation in the smoothing width
navtitle: Richardson extrapolation
summary: Results from two or three smoothing widths are combined so that the bias of the smoothing cancels.
gain: Smoothing with a Gaussian of width $\sigma$ causes a bias that is a series in even powers of $\sigma$. A combination of two or three widths cancels the leading terms, so a larger $\sigma$ and a shallower circuit give the same bias. In return, the variance becomes larger.
condition: The quantity must be smooth on the scale of the largest width, as for the density of states of a many-body system or for quantities at finite temperature. For a gapped ground state, there is no such bias to remove.
access: any block encoding
changes: depth against repetitions
kind: a smaller maximum depth: a bias of order $\sigma^4$ or $\sigma^6$ instead of $\sigma^2$
keywords: richardson extrapolation zero-noise broadening smoothing width gaussian density of states cumulative distribution spectral measure bias shots variance finite temperature integral transform roggero
related: smooth-filters, smooth-steps, phase-estimation-windows, stochastic-qsp
---
A smooth step needs a much shallower circuit than a sharp one, but it changes the result slightly. This bias depends on the width of the smoothing in a predictable way.

We can therefore measure with two or three widths and combine the results so that the leading part of the bias cancels. This is Richardson extrapolation, which is also the idea behind zero-noise extrapolation in error mitigation. The combination has a larger statistical error, so more repetitions are needed.

***

I worked out this scheme for the guide, and I computed the numbers on this page. It extends [[smooth-filters]] from gapped ground states to smooth spectra.

Let $H'$ be the normalized Hamiltonian, and let $F(\mu)$ be the weight of the state $|\psi\rangle$ on eigenvalues below $\mu$. With the smoothed step $S_\sigma(x)=\Phi((\mu-x)/\sigma)$, where $\Phi$ is the normal distribution function, we estimate

$$
F_\sigma(\mu)=\langle\psi|S_\sigma(H')|\psi\rangle=\mathbb{E}_Z\,F(\mu-\sigma Z)=F(\mu)+\frac{\sigma^2}{2}F''(\mu)+\frac{\sigma^4}{8}F^{(4)}(\mu)+\dots ,
$$

where $Z$ is a standard normal variable. Odd powers of $\sigma$ vanish because $Z$ is symmetric. Now take a combination $\sum_iw_iF_{s_i\sigma}(\mu)$ with $\sum_iw_i=1$ and $\sum_iw_is_i^{2k}=0$ for $k=1,\dots,m-1$. If $F$ is smooth near $\mu$, its bias is of order $\sigma^{2m}$. For the widths $\sigma$ and $2\sigma$, the weights are $4/3$ and $-1/3$. For $\sigma$, $2\sigma$ and $3\sigma$, they are $3/2$, $-3/5$ and $1/10$.

A smoothed step of width $s\sigma$ requires a degree of order $(1/(s\sigma))\log(1/\varepsilon)$ (see [[smooth-steps]]), so the deepest circuit belongs to the smallest width $\sigma$. With the combination, a much larger $\sigma$ gives the same bias.

## Statistical error

With $n_i$ shots at width $s_i\sigma$ and the same variance per shot, the variance of the combination is proportional to $\sum_iw_i^2/n_i$. For a fixed total number of shots, the best choice is $n_i\propto|w_i|$. The variance is then larger than for a single width by a factor of $(\sum_i|w_i|)^2$, which is $25/9\approx2.78$ for two widths and $4.84$ for three. With equal shots per width, the factors are $34/9\approx3.78$ and $7.86$. The circuits at the larger widths are shallower, so the total number of queries is the fair measure of cost. It is computed below for one example.

## Range of validity

- **Dense spectra.** The spectrum has to be smooth near $\mu$ on the scale of the largest width. In a finite system, $F$ is a staircase, so the widths must be much larger than the level spacing. The expansion then describes an average over many levels.
- **Gapped ground states.** If $\mu$ lies in a gap and the width is well below the distance to the nearest eigenvalue, the bias is exponentially small and has no $\sigma^2$ term. The extrapolation then has nothing to remove, and [[smooth-filters]] is the right method.
- **Integral transforms.** Gaussian integral transforms have been applied to spectral densities on a quantum computer [@roggero2020]. An extrapolation in the width of the transform would fit into that method (my own suggestion).

## Numerical results

**Setup.** A model spectrum with the semicircle density of radius 0.8, and the quantity $F(0.3)$, the weight below $\mu=0.3$. The smoothed values $F_\sigma$ are computed by numerical integration. For a total bias $b$, the extrapolation bias is held to at most $b/2$. The smallest width $\sigma$ of each scheme is the largest of 90 geometrically spaced values in $[5\cdot10^{-4},0.15]$ up to which this bound holds. The other half is left for the polynomials, each with the error $\varepsilon=b/(2\sum_i|w_i|)$. The degree $d_i$ at width $s_i\sigma$ is the smallest truncation degree of an 8192-point Chebyshev interpolant of the smoothed step whose error at 40,001 equispaced points is at most $\varepsilon$. The deepest circuit has the degree $d_1$. For the total number of queries, every shot is assumed to have the same variance, and the shots are split as $n_i\propto|w_i|/\sqrt{d_i}$, which minimizes the total. For the same statistical error, the total relative to a single width of degree $d_{\text{one}}$ is then $(\sum_i|w_i|\sqrt{d_i})^2/d_{\text{one}}$.

**Result.** Degree of the deepest circuit for a given total bias:

| total bias | one width | two widths | three widths |
|---|---|---|---|
| $10^{-2}$ | 14 | 16 | 16 |
| $10^{-3}$ | 58 | 24 | 25 |
| $10^{-4}$ | 224 | 48 | 38 |
| $10^{-5}$ | 818 | 96 | 75 |
| $10^{-6}$ | 2907 | 190 | 115 |

Total number of queries for the same statistical error, relative to one width:

| total bias | two widths | three widths |
|---|---|---|
| $10^{-2}$ | 2.81 | 4.51 |
| $10^{-3}$ | 1.03 | 1.72 |
| $10^{-4}$ | 0.53 | 0.68 |
| $10^{-5}$ | 0.29 | 0.37 |
| $10^{-6}$ | 0.16 | 0.16 |

From $10^{-3}$ to $10^{-6}$, the best combination lowers the degree of the deepest circuit by factors from about 2.3 to about 25. The total number of queries falls only from $10^{-4}$ on, by a factor of about 1.9 at $10^{-4}$, 3.5 at $10^{-5}$ and 6.4 at $10^{-6}$. At $10^{-2}$, all three variants already use the largest width on the grid, so the combinations only cost more. The method is thus useful mainly when the circuit depth is limited, and it saves total queries only at high precision.

::fig smoothing-width-extrapolation | Left: bias of the estimate of $F(0.3)$ with one, two and three widths ($\sigma$, $2\sigma$, $3\sigma$). The slopes are $\sigma^2$, $\sigma^4$ and $\sigma^6$. Right: the degree of the deepest circuit for a given total bias, including the error of the polynomials.

=== phase-estimation-windows
title: Window functions for phase estimation
summary: With a smooth window as the initial state of the control register, large errors in phase estimation become exponentially unlikely.
gain: With a Kaiser or prolate spheroidal window as the initial state of the control register, large errors in phase estimation are exponentially unlikely. A single run reaches the failure probability $\delta$ with a number of queries proportional to $\varepsilon^{-1}\log(1/\delta)$.
condition: The window state has to be prepared in the control register, which costs gates. A few more control qubits are needed for the same resolution.
access: controlled powers of a unitary
changes: the repetitions: no median over several runs
kind: $\log(1/\delta)$ in a single run
keywords: kaiser slepian prolate spheroidal dpss b-spline window phase estimation tails tapering berry jia liu dong sensing signal design sensitivity bernstein inequality
related: piecewise-qsvt, smooth-filters, polynomials-of-a-unitary, endpoint-principle, bisection-thresholds
---
In textbook phase estimation, the control register starts in a uniform superposition. This superposition ends abruptly at both sides, and the abrupt ends cause slowly decaying tails in the distribution of the estimate. Large errors are therefore not rare.

Classical signal processing has the same problem and a standard solution. A window function goes smoothly to zero at both ends. If the control register starts in such a window state, large errors become exponentially unlikely, and it is no longer necessary to repeat the algorithm and take a median.

***

Let the control register with $N$ points start in the state $\sum_n w_n|n\rangle$. Phase estimation of an eigenphase $\theta$ then returns the estimate $\theta_j=2\pi j/N$ with probability proportional to

$$
\Big|\sum_{n=0}^{N-1} w_n\,e^{in(\theta-\theta_j)}\Big|^2 .
$$

This is the squared modulus of a trigonometric polynomial of degree $N-1$ in the phase, so the choice of the window is a polynomial design problem. The textbook choice $w_n=1/\sqrt{N}$ gives a kernel of Fejér type. Its tails decay only like $1/k^2$, where $k$ is the distance from the true phase in units of $2\pi/N$.

::widget windows n=64 beta=8 | The error distribution of phase estimation for the rectangular window and for a Kaiser window, with $N$ points in the control register. A larger Kaiser parameter lowers the side lobes and widens the main lobe. The numbers below the plot are the height of the largest side lobe and the half-width of the main lobe.

## Kaiser and prolate spheroidal windows

For the Kaiser window with parameter $\alpha$, the probability of an error beyond the main lobe decays like $e^{-2\pi\alpha}$, up to a factor of order $\sqrt{\alpha}\log\alpha$. A single run therefore reaches the failure probability $\delta$ with a query count proportional, to leading order, to $\varepsilon^{-1}\log(1/\delta)$. The prolate spheroidal (Slepian) window is optimal, but its cost is asymptotically the same as that of the Kaiser window [@berry2025windows]. A rectangular window needs a median over repeated runs instead.

## Cost of the window

A window with low side lobes has a wider main lobe. To keep the resolution, the number of points in the control register has to grow by the same factor, and each doubling requires one more control qubit. The preparation of the window state also costs gates. A B-spline window state, prepared with [[piecewise-qsvt]], also has exponentially small tails, and its preparation is much cheaper than that of the Kaiser window state [@obrien2025].

## Maximal slope as a different goal {#maximal-slope}

For sensing, the signal should instead change as much as possible when the phase changes slightly. QSP signals can be designed for such a steep response near a target phase [@jia2026]. The Bernstein inequality gives the limit. A trigonometric polynomial $p$ of degree $d$ with $|p|\le1$ satisfies $|p'(\theta)|\le d$, and a design with this slope at the target phase is optimal.

## Numerical results

**[@berry2025windows].** *Setup:* sampling the ground-state energy with phase estimation, for a squared overlap $p=0.01$ of the initial state with the ground state and 95% confidence. The cost is the constant in front of $\lambda/\varepsilon$. *Result:* the constant is about 2113 for the Kaiser window with standard parameters, 1998 for the Kaiser window with an optimized parameter, and 1997 for the prolate spheroidal window, against an asymptotic value of about 1547. Once excited states are included in the analysis, the Kaiser window comes out about 2% cheaper than the prolate one in the example of the paper. In the approach with a binary search, the choice between the Kaiser and the optimal window changes the cost by less than 0.1%.

**[@qpefilter2025].** *Setup:* a low-pass filter on the energy range $[0,2\pi]$ (evolution time $T=1$) for three choices of threshold and transition width, with target error $10^{-7}$. The count is the number of queries to the time evolution. A filter from phase estimation with a Kaiser window is compared with QET-U. The polynomial of QET-U comes from a convex optimization of its Chebyshev coefficients on 800 to 12,800 grid points. *Result:* the QET-U counts, extrapolated from errors down to about $10^{-5}$ (smaller errors could not be computed reliably), come out very close to the counts with the Kaiser window. A QET-U polynomial from the erf construction without optimization needs noticeably more queries. The two methods produce slightly different filter shapes, and the preparation of the window state is not counted.

=== free-regions
title: Constrained minimax approximation
summary: The polynomial is fitted only where there are eigenvalues. Elsewhere it only has to stay bounded, which lowers the degree.
gain: The polynomial has to match the target only on a fitting set $Y$ that contains the relevant eigenvalues. Elsewhere in $[-1,1]$ it only has to satisfy $|P|\le1$. This gives a smaller error at the same degree, or a lower degree for the same error.
condition: We need to know a region without relevant eigenvalues, or the positions of some eigenvalues. The bound $|P|\le1$ outside $Y$ has to be imposed explicitly.
access: any block encoding, with knowledge of the spectrum
changes: the degree
kind: a constant factor in general, quadratic for an interval at an endpoint
keywords: constrained minimax remez fitting set free region free values don't care region dong larsen lin sarkar yoder density suresh spectral correction matrix inversion known spectrum deflation
related: smooth-steps, convex-optimization, low-energy-simulation, inverse-polynomials, open-directions
---
A polynomial has to be accurate only where the matrix has eigenvalues. If a part of $[-1,1]$ contains none, the polynomial can take any value there, as long as its absolute value is at most 1.

If this part is left out of the fit, a lower degree gives the same accuracy. The best polynomial is then the solution of a constrained minimax problem, for which numerical methods exist. If the positions of some eigenvalues are known, the polynomial can be adapted to them as well.

***

The design problem reads [@dong2026minimax]

$$
\min_{\deg P\le d}\ \max_{x\in Y}|P(x)-f(x)| \qquad\text{subject to}\qquad \max_{x\in[-1,1]}|P(x)|\le 1 ,
$$

where $Y\subset[-1,1]$ is the fitting set. The QSPPACK software solves it with a Remez-type method. The method is fast but heuristic, and for some targets the result is suboptimal or unstable [@dong2026minimax]. A linear program on a grid is an alternative (see [[convex-optimization]]). A related study determines which functions such constrained polynomials can approximate [@sarkar2021].

## Shape of the optimal error

If $|P|<1$ everywhere at the optimum, the solution is the ordinary best approximation on $Y$, and its error equioscillates there (the Chebyshev alternation theorem). If $|P|$ reaches 1 somewhere, these points belong to the alternation together with the points of largest error, as in the classical theory of approximation with restricted ranges [@taylor1968]. The sign function is an example. On $[a,1]$ we have $P\le1=f$, so the error cannot change its sign. It alternates between 0 and its largest value, as the figure below shows.

## Suitable cases

- The spectrum has known gaps, for example between the ground state and the rest.
- The energies of the state lie in a known interval at an endpoint of $[-1,1]$. For time evolution, the improvement is then much larger than a constant factor (see [[energy-window-polynomials]]).
- A smooth approximation already gives a good polynomial, and we want to remove the remaining constant factor in the degree (see [[smooth-steps]]).

## Known eigenvalues {#known-eigenvalues}

The relevant error is the error at the eigenvalues of the matrix, which can be much smaller than the uniform error on $[-1,1]$. If $K$ eigenvalues of $A$ are known, a standard polynomial for $1/x$ can be corrected at these points by the solution of a $K\times K$ linear system [@suresh2026]. The eigenvalues have to come from a classical computation, a previous quantum run or the structure of the problem. The cost of this step belongs to the total cost. The page [[open-directions]] describes the general case, in which the error is weighted by the input state.

## Numerical results

**Setup.** The sign function on $|x|\ge0.1$ at the odd degree 41. The constrained minimax polynomial comes from a linear program that fits at 400 equispaced points on each side of the gap, with $|P|\le1$ imposed at 2000 points equispaced in the angle. It is compared with the best erf construction at the same degree. For this, the odd truncation of $\operatorname{erf}(kx)$ is computed for 75 values of $k$ in $[3,40]$ and scaled to stay bounded by 1, and the best $k$ is kept.

**Result.** The maximum error on $|x|\ge0.1$ is 0.012 for the constrained minimax polynomial and 0.022 for the best erf construction.

::fig free-regions | Left: both polynomials at degree 41. Right: on $[a,1]$, the error of the minimax polynomial alternates between its largest value and 0, where $P$ touches the bound 1.

**[@suresh2026].** *Setup:* noiseless statevector simulations of QSVT for discretized Poisson equations, with a standard base polynomial for $1/x$ and a correction at $K$ known eigenvalues. In two dimensions: $N=256$ unknowns with $\kappa\approx117.6$, a uniform load, and a base polynomial with $\varepsilon=0.2$ and degree 305. In one dimension: $N=16$ with the same $\kappa$, a base polynomial with $\varepsilon=0.5$ and degree 177, and all 16 eigenvalues corrected, for a uniform and a point load. *Result:* in two dimensions, the fidelity of the solution is 0.99987 with the base polynomial alone, 0.99969 and 0.99941 after correcting $K=1$ and $K=4$ eigenvalues, and 0.99997, 0.999998 and 0.9999996 after correcting $K=8$, $16$ and $32$. The improvement is therefore not monotonic in $K$. In one dimension, the corrected polynomial reaches a fidelity of 1.000000 for both loads, against 0.999536 and 0.991581 without the correction. The paper compares this with an uncorrected polynomial with $\varepsilon=10^{-3}$, of degree 935.

=== filters-for-linear-systems
title: Linear systems by eigenstate filtering
summary: The optimal linear-system solvers do not approximate $1/x$. They project a prepared state onto the solution with a filter.
gain: The linear-system solvers with the optimal cost $O(\kappa\log(1/\varepsilon))$ do not approximate $1/x$. They prepare a state that has a constant overlap with the solution, and an eigenstate filter then projects this state onto the solution.
condition: The system is embedded in a larger matrix whose kernel contains the solution, with a gap of $1/\kappa$ to the other singular values. The fastest variant needs an estimate of the norm of the solution, which itself takes $O(\kappa)$ queries.
access: a block encoding of $A$ and a preparation of $|b\rangle$
changes: the degree times the number of rounds
kind: quadratic, with small constants: $\kappa^2\to\kappa$
keywords: linear systems qlsp solver dalzell shortcut kernel reflection projection costa an sanders su babbush berry discrete adiabatic theorem eigenstate filtering optimal solver norm estimation filter
related: eigenstate-filter, inverse-polynomials, variable-time-amplification
---
The direct way to solve $Ax=b$ is to apply a polynomial that approximates $1/x$. This is expensive for two reasons: the polynomial has a high degree, and its output has a small amplitude.

There is a different way. The matrix can be enlarged so that the solution is the only vector that the enlarged matrix maps to zero. An eigenstate filter keeps this vector and removes everything else. The filter has about the same degree as a good polynomial for $1/x$, but the solution keeps its full amplitude.

The filter works only on a state that already has a large overlap with the solution. The algorithms prepare such a state with an adiabatic evolution, or they start from a simple basis state of the enlarged system.

***

## Two factors of $\kappa$

A polynomial for $1/x$ has a degree of order $\kappa\log(1/\varepsilon)$, and the amplitude of its output can be as small as $1/\kappa$. Amplitude amplification therefore multiplies the cost by another factor of order $\kappa$ (see [[inverse-polynomials]]). [[variable-time-amplification|Variable-time amplitude amplification]] removes most of this second factor. The solvers on this page remove it completely. Their cost $O(\kappa\log(1/\varepsilon))$ matches the lower bound in both parameters [@costa2022].

## Adiabatic evolution and a filter

The first solver of this kind prepares an approximate solution with an adiabatic evolution and then applies the [[eigenstate-filter|eigenstate filter]]. With the filter, the cost depends on the precision only through $\log(1/\varepsilon)$ [@lintong2020filter]. With a discrete adiabatic theorem and the qubitized walk operator, the total cost becomes $O(\kappa\log(1/\varepsilon))$, strictly linear in $\kappa$ [@costa2022].

## Kernel reflection without an adiabatic evolution

The adiabatic evolution is not necessary [@dalzell2024]. Let $t$ be an estimate of the norm $\|x\|$ of the solution. The system is enlarged by one row and one column,

$$
A_t=\begin{pmatrix}A&0\\0&t^{-1}\end{pmatrix},\qquad b'=\frac{b+e_m}{\sqrt2},\qquad G_t=(I-b'b'^\dagger)\,A_t ,
$$

so that $x_t=(x+t\,e_n)/\sqrt2$ solves $A_tx_t=b'$ and lies in the kernel of $G_t$. The nonzero singular values of $G_t$ lie in $[1/\kappa,1]$. The basis state $|e_n\rangle$ is easy to prepare and has the overlap $\cos\theta_t$ with $|x_t\rangle$, where $\theta_t=\arctan(\|x\|/t)$. A reflection about the kernel of $G_t$ turns $|e_n\rangle$ into $\cos(2\theta_t)|e_n\rangle+\sin(2\theta_t)|x\rangle$. For $t=\|x\|$, the result is the solution itself.

The polynomial that projects onto the kernel is

$$
F_{\Delta,\ell}(x)=\frac{T_\ell\!\left(\frac{1+\Delta^2-2x^2}{1-\Delta^2}\right)}{T_\ell\!\left(\frac{1+\Delta^2}{1-\Delta^2}\right)},\qquad \Delta=\frac1\kappa,\qquad \ell=\Big\lceil\tfrac{\kappa}{2}\ln\tfrac{2}{\eta}\Big\rceil ,
$$

with $F(0)=1$ and $|F|\le\eta$ on $[\Delta,1]$. The reflection uses a polynomial of the same degree $2\ell$, with the value 1 at 0 and values within $4\eta/(1+\eta)$ of $-1$ on $[\Delta,1]$. If the norm is known exactly, the query cost is

$$
(1+O(\varepsilon))\,\kappa\ln\frac{2\sqrt2}{\varepsilon} .
$$

If the norm is unknown, it can be estimated with $O(\kappa)$ queries through a sequence of systems with growing condition number. The resulting optimal solver has the explicit bound $56\,\kappa+1.05\,\kappa\ln(1/\varepsilon)+o(\kappa)$ [@dalzell2024].

## Comparison with polynomials for $1/x$

> **My own analysis.** The filter $F_{\Delta,\ell}$ is the filter from the page on [[eigenstate-filter|eigenstate filtering]]. It is also the residual polynomial $R_n(x^2)$ of Chebyshev iteration on the page [[inverse-polynomials]], with $n=\ell$. The direct method applies $(1-R_n(x^2))/x$, and the kernel projection applies $R_n(x^2)$ itself. For the same accuracy, both polynomials therefore have about the same degree, $\kappa\ln(2/\eta)$. The amplitudes differ. The polynomial for $1/x$ has to be divided by its maximum, which is of order $\kappa$. The filter has the value 1 on the kernel, so the component of the prepared state in the kernel keeps its amplitude, which is of order 1.

The remaining cost is the preparation of a state with constant overlap and the estimate of $\|x\|$.

## Numerical results

**[@costa2026].** *Setup:* numerical query counts of the discrete adiabatic solver and of the solver with kernel reflection on two families of random linear systems. *Result:* if the norm of the solution is unknown, the adiabatic solver performs slightly better. If it is known, kernel reflection performs significantly better for non-Hermitian matrices. According to the abstract, earlier numerical tests had found that the constant of the adiabatic solver is about 1200 times smaller than its proven bound.
