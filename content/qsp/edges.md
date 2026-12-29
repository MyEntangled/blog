=== endpoint-principle
title: Resolution of a polynomial near the endpoints ±1
navtitle: Resolution near the endpoints
summary: Near $\pm1$, a polynomial can be much steeper than in the middle of $[-1,1]$, so sharp features there need only about the square root of the usual degree.
gain: A bounded polynomial of degree $d$ resolves features of width $1/d^2$ near $\pm1$, but only of width $1/d$ in the middle of $[-1,1]$. A feature of width $\delta$ therefore needs a degree of order $1/\sqrt{\delta}$ near an endpoint, instead of $1/\delta$.
condition: The feature must lie close to $x=\pm1$ after the Hamiltonian has been divided by its normalization factor. A shift by a multiple of the identity does not help, because it also increases the normalization factor.
access: any block encoding
changes: the degree
kind: quadratic: $1/\delta\to1/\sqrt{\delta}$
keywords: endpoint principle markov bernstein inequality ellipse angle variable resolution chebyshev edge of the spectrum
related: uniform-spectral-amplification, low-energy-simulation, angle-variable-steps
---
How fast a polynomial of fixed degree can change depends on the position. Near the two ends of the interval $[-1,1]$, a polynomial can be much steeper than in the middle.

The reason becomes visible after the substitution $x=\cos\theta$. In the angle $\theta$, a polynomial of degree $d$ is a sum of waves with frequencies up to $d$, and its resolution is the same at every angle. The projection onto the $x$-axis compresses the angles near the two ends, so the resolution in $x$ is much finer there.

Most quadratic improvements in this guide come from this effect. If the sharp feature of a problem lies at an endpoint, the required degree is only about the square root of the degree that the same feature needs in the middle.

***

Two classical inequalities make the statement precise. For a polynomial $p$ of degree $d$ [@markovsurvey2021],

$$
\max_{[-1,1]}|p'| \le d^2 \max_{[-1,1]}|p|, \qquad |p'(x)| \le \frac{d}{\sqrt{1-x^2}}\,\max_{[-1,1]}|p| \quad (-1<x<1).
$$

The first is the Markov inequality, and the second is the Bernstein inequality. A polynomial that is bounded by 1 can therefore change by $O(1)$ over a distance of about $1/d^2$ near $\pm1$, but only over a distance of about $1/d$ near $x=0$.

The substitution $x=\cos\theta$ gives the same scaling. The function $p(\cos\theta)$ is a trigonometric polynomial of degree $d$, and it resolves widths of order $1/d$ at every angle. Near $\theta=0$ we have $1-x\approx\theta^2/2$, so a width of $1/d$ in $\theta$ is a width of about $1/(2d^2)$ in $x$. The angle $\theta$ is also the rotation angle of the signal operator in QSP.

::fig semicircle | Equal steps of the angle $\theta$ on a half circle and their projections $x=\cos\theta$ onto $[-1,1]$. In the middle, neighbouring points are about $\pi/d$ apart. Near the ends, the distance is of order $1/d^2$. A polynomial of degree $d$ has this resolution.

## The Bernstein ellipse

For an analytic target function, the nearest singularity determines the degree. Suppose that $f$ is analytic and bounded inside the Bernstein ellipse $E_\rho$, which has the foci $\pm1$ and the sum of semi-axes $\rho$. Then its Chebyshev coefficients decay like $\rho^{-k}$, and the degree for an error $\varepsilon$ is about $\log(1/\varepsilon)/\log\rho$ [@trefethen]. The position of the singularity makes a large difference:

- a singularity at distance $\eta$ beyond an endpoint, at $x=1+\eta$, gives $\log\rho\approx\sqrt{2\eta}$ and a degree of order $\log(1/\varepsilon)/\sqrt{\eta}$;
- a singularity at distance $\eta$ from the middle, at $x=i\eta$, gives $\log\rho\approx\eta$ and a degree of order $\log(1/\varepsilon)/\eta$.

::fig endpoint-principle | Left: the extrema of $T_{20}$ lie at $\cos(\pi j/20)$. Their spacing is about $\pi/d$ in the middle and of order $1/d^2$ near $\pm1$. Right: Chebyshev coefficients of $\eta/(1+\eta-x)$, with a pole at distance $\eta=0.01$ beyond $x=1$, and of $\eta^2/(x^2+\eta^2)$, with poles at distance $\eta$ from $x=0$. The dotted lines are the rates that follow from the Bernstein ellipse.

