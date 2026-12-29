=== sum-of-squares-amplification
title: Spectral amplification with sums of squares
navtitle: Sum-of-squares spectral amplification
summary: The quantum computer works with a square root of the Hamiltonian, in which the low energies are farther apart and easier to resolve.
gain: If $H+\beta=B^\dagger B$ and $B$ is block-encoded instead of $H$, the low energies $E$ appear as singular values $\sqrt{E+\beta}$, which are much farther apart. For energies within $\Delta$ of the bound $-\beta$, energy estimation takes $\Theta(\sqrt{\Delta\lambda}/\varepsilon)$ queries instead of $\Theta(\lambda/\varepsilon)$.
condition: We need a decomposition $H+\beta=\sum_jB_j^\dagger B_j$ whose lower bound $-\beta$ is close to the energies of interest. Frustration-free Hamiltonians and discretized PDE operators come with such a decomposition, and in general a semidefinite program finds one.
access: a block encoding of a square root of $H+\beta$
changes: the degree
kind: quadratic in $\lambda$: $\lambda\to\sqrt{\lambda\Delta}$
keywords: king low babbush somma rubin semidefinite program sos sossa syk electronic structure ground state energy estimation boixo frustration free adiabatic gap square root of the hamiltonian finite element stiffness matrix strain gradient operator laplacian incidence implicit euler crank nicolson heat equation diffusion time marching pde sum of squares spectral gap amplification
related: first-order-factor, low-energy-simulation, hubbard-stratonovich, endpoint-principle, smaller-normalization, linear-systems-near-identity, eigenstate-filter
---
A square root spreads out small numbers. For example, $0.0001$ and $0.0004$ become $0.01$ and $0.02$. The low energies of a Hamiltonian are small numbers of this kind, because they lie close together at the bottom of a much larger range.

Spectral amplification uses this effect. We write the Hamiltonian as a sum of squares, and the quantum computer works with its square root. Small gaps become larger, so fewer queries are needed to estimate or separate the energies. The improvement is large only if the sum of squares gives a lower bound that is close to the ground energy.

***

Suppose that for some shift $\beta$ there are operators $B_j$ with

$$
H+\beta = \sum_j B_j^\dagger B_j = B^\dagger B, \qquad B = \sum_j |j\rangle\otimes B_j .
$$

A block encoding of $B$ has the singular values $\sigma=\sqrt{E+\beta}$, where $E$ is an eigenvalue of $H$. If $E+\beta\approx\Delta$, then $d\sigma/dE = 1/(2\sqrt{\Delta})$, and an energy error $\varepsilon$ corresponds to the larger error $\varepsilon/(2\sqrt{\Delta})$ in $\sigma$. If the normalization factor of $B$ is of order $\sqrt{\lambda}$, phase estimation of $\sigma$ takes about $\sqrt{\lambda\Delta}/\varepsilon$ queries. A standard block encoding of $H$ requires $\lambda/\varepsilon$. (This is only a sketch. The papers cited below contain the precise statements.)

::fig sum-of-squares | Eleven energies of $H+\beta$, scaled to $[0,1]$, and the corresponding singular values of $B$, also scaled to $[0,1]$. The six lowest energies lie within $0.09$ of zero. After the square root, they spread over a third of the range.

## Relation to the resolution near the endpoints {#roots-and-edges}

The square root and the [[endpoint-principle|better resolution near the endpoints]] are the same effect in two variables. Scale the singular value to $\sigma\in[0,1]$ and put $x=2\sigma^2-1$. The double-angle formula of the Chebyshev polynomials reads

$$
T_n(2\sigma^2-1)=T_{2n}(\sigma),
$$

so the polynomials of degree $n$ in $x$ are exactly the even polynomials of degree $2n$ in $\sigma$. The point $\sigma=0$, in the middle of the interval for $\sigma$, is the endpoint $x=-1$.

::fig roots-and-edges | The same points of the circle in two variables. Equal steps of the angle $\vartheta$ are projected onto the axis of $\sigma=\cos\vartheta$ (bottom) and onto the axis of $x=\cos2\vartheta$ (top). Around $\sigma=0$ the projected points are widest apart, and around the corresponding endpoint $x=-1$ they are closest together.

This has two consequences.

- **Block encoding of the square root.** QSVT applies an even polynomial $Q(\sigma)=q(\sigma^2)$, and $q$ has to be bounded only on $[0,1]$. The low energies lie at the endpoint $0$ of this interval. With a block encoding of $B^\dagger B$ itself, $q$ has to be bounded on all of $[-1,1]$, and the low energies lie in the middle. A feature of width $\delta$ then needs a degree of order $1/\delta$ instead of $1/\sqrt{\delta}$.
- **Tightness of the bound.** The improvement requires that the energies of interest lie close to $\sigma=0$. A square root that is built only from a given block encoding of $H$ gives no more than the effect at the endpoints (see [[low-energy-simulation]]).

## Frustration-free Hamiltonians {#frustration-free}

