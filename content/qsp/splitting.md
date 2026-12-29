=== variable-time-amplification
title: Variable-time amplitude amplification
summary: The degree and the amplification are matched to each component of the state, so matrix inversion costs about $\kappa$ instead of $\kappa^2$.
gain: In matrix inversion, each component of the state goes through only the degree and the amplification that its singular value requires. The cost becomes nearly linear in $\kappa$ instead of order $\kappa^2\log(\kappa/\varepsilon)$.
condition: The required degree must differ between the parts of the spectrum, as it does for $1/x$. The window functions that separate the parts have to be bounded and overlap smoothly.
access: a block encoding and a state preparation
changes: the degree and the amplification of each piece
kind: quadratic, up to logarithms: $\kappa^2\to\kappa$
keywords: vtaa ambainis childs kothari somma chakraborty gilyen jeffery low su dyadic linear systems inverse
related: inverse-polynomials, bisection-thresholds, piecewise-qsvt, filters-for-linear-systems
---
In the direct method for matrix inversion, the same polynomial of high degree is applied to every component of the state. The whole circuit is then repeated many times in amplitude amplification. Both factors are needed, but for different components. Small singular values require the high degree, but the inversion gives them a large amplitude. Large singular values require only a low degree, but they come out with a small amplitude and need many rounds of amplification.

Variable-time amplitude amplification treats the components separately. A component stops as soon as its own part of the computation is finished, and the amplification is carried out in stages. The two factors are then no longer multiplied for every component, and the total cost grows nearly linearly with the condition number instead of quadratically.

***

With plain QSVT, we apply an odd polynomial of degree $O(\kappa\log(\kappa/\varepsilon))$ that approximates $1/(2\kappa x)$ on $[1/\kappa,1]$ (see [[inverse-polynomials]]). The success amplitude is $\|A^{-1}b\|/(2\kappa)$, which can be as small as $1/(2\kappa)$, so amplitude amplification needs $O(\kappa)$ rounds. The total cost is of order $\kappa^2\log(\kappa/\varepsilon)$.

Now split $[1/\kappa,1]$ into dyadic pieces $[2^{-k-1},2^{-k})$. On piece $k$, a degree of order $2^k$ suffices. After the inversion, the amplitude on this piece is larger by a factor of about $2^k$ than on the piece next to 1. It therefore needs fewer rounds of amplification. A schedule that amplifies each piece only as far as necessary uses this difference.

::fig variable-time-amplification | Schematic of the dyadic pieces for $\kappa=64$. Each piece needs a degree proportional to $2^{k+1}$, while a single polynomial for the whole interval has the largest degree everywhere.

The method separates the pieces with smooth window functions (see [[piecewise-qsvt]]). On each piece, a constant or a low-degree approximation of $1/\sigma$ is then sufficient.

## Published algorithms

- **The original idea.** An algorithm is split into stages that stop at different times, and each stage is amplified only as far as necessary. The cost depends on an average stopping time instead of the largest one [@ambainis2012].
- **Linear systems.** With gapped phase estimation of increasing precision in the stages, the query cost is nearly linear in $\kappa$, and it depends on the precision as $\operatorname{polylog}(1/\varepsilon)$ [@cks2017].
- **Block encodings.** The method has been formulated for block encodings, including negative powers $A^{-c}$ [@cgj2019].
- **A simpler schedule.** The singular values are divided into intervals of ratio 3, and a constant takes the place of $1/\sigma$ on each interval. The deterministic schedule needs $\Theta(1/\sqrt{p})$ calls to the state preparation and $O(\kappa\log(1/p)(\log\log(1/p)+\log(1/\varepsilon)))$ calls to the block encoding, where $p$ is the success probability [@lowsu2026].

The solvers on the page [[filters-for-linear-systems]] reach $O(\kappa\log(1/\varepsilon))$ without the additional logarithms.

=== bisection-thresholds
title: Binary search for phase and energy estimation
navtitle: Binary search for phases and energies
summary: A phase or an energy is found with a sequence of comparisons, most of which need only a polynomial of low degree.
gain: A phase or an energy is located by a sequence of comparisons with a threshold. Each comparison needs a step that is only as sharp as the current interval requires. Coherent estimation then needs neither a quantum Fourier transform nor a median over several estimates.
condition: The output must be a number, such as a phase, an energy or an amplitude. The algorithm must tolerate that a comparison is uncertain close to its threshold.
access: a block encoding or a controlled unitary
changes: the depth of each circuit
kind: a constant factor, 14 to 20 in the published counts for coherent estimation
keywords: rall coherent phase estimation energy amplitude bisection threshold thresholds lin tong qet-u binary search
related: smooth-steps, eigenstate-filter, qet-u, variable-time-amplification
---
The energy of a state can be found with a sequence of comparisons of the form "is the energy below this threshold?". After each answer, the interval that contains the energy is smaller, as in a binary search.

Each comparison requires a polynomial that approximates a step function. As long as the interval is large, the step can be wide and the polynomial has a low degree. Only the last comparisons need a sharp step. The new intervals can overlap, so an uncertain answer close to a threshold does no harm.

***