## A step at different positions

::widget step d=40 a=0 damping=on | A step at the position $a$, approximated by a Chebyshev series of degree $d$ with Jackson damping. If you move the step toward an endpoint, the transition becomes narrower in $x$, in proportion to $\sqrt{1-a^2}$. Its width in the angle stays the same.

## Two consequences

1. **The angle as the design variable.** The degree is determined by how fast the target function changes in the angle $\theta=\arccos x$. It is therefore useful to write the target as a function of the angle first.
2. **The cost of the bound.** The condition $|P|\le1$ must hold on all of $[-1,1]$, and this can raise the degree. For the exponential function, a bounded approximation can need the square of the degree of an unbounded one [@tangtian2023].

## Shifts by a multiple of the identity {#shift}

It is natural to try to move a feature to an endpoint with a shift. Let $\alpha$ be the normalization factor of the block encoding of $A$. The shifted matrix $(A-cI)/(\alpha+c)$ with $c>0$ does have its eigenvalues closer to $-1$, but the larger normalization factor also shrinks every width. Write $s=c/\alpha$. An eigenvalue $x$ moves to $x'=(x-s)/(1+s)$, and a width $\delta$ becomes $\delta'=\delta/(1+s)$. By the Bernstein inequality, a feature of width $\delta$ at $x$ needs a degree of about $\sqrt{1-x^2}/\delta$. After the shift, this estimate becomes