For some Hamiltonians the square root is explicit. Let $H=\sum_k a_k\Pi_k$ with $a_k>0$ and projectors $\Pi_k$, and suppose that $H$ is frustration-free, so that its ground state satisfies $\Pi_k|\psi_0\rangle=0$ for every $k$. Then

$$
A = \sum_k \sqrt{a_k}\,|k\rangle\otimes\Pi_k \qquad\text{satisfies}\qquad A^\dagger A = \sum_k a_k\Pi_k = H .
$$

The Hermitian block matrix with the off-diagonal blocks $A$ and $A^\dagger$ has the nonzero eigenvalues $\pm\sqrt{\lambda_j}$, where the $\lambda_j$ are the eigenvalues of $H$. A gap $\Delta$ above the ground energy becomes a gap of order $\sqrt{\Delta}$, while the norm changes from about $\sum_ka_k$ to about $\sqrt{\sum_ka_k}$. The gap relative to the norm therefore improves quadratically. This construction is called *spectral gap amplification* [@sommaboixo2013]. Frustration-freeness cannot be dropped in general. In a black-box model, there are sparse stoquastic Hamiltonians whose gap cannot be amplified at all [@sommaboixo2013].

## Sums of squares from a semidefinite program {#sums-of-squares}

For a general Hamiltonian, the shift $\beta$ and the operators $B_j$ are not given, but a semidefinite program can find them. The combination with spectral amplification is known as sum-of-squares spectral amplification (SOSSA). For energy estimation, the query complexity drops from $\Theta(\lambda/\varepsilon)$ with a standard linear combination of unitaries (LCU) to $\Theta(\sqrt{\Delta\lambda}/\varepsilon)$. For the SYK model, this is a speedup by a factor of about $\sqrt{N}$, where $N$ is the system size [@king2025].

Electronic-structure Hamiltonians have compact sum-of-squares representations with a small gap $E_{\text{gap}}$ above the bound $-\beta$. The cost of ground-state energy estimation then depends on $\sqrt{2\Lambda E_{\text{gap}}}$ instead of the normalization factor $\Lambda$ [@low2025].

In both cases, the relevant quantity is the distance between the energies of interest and the lower bound $-\beta$. This distance is different from the spectral gap of $H$. A sum of squares with a bound far below the ground energy gives a large $\Delta$ and little improvement.

## Applications

A larger gap lowers the cost of adiabatic state preparation and of [[eigenstate-filter|eigenstate filtering]]. The same square root is the input of the methods for [[hubbard-stratonovich|Gibbs states]] and for [[low-energy-simulation|low-energy simulation]]. For discretized PDE operators, it comes with the discretization (see [[first-order-factor]]).

## Numerical results

**[@low2025].** *Setup:* Toffoli cost of ground-state energy estimation to chemical accuracy, for active-space models of the FeMo cofactor, of other iron–sulfur clusters and of a ruthenium catalyst for CO₂ fixation. The method combines spectral amplification with a new factorization of the Coulomb integrals that interpolates between double factorization and tensor hypercontraction. The baseline is the state of the art with those factorizations. *Result:* the Toffoli cost is lower by factors between 4 and 195 across the systems studied, with the factor of 4 for the larger FeMo-cofactor active space.

=== first-order-factor
title: Spectral amplification for PDE operators
summary: For operators of the form $K=D^\top D$, such as a Laplacian, a block encoding of $D$ gives a much lower degree than a block encoding of $K$.
gain: Many discretized PDE operators have the form $K=D^\top D$, where $D$ is a discrete first derivative. With a block encoding of $D$ instead of $K$, the degree for an implicit Euler step grows like $\sqrt{\tau}$ instead of $\tau$, where $\tau=\Delta t\|K\|$ measures the stiffness.
condition: We need a block encoding of $D$ whose normalization factor is close to $\sqrt{\|K\|}$. This holds for difference Laplacians. For finite element stiffness matrices, the normalization factor is larger than $\sqrt{\|K\|}$ by a factor that depends on how the block encoding is built.
access: a block encoding of the factor $D$
changes: the degree
kind: quadratic: $\tau\to\sqrt{\tau}$
keywords: finite element stiffness matrix strain gradient operator first-order factor laplacian incidence matrix implicit euler crank nicolson heat equation diffusion time marching pde least squares bernstein szego square root
related: sum-of-squares-amplification, endpoint-principle, hubbard-stratonovich, linear-systems-near-identity, powers-and-exponentials
---
Many operators in physics and engineering are squares of simpler ones. The Laplacian is the divergence of a gradient, and the stiffness matrix of an elastic body is built from strains, which are first derivatives of the displacement. We can block-encode either the full operator or its first-derivative factor.

With the factor, the polynomial acts on the square roots of the eigenvalues. This is spectral amplification, and the discretization already contains the square root. For a stiff diffusion step, the degree then grows with the square root of the stiffness.

***

I worked out this scheme for the guide, and I computed the numbers on this page. It applies [[sum-of-squares-amplification|spectral amplification]] to operators from discretized partial differential equations.

## Setting