A step of width $\varepsilon$ requires a degree of order $(1/\varepsilon)\log(1/\varepsilon')$, where $\varepsilon'$ is the error of the polynomial (see [[smooth-steps]]). In a binary search, each comparison uses a shifted and smoothed sign function whose width matches the current interval. The answer may be wrong if the energy lies inside the transition of the step. This version of the problem is called fuzzy bisection [@dlt2022].

## Coherent estimation

Phase, energy and amplitude estimation can be carried out one bit at a time, with all amplification done by singular value transformation. The estimate is written into a register without intermediate measurements, so these coherent algorithms can be used as subroutines. They need no quantum Fourier transform and no quantum sorting network for a median [@rall2021]. Asymptotically, their scaling is the same as that of textbook phase estimation, so the improvement is a constant factor.

## Ground-state energy

The ground-state energy can be found with the same kind of search [@lintong2020ground; @dlt2022]. A step polynomial with the threshold $\mu$ is applied to a state with a known overlap with the ground state. The measured success probability shows whether the ground-state energy lies below or above $\mu$, up to the width of the step. With [[qet-u|QET-U]], each comparison needs only one ancilla qubit, which is measured repeatedly.

## Numerical results

**[@rall2021].** *Setup:* query counts with carefully chosen constants. For phase estimation, the count is the number of queries to the controlled unitary and its inverse. For energy estimation, it is the number of queries to the block encoding of $H$, with Hamiltonian simulation for the textbook method built by singular value transformation. The baseline is textbook phase estimation with median amplification, given the best constants known from the literature. The parameters are the number of bits $n$, the rounding-promise parameter $\alpha$ and the diamond-norm error $\delta$. *Result:* once $n\gtrsim10$, $\alpha\lesssim2^{-10}$ and $\delta\lesssim10^{-30}$, the ratio of query counts stabilizes at about 14 for phase estimation and about 20 for energy estimation. The new algorithms also need fewer ancilla qubits, which this count leaves out.

=== piecewise-qsvt
title: Piecewise QSVT and window functions
summary: A function with a kink or a singularity is split into pieces, so that no single polynomial has to cover the whole interval.
gain: A target with a kink or a singularity, such as $x^\alpha$ or $\log x$, is split into pieces that need only a low degree. With a diagonal block encoding, each piece has its own polynomial. With window functions, the split works for any block encoding, but every piece also has the degree of its window.
condition: The version with separate polynomials needs a diagonal block encoding whose segments have a length that is a power of 2. For window functions, the narrowest transition determines the degree.
access: a diagonal block encoding (segments), or any block encoding (window functions)
changes: the degree
kind: the degree of each segment instead of a global degree
keywords: o'brien sunderhauf state preparation window rectangle function lemma 29 b-spline kaiser smooth windows
related: variable-time-amplification, phase-estimation-windows, angle-variable-steps, inverse-polynomials
---
Some functions have a kink or an infinitely steep point, such as the square root at zero. A single polynomial for the whole interval then needs a very high degree. It is easier to split the interval and to approximate each piece separately.

There are two ways to do this. In state preparation, each grid point has an address, and the circuit can select a different polynomial for each segment of addresses. Each segment then needs only a low degree. For a general matrix, smooth window functions separate the pieces. The windows are polynomials themselves, and the narrowest one determines the degree.

***

## Piecewise QSVT

Piecewise QSVT applies different polynomials to different segments of a diagonal block encoding [@obrien2025]. The segments are blocks of computational basis states whose length is a power of 2. The address register selects the phase factors for each segment, so no window function is needed. Targets such as $x^\alpha$ and $\log x$ can be prepared in this way, with a high degree only near the singular point.

One application is a B-spline window state with exponentially small tails for phase estimation (see [[phase-estimation-windows]]).

## Window functions

For a general block encoding, the target is multiplied by a smooth window, for example by a polynomial approximation of a rectangle function [@gslw2019 | Lemma 29]. The degree of the product is the degree of the window plus the degree of the piece. The pieces have to be added with a linear combination of unitaries, which lowers the amplitude. A window also keeps polynomials for $1/x$ bounded on all of $[-1,1]$, although $1/x$ itself is unbounded near 0 [@rule2026].

::fig piecewise-qsvt | Schematic. Left: four smooth windows, built from erf steps, whose sum is 1. Right: each window is multiplied by one piece of $\sqrt{x}$, whose derivative is infinite at 0. Every piece is smooth on its own interval, so its polynomial can have a low degree. The degree of the product also contains the degree of the window.

If the transitions have the width $\delta$, a window has a degree of order $(1/\delta)\log(1/\varepsilon)$. For the same width in $x$, windows close to $\pm1$ need a lower degree than windows in the middle (see [[endpoint-principle]]).

## Numerical results

**[@obrien2025].** *Setup:* Toffoli cost of preparing a window state for phase estimation with 25 base qubits. The Kaiser parameter and the B-spline order are each chosen to minimize the probability of a wrong estimate. The B-spline window state is prepared with piecewise QSVT and 4 additional ancilla qubits, then compared with the preparation of the Kaiser window state. *Result:* in the plotted comparison, the B-spline window state needs up to 50 times fewer Toffoli gates.