$$
\frac{\sqrt{1-x'^2}}{\delta'}=\frac{\sqrt{(1+x)(1-x+2s)}}{\delta}=\sqrt{1+\frac{2s}{1-x}}\;\frac{\sqrt{1-x^2}}{\delta} .
$$

The degree increases for every $x$ and every $s>0$. By symmetry, a shift in the other direction has the same effect. An improvement therefore requires a block encoding in which the feature already lies near an endpoint. (This argument is my own analysis. The page [[uniform-spectral-amplification]] describes a published result for a uniform rescaling.)

## A quick check for a given Hamiltonian

> **My own analysis.** Let $E$ be the energy of interest and $\lambda$ the normalization factor, and compute $r=(E+\lambda)/(2\lambda)$. This is the position of $E$ in $[-\lambda,\lambda]$, scaled to $[0,1]$. By the Bernstein inequality, the degree is about $2\sqrt{r(1-r)}$ times the degree for the same feature in the middle. The gain is therefore large only if $r$ or $1-r$ is small. In many LCU block encodings, $\lambda$ is much larger than the spectral norm of $H$. All energies then lie near the middle, with $r\approx1/2$, and the block encoding has to be improved first. The pages [[sum-of-squares-amplification]] and [[smaller-normalization]] describe two ways to do this.

=== uniform-spectral-amplification
title: Uniform spectral amplification of low-energy subspaces
navtitle: Uniform spectral amplification
summary: A polynomial spreads out the eigenvalues in a narrow interval at the lower end of the spectrum, so that later steps need less precision.
gain: Eigenvalues in a narrow interval $[-1,-1+\Delta]$ are spread out by a factor of about $1/\Delta$. This takes only about $1/\sqrt{\Delta}$ queries, up to logarithmic factors.
condition: The eigenvalues of interest must lie within $\Delta$ of an endpoint of $[-1,1]$. For Hamiltonian simulation, a uniform rescaling of the whole spectrum gives no net gain.
access: a block encoding of $H$ with the low energies near $x=-1$
changes: the degree
kind: quadratic: a factor $1/\Delta$ for about $1/\sqrt{\Delta}$ queries
keywords: low chuang stretch spectrum normalization rescaling hamiltonian simulation low-energy subspace
related: endpoint-principle, smaller-normalization, sum-of-squares-amplification
---
Suppose that all eigenvalues of interest lie in a thin interval at the lower end of the spectrum. Every later step of the algorithm then has to resolve differences that are tiny compared with the full range $[-1,1]$.

Uniform spectral amplification first applies a polynomial that is almost a straight line with a large slope on this interval. The eigenvalues are spread out, and the later steps can work with less precision. Because a polynomial can be very steep near an endpoint, the number of queries is only about the square root of the slope.

***

Let $H'$ be block-encoded with eigenvalues in $[-1,1]$, and let the eigenvalues of interest lie in $[-1,-1+\Delta]$. There is a polynomial with $|P|\le1$ on $[-1,1]$ that is close to a linear function of slope about $1/\Delta$ on this interval. For an error $\varepsilon$ on the interval, it needs $O(\Delta^{-1/2}\log^{3/2}(1/(\Delta\varepsilon)))$ queries [@lowchuang2017usa | Theorem 3].

The square root comes from the [[endpoint-principle|better resolution near the endpoints]]. In the angle $\theta=\arccos(-x)$, the interval has a width of about $\sqrt{2\Delta}$, and a trigonometric polynomial of degree of order $1/\sqrt{\Delta}$ resolves it.

## Amplification in the middle of the interval

Uniform singular value amplification multiplies every singular value below $(1-\delta)/\gamma$ by $\gamma$, with a polynomial of degree $O((\gamma/\delta)\log(\gamma/\varepsilon))$ [@gslw2019]. Here the amplified values lie around $x=0$, and the number of queries is proportional to $\gamma$. Near an endpoint, the same factor $\gamma$ needs only about $\sqrt{\gamma}$ queries.

## Hamiltonian simulation in the low-energy subspace

The amplified block encoding can be used for Hamiltonian simulation. For a block encoding with normalization factor $\alpha$, the evolution for a time $t$ then needs $O(t\alpha\sqrt{\Delta}\log^{3/2}(t\alpha/\varepsilon)+\Delta^{-1/2}\log^{5/2}(t\alpha/\varepsilon))$ queries instead of about $t\alpha$ [@lowchuang2017usa | Corollary 2]. The page [[energy-window-polynomials]] compares this with a single polynomial.

## Rescaling of the whole spectrum

If $\|H\|\le\Lambda\ll\alpha$, the normalization factor can be lowered from $\alpha$ to about $2\Lambda$ with $O((\alpha/\Lambda)\log(1/\varepsilon))$ queries. For Hamiltonian simulation, this costs as much as it saves later, so there is no net gain [@lowchuang2017usa]. A shift by a multiple of the identity gives no gain either (see [[endpoint-principle#shift|the argument about shifts]]).

## Numerical results

**Setup.** Interval width $\Delta=0.01$ and degree $d=20=2/\sqrt{\Delta}$. The target is the linear map $-1+(x+1)/(2\Delta)$, which sends $[-1,-0.99]$ onto $[-1,-0.5]$ and has the slope 50. A linear program minimizes the maximum error at 200 equispaced points of $[-1,-0.99]$, without a parity condition. The constraint $|P|\le1$ is imposed at 20,000 points of $[-1,1]$ that are equispaced in the angle. The error is then evaluated at 5000 equispaced points of $[-1,-0.99]$.

**Result.** The maximum error on the interval is $2.8\cdot10^{-5}$.

::fig uniform-spectral-amplification | Left: the polynomial stays within $[-1,1]$ on the whole interval. Right: near $-1$ it follows the line of slope 50 on the fitting interval (shaded).

=== eigenstate-filter
title: Eigenstate filtering
summary: The optimal polynomial that keeps one known eigenvalue and removes all others, for a given spectral gap.
gain: A polynomial of degree $O(\log(1/\varepsilon)/\Delta)$ keeps one known eigenvalue and suppresses all eigenvalues at distance $\Delta$ or more from it to at most $\varepsilon$. No polynomial of the same degree gives a stronger suppression.
condition: The eigenvalue must be known well enough to shift it to $x=0$. A gap $\Delta$ must separate it from the rest of the spectrum.
access: a block encoding of $H$ and the eigenvalue to be kept
changes: the degree
kind: the optimal filter for a known gap
keywords: lin tong filter chebyshev projector ground state linear systems eigenstate filter
related: endpoint-principle, fixed-point-amplification, smooth-steps, bisection-thresholds, filters-for-linear-systems
---
An eigenstate filter keeps the component of a state that belongs to one eigenvalue and removes the others. For this, we need a polynomial that equals 1 at the chosen eigenvalue and is close to 0 on the rest of the spectrum.

The best polynomial for this task is known in closed form. After a change of variables, the rest of the spectrum lies in the interval $[-1,1]$, where the absolute value of a Chebyshev polynomial is at most 1. The chosen eigenvalue lies just outside this interval, where a Chebyshev polynomial grows very fast. After we divide by the large value there, the chosen eigenvalue has the value 1 and the others have exponentially small values.

***

Shift the Hamiltonian so that the eigenvalue to be kept is $0$, and suppose that all other eigenvalues satisfy $\Delta\le|x|\le1$. The filter is the even polynomial of degree $2\ell$ [@lintong2020filter]

$$
R_\ell(x;\Delta) = \frac{T_\ell\!\left(-1+2\,\dfrac{x^2-\Delta^2}{1-\Delta^2}\right)}{T_\ell\!\left(-1-\dfrac{2\Delta^2}{1-\Delta^2}\right)} .
$$

The argument of $T_\ell$ maps the set $\Delta\le|x|\le1$ onto $[-1,1]$, where $|T_\ell|\le1$. It maps $x=0$ to a point about $2\Delta^2$ below $-1$, where $|T_\ell|$ is at least $\cosh(2\ell\Delta)$. Hence $R_\ell(0)=1$ and

$$
|R_\ell(x;\Delta)| \le \frac{1}{\cosh(2\ell\Delta)} \le 2e^{-2\ell\Delta} \qquad (\Delta\le|x|\le1),
$$

so a degree $2\ell = O(\log(1/\varepsilon)/\Delta)$ suffices. No polynomial of degree $2\ell$ with value 1 at 0 has a smaller maximum on $\Delta\le|x|\le1$ [@lintong2020filter].

::fig eigenstate-filter | The filter $R_\ell(x;\Delta)$ for $\Delta=0.2$ and two degrees. On the log scale (right), the maximum on $|x|\ge\Delta$ falls exponentially with $\ell\Delta$, as the bound above states.

The map $x\mapsto x^2$ turns the gap $\Delta$ around the middle into a distance of order $\Delta^2$ from an endpoint. A feature at this distance needs a degree of order $1/\sqrt{\Delta^2}=1/\Delta$ (see [[endpoint-principle]]), which is the optimal scaling.

## Applications

The filter prepares a ground state once the ground energy is approximately known. After an adiabatic evolution, it also gives the solution of a linear system, with a cost that is nearly linear in $\kappa$ and logarithmic in $1/\varepsilon$ [@lintong2020filter]. The linear-system solvers with the optimal cost use the same filter in their last step (see [[filters-for-linear-systems]]).

=== fixed-point-amplification
title: Fixed-point amplitude amplification
summary: Amplitude amplification that reaches the target state even if the initial success probability is not known.
gain: The final success probability is at least $1-\delta^2$ for every initial success probability $p_0\ge w$, so $p_0$ need not be known. The quadratic speedup of Grover search is preserved.
condition: A lower bound $w$ on the initial success probability must be known. The phase factors are then given by explicit formulas.
access: reflections about the initial and the target state
changes: the amplitude
kind: robustness, with the scaling of Grover search
keywords: yoder low chuang grover search oblivious overshoot chebyshev fixed-point quantum search
related: eigenstate-filter, phase-algorithms, endpoint-principle
---
Each iteration of amplitude amplification rotates the state by a fixed angle toward the target state. After too many iterations, the state has rotated past the target, and the success probability decreases again. The right number of iterations depends on the initial success probability, which is often unknown.

Fixed-point amplification uses different phase factors in each iteration. They are chosen so that the final success probability is close to 1 whenever the initial one lies above a known lower bound. The number of iterations is of the same order as in ordinary amplitude amplification.

***

Let $p_0=\sin^2\theta$ be the initial success probability. After $k$ Grover iterations, the success probability is $\sin^2((2k+1)\theta)$, which oscillates in $k$. The phase factors of $\ell$ generalized Grover iterations, with $L=2\ell+1$, can be chosen such that the failure probability is

$$
1 - P_L(p_0) = \delta^2\, T_L^2\!\left(T_{1/L}(1/\delta)\,\sqrt{1-p_0}\right),
$$

and all of them have explicit formulas [@yoder2014]. Put $\gamma = T_{1/L}(1/\delta)=\cosh(\operatorname{arccosh}(1/\delta)/L)$. The argument $\gamma\sqrt{1-p_0}$ lies in $[0,1]$ exactly when $p_0\ge w = 1-\gamma^{-2}$. There $|T_L|\le1$, so the failure probability is at most $\delta^2$. A length $L\ge\log(2/\delta)/\sqrt{w}$ suffices.

::fig fixed-point-amplification | Final success probability against the initial one, for 10 standard Grover iterations and for a fixed-point sequence with $L=21$ and $\delta=0.1$. In the grey region $p_0\ge w\approx0.020$, the fixed-point sequence guarantees a success probability of at least $1-\delta^2$.

The square root of $w$ comes from the endpoint. The argument of $T_L$ crosses 1 exactly at $p_0=w$, and $T_L$ changes fastest there (see [[endpoint-principle]]). A threshold at $w$ therefore needs a length of only $O(\log(1/\delta)/\sqrt{w})$.

=== powers-and-exponentials
title: Low-degree approximations of monomials and exponentials
navtitle: Monomials and exponentials
summary: The power $x^s$ needs a degree of only about $\sqrt{s}$, and a decaying exponential $e^{-\beta(x+1)}$ a degree of about $\sqrt{\beta}$.
gain: The monomial $x^s$ on $[-1,1]$ can be approximated with a degree of about $\sqrt{s}$, and the exponential $e^{-\beta(x+1)}$ with a degree of about $\sqrt{\beta}$. Both degrees contain a further factor that grows slowly with the precision.
condition: The function must be steep only near an endpoint of $[-1,1]$. For a decaying exponential of a Hamiltonian, the lower end of the spectrum must lie near $x=-1$.
access: a block encoding with the relevant eigenvalues near $\pm1$
changes: the degree
kind: quadratic: $s\to\sqrt{s}$ and $\beta\to\sqrt{\beta}$
keywords: sachdeva vishnoi monomial power random walk markov chain fast-forwarding gibbs imaginary time
related: inverse-polynomials, hubbard-stratonovich, endpoint-principle
---
The function $x^{200}$ is almost zero on most of $[-1,1]$ and steep only very close to $\pm1$. This is where polynomials have their best resolution. A polynomial whose degree is about the square root of 200, times a factor for the precision, therefore approximates $x^{200}$ well.

The same holds for an exponential that decays from an endpoint. In quantum algorithms, $s$ steps of a random walk or an imaginary time $\beta$ can thus be replaced by about the square root.

***

In the Chebyshev basis, the monomial $x^s$ has the coefficients of a random walk:

$$
x^s = 2^{1-s}\sum_{\substack{0\le k\le s\\ k\equiv s \ (2)}}{}^{'}\binom{s}{\frac{s-k}{2}}\,T_k(x),
$$

where the prime halves the term with $k=0$. The coefficient of $T_k$ is the probability that a simple random walk of $s$ steps ends at distance $k$ from its start. Distances much larger than $\sqrt{s}$ are very unlikely, so the terms of high degree can be dropped. The truncation at degree $d$ has an error of at most $2e^{-d^2/(2s)}$, and $d=\sqrt{2s\log(2/\delta)}$ gives the error $\delta$ [@sv2014]. For example, $s=200$ and $\delta=10^{-3}$ give $d=56$.

## Exponentials

For $e^{-x}$ on $[0,b]$, a degree of order $\sqrt{b}$ is necessary, and it suffices up to factors of $\log(1/\delta)$ [@sv2014]. The smallest degree for an error $\delta$ is of order

$$
\max\Big\{\sqrt{b\log(1/\delta)},\ \frac{\log(1/\delta)}{\log\big(b^{-1}\log(1/\delta)\big)}\Big\}
$$

[@aggarwal2022]. For long intervals, $b\gtrsim\log(1/\delta)$, the first term is the relevant one. In the variable $x$ of a block encoding with normalization factor $\lambda$, the function $e^{-\beta\lambda(x+1)}$ on $[-1,1]$ has $b=2\beta\lambda$.

> **My own analysis.** Imaginary-time evolution and filters of Gibbs type have the same $\sqrt{\beta}$ scaling if the lower end of the spectrum lies at $-1$. If it lies in the middle of $[-1,1]$, the decay happens away from the endpoint and the advantage is lost. The page [[hubbard-stratonovich]] describes a different way to reach $\sqrt{\beta}$.

## Applications

- **Markov chains.** Let $D$ be the discriminant matrix of a reversible Markov chain, which equals the transition matrix if the chain is symmetric. The normalized state $D^t|v\rangle$ can be prepared with about $\sqrt{t}/\|D^t|v\rangle\|$ steps of a quantum walk [@apers2019]. This is the approximation above, applied to $x^t$.
- **Matrix inversion.** The CKS polynomial for $1/x$ contains the factor $(1-x^2)^b$ with $b$ of order $\kappa^2$. The same approximation lowers its degree to $O(\kappa\log(\kappa/\varepsilon))$ (see [[inverse-polynomials]]).

## Numerical results

**Setup.** The monomial $x^{200}$, truncated at the degree that the bound guarantees for $\delta=10^{-3}$, $d=\lceil\sqrt{2s\log(2/\delta)}\rceil=56$. The truncation keeps the exact Chebyshev coefficients from the binomial formula above. The error is the maximum over 8001 equispaced points of $[-1,1]$.

**Result.** The actual error is $5.0\cdot10^{-5}$, well below the guaranteed $10^{-3}$.

::fig powers-and-exponentials | Left: $x^{200}$ and its truncation at degree 56. Right: the error of the truncation on $[-1,1]$.

=== linear-systems-near-identity
title: Positive-definite linear systems with A = I − B
navtitle: Positive-definite linear systems
summary: For some positive-definite linear systems, the degree grows with the square root of the condition number.
gain: With a block encoding of $B=I-A$ in place of $A$, the singularity of the inverse lies just beyond an endpoint of $[-1,1]$. The degree drops from order $\kappa$ to order $\sqrt{\kappa}$, up to logarithmic factors.
condition: The matrix $A$ must be positive definite, and we need a block encoding of $B$ with its spectrum in $[-1,1-\eta/\kappa]$ or a suitable factorization of $A$. For general positive-definite systems, the cost remains linear in $\kappa$.
access: a block encoding of $B=I-A$
changes: the degree
kind: quadratic: $\kappa\to\sqrt{\kappa}$
keywords: orsucci dunjko positive definite condition number preconditioner neumann near identity
related: endpoint-principle, inverse-polynomials, sum-of-squares-amplification
---
To solve a linear system with QSVT, we apply a polynomial that approximates $1/x$. The function $1/x$ is singular at $x=0$. With a block encoding of $A$, this point lies in the middle of $[-1,1]$, where the resolution of a polynomial is lowest.

For some positive-definite matrices, we can use a block encoding of $B=I-A$ instead. The target function becomes $1/(1-y)$, whose singularity lies just beyond the endpoint $y=1$. The degree is then only about the square root of the usual one.

***

Let $A$ be positive definite with eigenvalues in $[1/\kappa,1]$. The standard target is $1/x$ on $[1/\kappa,1]$, extended to an odd function. Its singularity at $0$ lies in the middle of $[-1,1]$, and the degree is of order $\kappa\log(\kappa/\varepsilon)$.

Now suppose that we have a block encoding of $B=I-A$, and that the spectrum of $B$ lies in $[-1,1-\eta/\kappa]$ for a constant $\eta$. The target becomes

$$
\frac{1}{1-y}, \qquad y\in\left[-1,\,1-\frac{\eta}{\kappa}\right],
$$

with a singularity at distance $\eta/\kappa$ beyond the end of the spectrum. The Bernstein ellipse of this interval has $\log\rho$ of order $\sqrt{\eta/\kappa}$ (see [[endpoint-principle]]), so the degree is of order $\sqrt{\kappa/\eta}$ up to logarithmic factors. For such systems, the quadratic improvement has been proved [@orsucci2021]. The complete construction also keeps the polynomial bounded between the spectrum and $y=1$, which this sketch leaves out.

## Factorization as a preconditioner

A decomposition $A=LL^\dagger$ can be used as a preconditioner, and this gives the same quadratic improvement for further classes of positive-definite systems [@orsucci2021]. The idea is close to [[sum-of-squares-amplification|spectral amplification]], where a factor also takes the place of the matrix.

## Limitations

Positive definiteness alone is not enough. With standard access to $A$, the worst-case cost is at least linear in $\kappa$ also for positive-definite matrices [@orsucci2021].

=== angle-variable-steps
title: Closed-form step polynomials in arcsin x
navtitle: Closed-form step polynomials
summary: Step polynomials with explicit Chebyshev coefficients and a nearly optimal error.
gain: If a smooth step is written as an error function of $\arcsin x$ instead of $x$, its Chebyshev coefficients have a closed form. The error is within a logarithmic factor of the optimum. For a step away from $x=0$, the degree is also lower than in the usual construction.
condition: The construction covers step, sign and threshold functions with a given transition width. The step must lie a few widths away from the endpoints.
access: any block encoding
changes: the degree
kind: a constant factor, $1+\sqrt2$ for the step of phase estimation
keywords: rule erf arcsin closed form chebyshev coefficients gaussian damping phase estimation angle variable nearly optimal
related: smooth-steps, endpoint-principle, chebyshev-truncation, piecewise-qsvt
---
A step function is usually smoothed with the error function of $x$ and then expanded in Chebyshev polynomials. For a polynomial on $[-1,1]$, however, the natural variable is an angle, because its resolution is the same at every angle.

If the error function is written in the angle, the coefficients of the polynomial are given by a simple formula. For a step in the middle of the interval, both constructions have about the same degree. For a step closer to an endpoint, as in phase estimation, the version in the angle needs a lower degree.

***

The standard smooth step is $\tfrac12(1+\operatorname{erf}(k(x-a)))$ (see [[smooth-steps]]). The alternative is an error function in $\varphi=\arcsin x$,

$$
S(x) = \tfrac12\left(1+\operatorname{erf}\big(k(\arcsin x-\arcsin a)\big)\right),
$$

which leads to step and sign polynomials whose Chebyshev coefficients have a closed form with a Gaussian damping factor [@rule2026]. These polynomials agree with the Chebyshev projections of $S$ up to terms that are exponentially small in $k$. Their error is at most the best possible error for $S$ at the same degree, times a factor that grows logarithmically with the degree [@rule2026].

## Comparison with the standard construction

Near $x=a$, the function $\arcsin x$ has the slope $1/\sqrt{1-a^2}$. An error function of steepness $k$ in $\varphi$ therefore has a steepness of about $k/\sqrt{1-a^2}$ in $x$. The standard step is built from an approximation of $\operatorname{erf}(k'y)$ on a symmetric interval that has to contain $y=x-a$, so its steepness enters as $(1+a)k'$. If the degree is proportional to the steepness in both constructions, equal transition widths give the ratio of degrees

$$
\frac{M}{N}\approx\frac{1+a}{\sqrt{1-a^2}},
$$

which is 1 at $a=0$ and $1+\sqrt2$ at $a=1/\sqrt2$, the position used in phase estimation [@rule2026].

::fig angle-variable-steps | Steps with the same width in $\varphi=\arcsin x$, at three positions $a$. In the variable $x$ (right), the step at $a=0.97$ is much sharper. Its degree is still determined by the width in the angle, as long as the step stays a few widths away from the endpoint.

## Practical notes

- At a fixed width in $x$, a step close to $\pm1$ needs a lower degree than a step in the middle. If the application allows it, it is better to specify the width in the angle.
- The closed-form coefficients make a numerical optimization unnecessary. Their Gaussian factor also suppresses Gibbs oscillations (see [[chebyshev-truncation]]).
- A smooth window of the same kind keeps polynomials for $1/x$ bounded on the whole interval [@rule2026] (see [[piecewise-qsvt]]).

## Numerical results

**[@rule2026].** *Setup:* an even step at $a=1/\sqrt2$, required to be within $10^{-3}$ of 0 or 1 outside a window of width $0.05$ around $\pm a$. The analytic formulas give the steepness $k\approx72$ for the step in $\varphi$ and $k_0\approx99$ for the step in $x$, which becomes $(1+a)k_0\approx169$ inside the shifted polynomial. *Result:* if the degree is proportional to the steepness, the step in $x$ needs about $2.4$ times the degree of the step in $\varphi$, in line with $1+\sqrt2$. This factor is an estimate for these parameters. In the plotted error curves at equal degree, the step in $x$ converges much more slowly.