Let $K=D^\top D$, where $D$ maps the unknowns to gradients, strains or residuals. Examples are

- the difference Laplacian, where $D$ is the forward-difference operator or, equivalently, the incidence matrix of the grid;
- the finite element stiffness matrix $K=\sum_eB_e^\top C_eB_e$, where $D$ stacks the blocks $C_e^{1/2}B_e$;
- the least-squares operator $M^\dagger M$ with $D=M$.

QSVT on a block encoding of $D/\|D\|$ with an even polynomial $Q$ gives $Q(\sigma)$ on the singular values $\sigma=\sqrt{x}$, where $x$ is an eigenvalue of $K/\|K\|$. As a function of $x$, the polynomial has to be bounded only on $[0,1]$, and $x=0$ is an endpoint of this interval. With a block encoding of $K$, the polynomial has to be bounded on all of $[-1,1]$, and $x=0$ lies in the middle. The improvement comes from this difference (see [[sum-of-squares-amplification#roots-and-edges|the relation between square roots and endpoints]]).

## Example: implicit Euler

The step $u_{n+1}=(I+\Delta tK)^{-1}u_n$ requires the function $1/(1+\tau x)$ with $\tau=\Delta t\|K\|$. I multiply it by 0.9 to stay below 1.

- **Block encoding of $K$.** The point $x=0$ lies in the middle of $[-1,1]$, and the pole at $x=-1/\tau$ is very close to it. The Bernstein–Szegő inequality $|P'(x)|\sqrt{1-x^2}\le d\sqrt{1-P(x)^2}$ holds for $|P|\le1$ [@markovsurvey2021]. On $[0,0.1/\tau]$ the target falls from 0.9 to 0.82, so somewhere in this interval $|P'|\ge0.8\,\tau$ while $P\ge0.82$. A degree of at least about $1.4\,\tau$ is therefore necessary.
- **Block encoding of $D$.** The target becomes the even function $0.9/(1+\tau\sigma^2)$ with poles at $\pm i/\sqrt{\tau}$. By the Bernstein-ellipse argument (see [[endpoint-principle]]), the degree is about $\sqrt{\tau}\,\log(1/\varepsilon)$.

The same reduction holds for a Crank–Nicolson step, $(1-\tau\sigma^2/2)/(1+\tau\sigma^2/2)$, and for the semigroup $e^{-\tau\sigma^2}$ (my own analysis).

## Related work

In the general method, the square root comes from a semidefinite program [@king2025]. Here it comes from the discretization. Factorizations of discretized Laplacians into incidence matrices are also used to simulate the wave equation. They turn it into a Schrödinger equation with a Hamiltonian in block form [@costa2019].

## Limitations

- **Normalization factor.** For element-wise finite element factors, $\|D\|=\sqrt{\|K\|}$ holds exactly, but the normalization factor of the block encoding is larger than $\|D\|$. A large excess reduces the improvement.
- **Success amplitude.** Each step succeeds with the amplitude $\|(I+\Delta tK)^{-1}u\|/\|u\|$. The known problem of repeated time steps with postselection therefore remains.
- **Static systems.** For $Ku=f$, the degree drops from about $\kappa(K)$ to about $\sqrt{\kappa(K)}$, but the success amplitude can still be as small as $1/\kappa(K)$. With plain amplitude amplification, the cost improves from about $\kappa^2$ to $\kappa^{3/2}$, while the optimal linear-system solvers need only about $\kappa$ (my own analysis).

## Numerical results

**Setup.** One implicit Euler step with the factor 0.9 and a maximum error of at most $10^{-4}$, for $\tau=\Delta t\|K\|$ between 1 and $10^4$.

- *Block encoding of $D$:* the even target $0.9/(1+\tau\sigma^2)$ on $[-1,1]$. The degree is the smallest even truncation degree of an 8192-point Chebyshev interpolant whose error at 40,001 equispaced points of $[-1,1]$ is at most $10^{-4}$.
- *Block encoding of $K$:* the target $0.9/(1+\tau x)$ on $[0,1]$. A linear program fits the target at $\max(4d,400)$ Chebyshev points of $[0,1]$ and at both endpoints. The bound $|P|\le1$ on $[-1,1]$ is guaranteed by a constraint at $10d$ Chebyshev nodes with the margin of [[certified-boundedness|the Ehlich–Zeller inequality]]. The degree is the smallest one whose error at 40,001 equispaced points of $[0,1]$ is at most $10^{-4}$. I ran these linear programs up to $\tau=20$.

**Result.** Smallest degrees with a block encoding of $K$ or of $D$, and the lower bound for $K$:

| $\tau=\Delta t\|K\|$ | 1 | 2 | 5 | 10 | 20 | 100 | 1000 | $10^4$ |
|---|---|---|---|---|---|---|---|---|
| $K$, computed | 16 | 33 | 79 | 159 | 317 | – | – | – |
| $K$, lower bound $1.4\,\tau$ | 1.4 | 2.8 | 7 | 14 | 28 | 140 | 1400 | 14,000 |
| $D$, computed | 10 | 14 | 20 | 30 | 40 | 92 | 288 | 910 |

At $\tau=10^4$, the block encoding of $D$ needs degree 910, and the block encoding of $K$ needs at least about 14,000. For $\tau\ge100$, the degrees with $D$ lie within about 2% of $\sqrt{\tau}\,\ln(10^4)\approx9.2\sqrt{\tau}$, as the Bernstein-ellipse argument predicts. The computed degrees with $K$ lie between $15.8\,\tau$ and $16.5\,\tau$, so the lower bound is far from tight.

::fig first-order-factor | Left: the target in the eigenvalue $x$ of $K/\|K\|$ for $\tau=100$, with the pole at $x=-1/\tau$ next to the spectrum. In the grey region the polynomial only has to be bounded. Middle: the same step in the singular value $\sigma$ of $D/\|D\|$, a smooth even function. Right: the smallest degree for an error of $10^{-4}$ for both block encodings.

=== low-energy-simulation
title: Hamiltonian simulation of low-energy states
navtitle: Low-energy Hamiltonian simulation
summary: For states of low energy, the cost of the simulation is no longer proportional to the full energy range of the Hamiltonian.
gain: Suppose that all energies of the state lie within $\Delta$ of the lower end of the spectrum. The query complexity for a time $t$ then drops from order $t\lambda$ to order $t\sqrt{\lambda\Delta}$, plus a term that depends on the precision.
condition: The Hamiltonian must be a sum of squares whose lower bound is close to the low energies, or the low energies must lie near $x=-1$ in its block encoding.
access: a block encoding of a square root of $H$, or a block encoding of $H$ with the low energies near $x=-1$
changes: the degree
kind: quadratic in $\lambda$: $t\lambda\to t\sqrt{\lambda\Delta}$
keywords: zlokapa somma low energy hamiltonian simulation sum of squares square root angle time evolution window chuang free region chirp gap-amplifiable low-energy subspace
related: energy-window-polynomials, sum-of-squares-amplification, endpoint-principle, uniform-spectral-amplification, jacobi-anger, free-regions, convex-optimization, polynomials-of-a-unitary
---
The cost of Hamiltonian simulation is usually proportional to the full energy range of the Hamiltonian. The energies of many states of interest, such as states near the ground state, lie in a small part of this range.

For such states, the polynomial has to be accurate only at low energies. If these energies lie near an endpoint of $[-1,1]$, or if a square root of the Hamiltonian is available, the cost is much lower. It is then proportional to the geometric mean of the full range and the range of energies in the state.

***

Let $H=\sum_l\lambda_l A_l^\dagger A_l$, and let $H'=(H-EI)/\lambda$ have its spectrum in $[-1,1]$, where $E$ is an energy shift and $\lambda>0$ the normalization factor. Suppose that the initial state lies in the eigenspaces with $H'\in[-1,-1+\Delta/\lambda]$. The algorithm uses an operator $H_{\text{SGA}}$ whose square contains $H$ as a block. For any $\Delta\le\Gamma\le\lambda$, the query complexity is

$$
O\!\left(t\sqrt{\lambda\Gamma}+\sqrt{\lambda/\Gamma}\,\log(1/\varepsilon)\right),
$$

compared with $O(t\lambda+\log(1/\varepsilon))$ for standard QSP [@zlokapa2024]. In the singular value $x$ of this square root, the evolution is a function of $t\lambda x^2$. The polynomial has to approximate $\cos(t\lambda x^2)$ and $\sin(t\lambda x^2)$ only on $|x|\le\sqrt{\Gamma/\lambda}$.

Related results exist for other access models. Frustration-free Hamiltonians can be fast-forwarded polynomially for low-energy states, with spectral gap amplification as the tool [@gu2021]. If the low energies already lie near $x=-1$, [[uniform-spectral-amplification]] followed by the Jacobi–Anger expansion gives a similar cost.

## Square root of a given block encoding

Any block encoding $T$ of $H'$ gives the operator

$$
A = \tfrac12\,(T^\dagger+I)\,\Pi \qquad\text{with}\qquad 2\lambda A^\dagger A = H+(\lambda-E)I ,
$$

so every Hamiltonian has a sum-of-squares form of this kind [@zlokapa2024]. On an eigenvector with $H'=x$, the singular value of $A$ is $\sqrt{(1+x)/2}$, which is small precisely near the lower end $x=-1$.

::fig low-energy-simulation | The singular value $\sqrt{(1+x)/2}$ of $A$ against the eigenvalue $x$ of $H'$. The narrow interval $[-1,-0.98]$ at the lower end becomes the interval $[0,0.1]$, which is five times wider.

> **My own analysis.** With $\sigma^2=(1+x)/2$, this is the identity from the page on [[sum-of-squares-amplification#roots-and-edges|spectral amplification]]. An even polynomial in $\sigma$ is a polynomial in $x$ under the same bound as before, so this square root gives no more than the [[endpoint-principle|resolution near the endpoints]]. A further improvement requires a sum of squares with a lower bound that is closer to the ground energy than $x=-1$.

For low energies near $x=-1$, a single polynomial of $H'$ reaches the same saving in the cases that I computed (see [[energy-window-polynomials]]).

=== energy-window-polynomials
title: A single polynomial for low-energy simulation
navtitle: A single low-energy polynomial
summary: A single polynomial for Hamiltonian simulation that is accurate only at the energies of the state and therefore has a low degree.
gain: For a state with energies in $[-1,-1+\gamma]$, a polynomial for $e^{-i\tau x}$ has to be accurate only on this interval. For long times, its degree grows like $\tau\sqrt{2\gamma}$ instead of $\tau$, plus a part that depends on the precision.
condition: The ground energy must lie near $x=-1$ in the block encoding, and an upper bound on the energies of the state must be known. A weight $w$ of the state outside the interval adds at most about $2\sqrt{w}$ to the error.
access: a block encoding of $H$ with the low energies near $x=-1$
changes: the degree
kind: a factor of $\sqrt{2\gamma}$: $\tau\to\tau\sqrt{2\gamma}$
keywords: low energy window time evolution chirp linear program free region tight block encoding generalized qsp walk operator complementary polynomial rotations leakage lower bound bernstein inequality
related: low-energy-simulation, uniform-spectral-amplification, free-regions, certified-boundedness, endpoint-principle, polynomials-of-a-unitary
---
The standard polynomials for Hamiltonian simulation are accurate on the whole spectrum. If the state contains only low energies, this accuracy is not necessary. The polynomial has to be accurate on a small interval of low energies, and elsewhere it only has to stay bounded by 1.

This interval lies at an endpoint of $[-1,1]$, where polynomials have their best resolution. The degree therefore grows only with the square root of the width of the interval. A linear program finds the polynomial.

***

I worked out this scheme for the guide, and I computed the numbers on this page. Algorithms that combine several steps already reach the same saving for low-energy states [@lowchuang2017usa; @zlokapa2024]. The scheme here uses one polynomial of the Hamiltonian.

Let $H'=(H-E)/\lambda$ have its spectrum in $[-1,1]$, and let the energies of the state lie in the interval $W=[-1,-1+\gamma]$. For the evolution $e^{-i\tau H'}$ with $\tau=\lambda t$, it suffices that

$$
|P(x)-e^{-i\tau x}|\le\varepsilon\quad(x\in W),\qquad |P(x)|\le1\quad(x\in[-1,1]) .
$$

This is a [[free-regions|constrained minimax problem]] with the fitting set $W$. A linear program solves it, and the inequality of Ehlich and Zeller guarantees the bound between the grid points (see [[certified-boundedness]]).

## Degree for long times

In the angle $\varphi=\arccos(-x)$, the interval $W$ becomes $0\le\varphi\le\varphi_{\max}$ with $1-\cos\varphi_{\max}=\gamma$, so that $\varphi_{\max}\approx\sqrt{2\gamma}$. The target is $e^{i\tau}e^{-i\tau(1-\cos\varphi)}$. Its local frequency $\tau\sin\varphi$ grows from 0 to about $\tau\sqrt{2\gamma}$, and the degree has to match the largest frequency.

A lower bound follows from the Bernstein inequality. Take a target of amplitude $A$, such as $A\cos(\tau(x+1))$. Near the end of the interval, it changes from $+A$ to $-A$ within an angle $\ell\approx\pi/(\tau\sin\varphi)$. A polynomial within $\varepsilon$ of the target has to change by at least $2(A-\varepsilon)$ over the same angle. A trigonometric polynomial of degree $d$ with $|p|\le1$ has a slope of at most $d$, so

$$
d\ \ge\ \frac{2(A-\varepsilon)}{\ell}\ \approx\ \frac{2}{\pi}\,(A-\varepsilon)\,\tau\sqrt{2\gamma}
$$

as soon as the interval contains a few oscillations. In the middle of the spectrum, the same argument gives a degree of order $\tau$, because $\sin\varphi\approx1$ there.

## Two regimes

The published algorithms have the same scaling. With [[uniform-spectral-amplification]] and the Jacobi–Anger expansion, the cost is $O(\tau\sqrt{\gamma}\log^{3/2}(\tau/\varepsilon)+\gamma^{-1/2}\log^{5/2}(\tau/\varepsilon))$ queries [@lowchuang2017usa]. For a sum of squares, it is $O(\tau\sqrt{\gamma}+\gamma^{-1/2}\log(1/\varepsilon))$, where $\lambda$ is the normalization factor of that sum [@zlokapa2024]. Both bounds have one term that grows with the time and one term that depends on the precision.

A polynomial that is accurate on a wider interval is also accurate on $W$. For a narrow interval, we can therefore minimize $\tau\sqrt{\gamma'}+\log(1/\varepsilon)/\sqrt{\gamma'}$ over $\gamma'\ge\gamma$. The minimum lies at $\gamma'=\log(1/\varepsilon)/\tau$ if $\gamma$ is smaller than this value. There are thus two regimes.

- **Long times or wide intervals,** $\tau\gamma\gg\log(1/\varepsilon)$. The degree is $\tau\sqrt{2\gamma}$ plus a part that grows with the precision.
- **Short times or narrow intervals,** $\tau\gamma\lesssim\log(1/\varepsilon)$. The degree is at most of order $\sqrt{\tau\log(1/\varepsilon)}$. It depends little on $\gamma$, as long as the target still varies by much more than $\varepsilon$ on $W$.

## From the polynomial to a circuit

The target is complex and has no definite parity. One option is [[gqsp|generalized QSP]] on the qubitized walk operator $\mathcal W$ of $H'$, which has the eigenvalues $e^{\pm i\theta}$ with $x=\cos\theta$. Write $P(\cos\theta)=\sum_{k=0}^{d}c_k\cos k\theta$ with complex $c_k$. Then

$$
F(z)=z^{d}\,P\!\Big(\frac{z+z^{-1}}{2}\Big)=c_0z^{d}+\frac12\sum_{k=1}^{d}c_k\,\big(z^{d+k}+z^{d-k}\big)
$$

is a polynomial of degree $2d$ with $|F(e^{i\theta})|=|P(\cos\theta)|\le1$. Generalized QSP implements $F(\mathcal W)$ with $2d$ controlled applications of $\mathcal W$ and $2d+1$ rotations of one ancilla qubit. Then $d$ applications of $\mathcal W^\dagger$ without control remove the factor $\mathcal W^{d}$, so the total is $3d$ walk steps. Circuits that step forward or backward under control need fewer controlled steps [@berry2024gqsp].

The rotations follow from a complementary polynomial $G$ with $|F|^2+|G|^2=1$ on the unit circle (see [[complementary-polynomials]]). I use the bound $|P|\le0.98$ instead of 1, because $1-|F|^2$ then stays away from zero and the computation is stable (see [[margins-and-symmetry]]).

## Practical notes

- **Leakage.** Outside $W$, $|P-e^{-i\tau x}|$ can be as large as 2. If the state has the weight $w$ outside $W$, this adds at most about $2\sqrt{w}$ to the error. The weight is constant in time, because $H'$ commutes with the evolution.
- **Knowledge of the interval.** An upper bound on the energies of the state is necessary. It can come from the preparation of the state or from an energy filter at the start.

## Numerical results

**Setup: degrees for the real part.** Target $0.9\cos(\tau(x+1))$, the real part of $0.9\,e^{-i\tau(x+1)}$, for $\tau\in\{100,200,400\}$ and interval widths $\gamma\in\{0.005,0.01,0.02,0.04,0.08\}$, with no parity condition. For each pair, a linear program fits the target at 300 Chebyshev points of $W=[-1,-1+\gamma]$. The bound $|P|\le1$ is guaranteed by a constraint at $12d$ Chebyshev nodes with the Ehlich–Zeller margin. A binary search finds the smallest degree whose error, evaluated at 4000 equispaced points of $W$, is at most $10^{-4}$. For comparison, the degree for the full interval is the smallest truncation degree of a 4096-point Chebyshev interpolant of the target whose error at 20,001 equispaced points of $[-1,1]$ is at most $10^{-4}$.

**Result.** Smallest degree for an error of at most $10^{-4}$:

| $\tau$ | $\gamma=0.005$ | $0.01$ | $0.02$ | $0.04$ | $0.08$ | full interval |
|---|---|---|---|---|---|---|
| 100 | 27 | 33 | 35 | 46 | 57 | 117 |
| 200 | 47 | 49 | 66 | 81 | 101 | 221 |
| 400 | 70 | 93 | 115 | 148 | 192 | 427 |

For example, at $\tau=400$ and $\gamma=0.02$ the low-energy polynomial has degree 115, and the polynomial for the full interval has degree 427. In the six entries with $\tau\gamma\ge8$, the degree exceeds $\tau\sqrt{2\gamma}$ by 17 to 35. In the six entries with $\tau\gamma\le2$, the degrees 27 to 35, 47 to 49 and 70 are close to $\sqrt{\tau\ln10^4}$, which is 30, 43 and 61 for the three values of $\tau$.

::fig energy-window-polynomials | Left: the polynomial for $\tau=200$ and $\gamma=0.02$, of degree 66, follows $0.9\cos(200(x+1))$ on the interval $[-1,-0.98]$ and stays bounded elsewhere. Right: the smallest degree against $\gamma$ for the three values of $\tau$. The dotted lines are $\tau\sqrt{2\gamma}$, and the triangles mark the degree for the full interval.

**Setup: the dependence on the error.** The same design and the same search, for errors from $10^{-2}$ to $10^{-6}$, in two cases with small $\tau\gamma$ (1 and 2) and two with large $\tau\gamma$ (16).

**Result.** Smallest degree for an error of at most $\varepsilon$:

| $\tau$, $\gamma$ ($\tau\gamma$) | $\varepsilon=10^{-2}$ | $10^{-3}$ | $10^{-4}$ | $10^{-5}$ | $10^{-6}$ | $\tau\sqrt{2\gamma}$ |
|---|---|---|---|---|---|---|
| 200, 0.005 (1) | 27 | 38 | 47 | 48 | 54 | 20 |
| 400, 0.005 (2) | 54 | 61 | 70 | 82 | 92 | 40 |
| 200, 0.08 (16) | 86 | 96 | 101 | 110 | 117 | 80 |
| 400, 0.04 (16) | 122 | 137 | 148 | 156 | 167 | 113 |
| $\sqrt{\tau\ln(1/\varepsilon)}$ for $\tau=200$ | 30 | 37 | 43 | 48 | 53 | |
| $\sqrt{\tau\ln(1/\varepsilon)}$ for $\tau=400$ | 43 | 53 | 61 | 68 | 74 | |

The four cases agree with the two regimes. For $\tau\gamma=1$, the degree stays within 11 percent of $\sqrt{\tau\ln(1/\varepsilon)}$ at all five errors, and for $\tau\gamma=2$ it is 15 to 26 percent above it. For $\tau\gamma=16$, the degree is $\tau\sqrt{2\gamma}$ plus an excess that grows by 5 to 15 for each factor of 10 in the error.

::fig energy-window-error | Left: the degree against the error for the four cases. The dotted lines are $\tau\sqrt{2\gamma}$. Right: the same degrees divided by $\sqrt{\tau\ln(1/\varepsilon)}$. The case $\tau\gamma=1$ stays close to 1.

**Setup: from the target to the circuit.** The complex target $0.9\,e^{-i\tau(x+1)}$ for $\tau=200$ and $\gamma=0.02$. A linear program fits it at 300 Chebyshev points of $W$. The conditions $|P-f|\le t$ and $|P|\le0.98$ are imposed through a regular 16-gon inside each disk. For the second condition, I use $12d$ Chebyshev nodes with the Ehlich–Zeller margin, which also covers complex polynomials. A binary search finds the smallest degree with an error of at most $10^{-4}$ at 4000 points of $W$. The complementary polynomial comes from the Fourier coefficients of $\tfrac12\log(1-|F|^2)$ on $2^{16}$ points of the circle, because on the circle this function is $\log|G|$. The rotations are then determined one at a time, starting with the outermost one. In each step, the coefficient vectors of the highest and of the lowest power of $z$ in the pair $(F,G)$ are orthogonal and fix the rotation, and its removal lowers the degree by one. All computations are in double precision. The circuit is multiplied out at 4001 points of the circle and, for both eigenvalues of the walk operator, at 2001 points of $W$. The script is `scripts/qsp/window_chain.py`.

**Result.** The polynomial for the complex target has degree 67, one more than the polynomial for the real part alone. Its error on $W$ is $8.0\cdot10^{-5}$, and its maximum on $[-1,1]$ is 0.9795. The circuit has 135 rotations and reproduces $F$ on the circle to $8.8\cdot10^{-15}$, so the only relevant error is the approximation error of the polynomial. (The coefficients of $G$ beyond degree 134 are below $2.3\cdot10^{-15}$, and $|F|^2+|G|^2$ differs from 1 by at most $2.1\cdot10^{-14}$.) For a state with energies in $W$, the success probability is at least 0.81. The circuit takes 134 controlled and 67 uncontrolled walk steps. By the same count, a polynomial for the full interval, of degree 221, takes 442 and 221.

::fig energy-window-chain | Left: the real part, the imaginary part and the modulus of the polynomial of degree 67 near the lower endpoint. The interval $[-1,-0.98]$ is shaded. Right: the rotation angles $\theta_j$ of the 135 rotations of the circuit.

=== hubbard-stratonovich
title: Gibbs state preparation with the Hubbard–Stratonovich transformation
navtitle: Gibbs states via Hubbard–Stratonovich
summary: The operator $e^{-\beta H/2}$ is written as a Gaussian average of time evolutions, and the longest one takes a time of only about $\sqrt{\beta}$.
gain: With a Hermitian square root $K$ of $H$, the operator $e^{-\beta H/2}$ becomes a Gaussian average of time evolutions under $K$. The longest evolution time is $O(\sqrt{\beta\log(1/\varepsilon)})$, a quadratic improvement in $\beta$.
condition: We need a Hermitian operator whose square acts as $H$ on the relevant subspace. It can come from spectral gap amplification or from a factorization $L=D^\top D$ of a discretized operator.
access: time evolution under a square root of $H$
changes: the degree (the longest evolution time)
kind: quadratic: $\beta\to\sqrt{\beta}$
keywords: chowdhury somma gibbs sampling thermal state imaginary time gaussian average hubbard stratonovich identity transformation
related: spectral-gap-amplification, powers-and-exponentials, lchs-kernels, first-order-factor
---
To prepare a thermal state, we apply the operator $e^{-\beta H/2}$, and the cost usually grows linearly with the inverse temperature $\beta$. With the Hubbard–Stratonovich transformation from statistical physics, this operator becomes an average of ordinary time evolutions with Gaussian weights.

These evolutions are generated by a square root of the Hamiltonian. The longest one takes a time of only about $\sqrt{\beta}$.

***

For a Hermitian operator $K$ with $K^2=H$ on the relevant subspace, the Gaussian integral gives

$$
e^{-\beta H/2} = \frac{1}{\sqrt{2\pi}}\int_{-\infty}^{\infty} e^{-y^2/2}\,e^{-iy\sqrt{\beta}\,K}\,dy .
$$

Because of the Gaussian weight, the values $|y|\le\sqrt{2\log(1/\varepsilon)}$ suffice, so the longest evolution time is $O(\sqrt{\beta\log(1/\varepsilon)})$. The average can be implemented as a linear combination of unitaries over a grid of $y$ values, or with QSP on $K$. Compared with methods whose cost grows linearly in $\beta$, this is a quadratic improvement [@chowdhury2017].

For the heat semigroup $e^{-tL}$ of a discretized PDE with $L=D^\top D$, the factor $D$ is the square root (see [[first-order-factor]]).

> **My own analysis.** If the lower end of the spectrum lies at $x=-1$, a polynomial for $e^{-\beta\lambda(x+1)/2}$ also needs only a degree of order $\sqrt{\beta\lambda}$. The reason is that the function is steep only at the endpoint (see [[powers-and-exponentials]]). The Hubbard–Stratonovich transformation has the advantage that it needs only plain time evolutions and no polynomial of high degree.

=== smaller-normalization
title: Smaller normalization factors with symmetry shifts (BLISS)
navtitle: Symmetry shifts (BLISS)
summary: A symmetry shift lowers the 1-norm of the Hamiltonian, and with it the degree of almost every polynomial.
gain: Most degrees grow linearly with the normalization factor $\lambda$ of the block encoding. The block-invariant symmetry shift (BLISS) lowers $\lambda$ by subtracting an operator that vanishes on the symmetry sector of interest.
condition: The states of interest must lie in a known symmetry sector, for example in the space with a fixed number of electrons. The shift changes the LCU decomposition of $H$ and has to be applied before the block encoding is built.
access: the description of $H$ as a linear combination of unitaries
changes: every degree that grows with $\lambda$
kind: a constant factor, about 2 in the reported cases
keywords: bliss loaiza izmaylov block invariant symmetry shift lcu one norm 1-norm normalization lambda smaller normalization
related: uniform-spectral-amplification, sum-of-squares-amplification, endpoint-principle, open-directions
---
A block encoding contains the Hamiltonian divided by its normalization factor $\lambda$. If $\lambda$ is larger than necessary, all energy differences are smaller than necessary, and every polynomial needs a higher degree.

Symmetry gives one way to lower $\lambda$. If the number of electrons is fixed, we can subtract any operator that is zero for this number of electrons. The energies of interest stay the same, but the coefficients of the Hamiltonian can become much smaller.

***

Many degrees are proportional to $\lambda$. Time evolution needs a degree of order $\lambda t$, energy estimation of order $\lambda/\varepsilon$, and an eigenstate filter of order $\lambda/\Delta$. For an LCU block encoding, $\lambda$ is the 1-norm of the coefficients.

## Block-invariant symmetry shift (BLISS)

BLISS replaces $H$ by $H-K$, where $K$ vanishes on the target symmetry sector. An example is $\hat N-N_e$ multiplied by suitable operators, where $\hat N$ is the number operator and $N_e$ the number of electrons [@loaiza2023]. On the sector, $H-K$ and $H$ have the same spectrum, but the LCU decomposition of $H-K$ can have a much smaller 1-norm. An optimization determines $K$.

The same construction works for other conserved quantities (see [[open-directions]]). Better factorizations of the Hamiltonian, which are common in electronic structure, also lower the 1-norm. [[sum-of-squares-amplification|Spectral amplification]] goes further and replaces the Hamiltonian by a square root.

## Operations on a given block encoding

Once the block encoding is built, there is no net gain for Hamiltonian simulation. A uniform rescaling lowers the normalization factor from $\alpha$ to about $2\Lambda$ at a cost of $O((\alpha/\Lambda)\log(1/\varepsilon))$ queries, which is as much as it saves later [@lowchuang2017usa]. A shift by a multiple of the identity, $(A-cI)/(\alpha+|c|)$, even raises the degree (see [[endpoint-principle#shift|the argument about shifts]]). A useful reduction has to change the description of $H$, as BLISS does.

## Numerical results

**[@loaiza2023].** *Setup:* the molecules H₂, LiH, BeH₂, H₂O and NH₃ in the minimal STO-3G basis, with the number of electrons as the symmetry, and six LCU decompositions: Pauli products, their orbital-optimized version, anticommuting groupings with and without orbital optimization, double factorization, and a greedy Cartan sub-algebra decomposition. *Result:* the abstract reports a reduction of the 1-norm by a factor of 2 for several of the decompositions. For double factorization and the orbital-optimized anticommuting grouping, the text gives an average improvement of 49% over the unshifted versions. The spectral range shrinks on average by 42%, which is about a factor of 1.7.
