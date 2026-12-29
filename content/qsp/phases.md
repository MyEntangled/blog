=== margins-and-symmetry
title: Polynomials with easily computed phase factors
navtitle: Easily computed phase factors
summary: A scale slightly below 1, symmetric phase factors and a smooth target make the classical computation reliable.
gain: The phase factors are easy to compute if the polynomial stays clearly below 1 in absolute value, if the phase factors are symmetric, and if the Chebyshev coefficients decay quickly. Modern algorithms then find them in a time that is nearly linear in the degree.
condition: The target function should be smooth and scaled slightly below 1. The scaling lowers the success amplitude a little. Sharp features remain harder.
access: none (a classical step)
changes: the classical cost of the phase factors
kind: an easier classical computation
keywords: wang dong lin energy landscape strongly convex ni ying fixed point iteration newton method robust margin infinite quantum signal processing szego nonlinear fourier transform alexis mnatsakanyan thiele sarkar symmetric qsp fully coherent
related: real-part, phase-algorithms, convex-optimization, chebyshev-truncation, smooth-steps
---
A polynomial can be used only if its phase factors can be computed. This is a numerical problem, and it becomes unstable if the absolute value of the polynomial comes very close to 1.

Three choices make the computation reliable. The polynomial is scaled slightly below 1, the phase factors are symmetric, and the target function is smooth. For a smooth target, the phase factors also converge to a limit as the degree grows. The modern algorithms use a nonlinear version of the Fourier transform, for which there is a fast algorithm similar to the FFT.

***

## Scaling and symmetry

- **Optimization.** With symmetric phase factors, $\phi_j=\phi_{d-j}$, the cost function of the search is strongly convex near a fixed starting point if $\|f\|_\infty=O(1/d)$ [@wangdonglin2022]. In practice, the optimization also works for much larger $\|f\|_\infty$, which this result does not explain.
- **Fixed-point iteration.** If the 1-norm of the Chebyshev coefficients of $f$ is below $0.861$, a fast fixed-point iteration needs $O(d\log^2d\,\log(1/\varepsilon))$ operations [@niying2024].
- **Newton's method.** In extensive numerical tests, a Newton method converges rapidly in all parameter regimes, including those with an ill-conditioned Jacobian [@dong2024robust]. There is no proof of this robustness.

The computation becomes harder as $\|f\|_\infty$ approaches 1, which is called the fully coherent regime.

## Smooth targets and infinite QSP {#smooth-targets}

For smooth targets, the phase factors have a well-defined limit as the degree grows, and the smoothness of the target determines how fast they decay [@dong2024infinite]. This theory, called infinite QSP, extends to all Szegő functions [@alexis2024].

The computation of phase factors is an inverse nonlinear Fourier transform [@lin2025icm]. The inverse nonlinear FFT needs $O(d\log^2d)$ operations [@ni2025].

## Consequences for the design

All three properties can be taken into account when the polynomial is designed. The bound can be set slightly below 1 in the [[convex-optimization]], and damping or a smooth step makes the coefficients decay faster (see [[chebyshev-truncation]] and [[smooth-steps]]). The success amplitude becomes slightly smaller, but a polynomial without computable phase factors cannot be used at all.

=== phase-algorithms
title: Algorithms for phase factors
summary: The algorithms that compute phase factors, and the polynomials for which this is still difficult.
gain: For most polynomials in practice, the phase factors can be computed routinely in double precision. In generalized QSP, they follow directly from a complementary polynomial, and for some polynomials they are known in closed form.
condition: For very sharp steps and for $1/x$ with a large condition number, double precision may not be sufficient, because it cannot represent some coefficients of the usual expansions accurately. The remedy is a smoother target. A different algorithm does not remove the problem.
access: none (a classical step)
changes: the classical cost of the phase factors
kind: an easier classical computation
keywords: haah chao ding gilyen huang szegedy halving capitalization dong meng whaley lin optimization ying prony skelton hard cases closed form chebyshev fixed point berntson sunderhauf complementary polynomial contour integral yamamoto yoshioka alase angle finding phase angles fejer riesz
related: margins-and-symmetry, polynomials-of-a-unitary, fixed-point-amplification, composing-polynomials
---
The computation of phase factors was once a serious obstacle for QSP. Today, several algorithms compute thousands of them on an ordinary computer.

In generalized QSP, the main step is to find a complementary polynomial. The target polynomial and this second polynomial together form a unitary, and the rotation angles follow directly from the pair. A few polynomials remain difficult, especially very sharp steps and the inverse function for ill-conditioned matrices.

***

## Algorithms for standard QSP

- **Product decomposition** runs in time $O(n^3\operatorname{polylog}(n/\varepsilon))$ for degree $n$ on a random-access machine [@haah2019].
- **Halving and capitalization** are two techniques that make the decomposition stable in double precision [@chao2020].
- **Optimization** finds symmetric phase factors by minimizing a cost function [@dong2021].
- **Prony's method** replaces the root finding in the decomposition [@ying2022].
- **Fixed-point, Newton and nonlinear-FFT methods** are described on the page [[margins-and-symmetry]].

## Complementary polynomials {#complementary-polynomials}

In [[gqsp|generalized QSP]], the rotations follow directly once a complementary polynomial $Q$ with $|P|^2+|Q|^2=1$ on the unit circle is known. A contour integral gives a canonical $Q$ with explicit error guarantees [@berntson2025comp]. A version of Prony's method gives both $Q$ and the angles [@yamamoto2024].

With these methods, we can choose $P$ only for its approximation properties. A bound slightly below 1 still helps, because $|Q|^2=1-|P|^2$ has zeros wherever $|P|=1$. The page [[energy-window-polynomials]] contains a complete example.

It is also possible to avoid phase factors. If the target function is given by a block encoding of a diagonal operator that stores its values, no angles have to be computed [@alase2025]. This requires a different access model.

## Hard cases

In some parameter regimes, the coefficients of the usual expansions of the rectangle function and of the inverse function cannot be represented accurately in double precision. Every known method then needs arbitrary-precision arithmetic [@skelton2024]. The problem lies in the expansion, so a better algorithm for the phase factors cannot solve it. A different polynomial for the same task can, for example one for a smoother target that is scaled slightly below 1.

## Phase factors in closed form

- **Chebyshev polynomials:** in the $W_x$ convention, all phase factors equal to zero give $T_d(x)$.
- **Fixed-point amplitude amplification** [@yoder2014] (see [[fixed-point-amplification]]).
- **Recursive QSVT** for the sign function [@mizuta2024] (see [[recursive-qsvt]]).

## Numerical results

**[@chao2020].** *Setup:* halving and capitalization in double-precision arithmetic, for polynomials from applications such as Hamiltonian simulation. *Result:* more than 3000 angles computed within 5 minutes.

**[@dong2021].** *Setup:* optimization with symmetric phase factors, for polynomials from Hamiltonian simulation, eigenvalue filtering and the quantum linear system problem. *Result:* degrees above 10,000 with errors below $10^{-12}$.

**[@yamamoto2024].** *Setup:* angles of generalized QSP from the Prony-based computation of the complementary polynomial, for polynomials from Hamiltonian simulation. *Result:* a precision of $10^{-13}$ for degrees up to several hundred, within a second.
