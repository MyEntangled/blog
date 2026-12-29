=== open-directions
title: Open directions
summary: Seven tools that satisfy the constraints of QSP but have hardly been studied for it.
keywords: open directions jackson kernel positive aaa rational several bands potential theory green function weighted error spectral measure composite minimax symmetry casimir bliss irrep sector representation tools rarely used
related: chebyshev-truncation, rational-and-exponential-sums, free-regions, known-eigenvalues, semantic-embedding, smaller-normalization, qet-u
---
Only a part of classical approximation theory is used in QSP, and symmetry is rarely used in the design of polynomials. This page lists seven tools that satisfy the constraints of QSP and could be useful.

None of them is an established QSP technique, and each needs its own analysis of the cost. The two suggestions about symmetry are my own, and I have not tested them numerically.

***

## Positive kernels for the bound $|P|\le1$

With Jackson damping, a target with values in $[-1,1]$ stays in $[-1,1]$ without rescaling (see [[chebyshev-truncation]]), but the transition becomes wider. A systematic comparison with truncations that are rescaled, in degree and in success amplitude, is missing.

## Rational approximation with the AAA algorithm

The AAA algorithm and its AAA–Lawson variant compute near-best rational approximations numerically [@aaa2018; @aaalawson2020]. In QSVT, each pole costs a shifted inversion. The approach is therefore interesting only for targets that need few poles far from the spectrum (see [[rational-and-exponential-sums]]).

## Spectra in several intervals

If the spectrum lies in several known intervals, potential theory gives the optimal rate of approximation through the Green function of their complement. Exact asymptotics are known for $\operatorname{sgn}(x)$ on $[-A,-1]\cup[1,B]$ [@ey2010]. The degree is at most that of a polynomial for one interval that contains all of them. How much is saved depends on the widths of the intervals and of the gaps (see [[free-regions]]).

## Errors weighted by the input state

For a Hermitian $A$, let $\mu_\psi$ be the spectral measure of the input state $|\psi\rangle$. The error on this state is

$$
\|(P(A)-f(A))|\psi\rangle\|^2=\int|P(E)-f(E)|^2\,d\mu_\psi(E),
$$

and the uniform error on $[-1,1]$ is only an upper bound on it. Two special cases are already in this guide: a state with [[energy-window-polynomials|energies in a known interval]] and a matrix with [[known-eigenvalues]]. The general case needs an estimate of $\mu_\psi$ that is cheap to obtain. Candidates are Chebyshev moments, as in the kernel polynomial method [@weisse2006], and the quantum Lanczos method [@kirby2023].

## Composite minimax polynomials

Optimal compositions of minimax polynomials are known from homomorphic encryption [@lee2022]. Together with the rules of semantic embedding [@rossi2023semantic], they could give designs with few phase factors (see [[semantic-embedding]]).

## Symmetry shifts beyond the particle number

BLISS subtracts operators that vanish for a fixed number of electrons (see [[smaller-normalization]]). The same construction is possible for every conserved quantity. We subtract $\sum_k(C_k-c_k)O_k$, where the $C_k$ are conserved charges, such as $S_z$, or Casimir operators, such as $S^2$. The $c_k$ are their values on the target sector, and the $O_k$ are Hermitian operators that commute with $C_k$. The spectrum on the sector does not change. For a fixed Pauli or LCU basis, the 1-norm is a convex function of the coefficients of the $O_k$, so a linear program finds the best choice.

## A separate polynomial for each symmetry sector

Suppose that the label of the irreducible representation is available in a register, for example after a Schur transform or a Fourier transform over the group. Phase factors that are controlled by this label can then give each sector its own polynomial, with its own interval, shift or threshold. With controlled time evolution, as in [[qet-u|QET-U]], a different shift for each sector costs only one controlled phase gate.
