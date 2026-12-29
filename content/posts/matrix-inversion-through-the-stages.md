---
title: "Matrix inversion through the five stages"
summary: "The QSP guide applied to one problem, the solution of a linear system. The number of queries falls from about a million to about fifteen hundred, and most of the improvement comes from a different target function."
date: "2026-12-01"
tags: [qsp, linear-systems]
format: guide
---

In the QSP guide, the techniques are ordered by the stages of a design. In this post I apply them to one problem, the linear system $Ax=b$ with condition number $\kappa$.

The direct method applies the function $1/x$ to the matrix, with a polynomial in its place. This is expensive in two ways. The polynomial has a high degree, because $1/x$ changes rapidly near zero. In addition, its output has a small amplitude, because the polynomial has to be scaled down until its largest value is 1. Many rounds of amplitude amplification are then necessary.

Better polynomials for $1/x$ lower the cost by less than a factor of 3. If large and small singular values are treated separately, most of the second cost disappears. The best solvers do not approximate $1/x$ at all. They prepare a state that already has a large overlap with the solution, and a filter removes everything else. For $\kappa=100$ and an error of $10^{-6}$, the number of queries falls in this way from about a million to about fifteen hundred.

***

## The methods in one table

All numbers are for $\kappa=100$ and an error of $10^{-6}$. In the last two rows, *norm* means the norm of the solution.

| Method | Total queries | Degree | Success amplitude |
|---|---|---|---|
| CKS polynomial for $1/x$ | $1.05\cdot10^6$ | 2697 | $1/(2.49\,\kappa)$ |
| Chebyshev iteration for $1/x$ | $4.0\cdot10^5$ | 1451 | $1/(1.76\,\kappa)$ |
| Variable-time amplification | nearly linear in $\kappa$ | – | – |
| Eigenstate filter, norm unknown | about 7050 | – | of order 1 |
| Eigenstate filter, norm known | about 1486 | 1452 | of order 1 |

I computed the first two rows myself, for the worst case of the right-hand side (see the end of the post). The third row has no published constant [@lowsu2026]. The last two rows are published formulas, evaluated at these parameters [@dalzell2024]. The first two rows refer to the relative error of the polynomial, and the last two to the error of the output state. The comparison is therefore accurate only up to small factors, which are not important here. From the first to the last row, the number of queries falls by a factor of about 700.

## The direct method

Let $A$ be block-encoded with its singular values in $[1/\kappa,1]$. QSVT applies an odd polynomial $P$ with $P(x)\approx c/x$ on $[1/\kappa,1]$ to the singular values, and the output is proportional to $A^{-1}|b\rangle$ (see [[inverse-polynomials]]). The cost contains two factors of $\kappa$.

- **Degree.** The singularity of $1/x$ lies at distance $1/\kappa$ from the singular values, in the middle of $[-1,1]$. The degree is therefore of order $\kappa\log(1/\varepsilon)$ (see [[endpoint-principle]]).
- **Success amplitude.** The bound $|P|\le1$ must also hold in the gap $|x|<1/\kappa$, so $c$ is at most of order $1/\kappa$. If the right-hand side lies along the largest singular values, the output has an amplitude of order $1/\kappa$. Amplitude amplification then multiplies the cost by a number of order $\kappa$.

The total cost is therefore of order $\kappa^2\log(1/\varepsilon)$ queries. The original algorithm also has the factor $\kappa^2$, with a worse dependence on the precision [@hhl2009]. The optimal cost is $O(\kappa\log(1/\varepsilon))$ [@costa2022].

## Stage 1: formulating the problem

If the linear system has additional structure, a different formulation lowers the degree itself.

- **Systems with $A=I-B$.** If the spectrum of $B$ lies in $[-1,1-\eta/\kappa]$, the singularity of $1/(1-y)$ lies just beyond an endpoint, and the degree is of order $\sqrt{\kappa/\eta}$ [@orsucci2021] (see [[linear-systems-near-identity]]).
- **Operators with a known square root.** For an implicit time step with $K=D^\top D$, a block encoding of $D$ lowers the degree from the order of the stiffness $\tau$ to $\sqrt{\tau}$ (see [[first-order-factor]]).
- **Normalization factor.** The condition number in every formula above is $\lambda/\sigma_{\min}$, where $\lambda$ is the normalization factor of the block encoding and $\sigma_{\min}$ the smallest singular value. A smaller $\lambda$ therefore lowers every count in the table (see [[smaller-normalization]]).

A shift by a multiple of the identity does not help. It increases the degree for every position of the singularity (see [[endpoint-principle#shift|the argument about shifts]]).

## Stage 2: choosing the target function

The two techniques of this stage change the power of $\kappa$ in the total cost.

### Variable-time amplitude amplification

The two factors of $\kappa$ belong to different singular values. A singular value near $1/\kappa$ needs the full degree, but its amplitude after the inversion is large. A singular value near 1 needs only a low degree, but its amplitude is small and needs many rounds of amplification. [[variable-time-amplification|Variable-time amplitude amplification]] treats them separately. The best published count is $O(\kappa\log(1/p)(\log\log(1/p)+\log(1/\varepsilon)))$ calls to the block encoding, where $p$ is the success probability [@lowsu2026]. This is nearly linear in $\kappa$. In return, the circuit is more complicated, and there are additional logarithms.

### Eigenstate filtering

The solvers with the optimal cost contain no polynomial for $1/x$ (see [[filters-for-linear-systems]]). They embed $A$ and $b$ in a larger matrix whose kernel contains the solution. A state with a constant overlap with this kernel is prepared, and a filter is applied once. In one solver, the state comes from a discrete adiabatic evolution [@costa2022]. In a later solver, a simple basis state has this overlap, once an additional row and column contain an estimate of the norm of the solution [@dalzell2024].

The filter is a polynomial $R_n(x^2)$, and the direct method with Chebyshev iteration uses $(1-R_n(x^2))/x$ with the same $R_n$. Their degrees are therefore nearly equal, 1452 and 1451. The difference lies in the amplitude. The polynomial for $1/x$ has to be divided by its maximum, about $1.76\,\kappa$, while the filter has the value 1 on the kernel.

If the norm of the solution is known, the total cost is $(1+O(\varepsilon))\,\kappa\ln(2\sqrt2/\varepsilon)\approx1486$ queries. If it is unknown, the optimal variant has the proven bound $56\,\kappa+1.05\,\kappa\ln(1/\varepsilon)+o(\kappa)$, which is about 7050 here [@dalzell2024].

## Stage 3: constructing the polynomial

Most of the literature on polynomials for $1/x$ is about their construction. This stage changes only constant factors.

- The CKS polynomial truncates the Chebyshev series of $(1-(1-x^2)^b)/x$ [@cks2017].
- Chebyshev iteration gives $(1-R_n(x^2))/x$, where $R_n$ is the scaled Chebyshev polynomial that is smallest on $[1/\kappa^2,1]$ under the condition $R_n(0)=1$ [@gks2021]. Among odd polynomials of its degree, it has the smallest relative error.
- The minimax polynomial for the absolute error is known in closed form [@sunderhauf2025].

For $\kappa=100$ and a relative error of $10^{-6}$, Chebyshev iteration needs degree 1451 and the CKS polynomial degree 2697. The polynomial of lower degree also has the lower maximum, $1.76\,\kappa$ against $2.49\,\kappa$. In total, the better construction saves a factor of 2.6. The choice of the target function saves the remaining factor of about 270.

## Stage 4: computing the phase factors

For large $\kappa$, polynomials for $1/x$ are one of the hard cases. In some parameter regimes, double precision cannot represent the coefficients of the usual expansions, and every known method needs arbitrary-precision arithmetic [@skelton2024]. For polynomials from linear systems, computations with symmetric phase factors have reached degrees above 10,000 in double precision [@dong2021] (see [[phase-algorithms]]).

The degrees in this post, about 1500, are well inside that range. At $\kappa=10^5$, the phase factors become a real constraint. A smooth target that is scaled slightly below 1 is then the simplest remedy (see [[margins-and-symmetry]]).

## Stage 5: trading circuit depth for repetitions

If the goal is a number such as $\langle x|M|x\rangle$ and not the state $|x\rangle$, shorter circuits with more runs are possible.

- **[[stochastic-qsp|Stochastic QSP]]** uses a random mixture of polynomials whose errors cancel on average. The error of the channel is then quadratic in the error of each polynomial. The degree of Chebyshev iteration is about $\kappa\ln(2/\eta)$ for the relative error $\eta$. For a total error of $10^{-6}$, polynomials with an error of about $10^{-3}$ suffice, and the average degree falls from 1451 toward about 760. The longest circuit keeps the full degree.
- **[[random-chebyshev-sampling|Random sampling of Chebyshev terms]]** gives circuits that are only as deep as the drawn degree. The number of runs grows with the square of the 1-norm of the coefficients.

## Numerical results

**Setup.** Condition number $\kappa=100$ and relative error $\eta=10^{-6}$, that is, $|xP(x)-1|\le\eta$ on $[1/\kappa,1]$. For Chebyshev iteration, $n$ is the smallest integer with $1/T_n((1+\kappa^{-2})/(1-\kappa^{-2}))\le\eta$, and the degree is $2n-1$. For the CKS polynomial, $b$ runs over five values between $\kappa^2\ln(1/\eta)$ and twice that, and the Chebyshev coefficients come from interpolation. The degree is the smallest odd truncation whose relative error at 6000 equispaced points of $[1/\kappa,1]$ is at most $\eta$. The best $b$ is kept. The maximum of $|P|$ is taken over 400,001 points equispaced in the angle. The worst case for the right-hand side is a vector along the largest singular value, for which the amplitude is the inverse of that maximum. Amplitude amplification is counted as $\pi/(2a)$ applications of the QSVT circuit for an amplitude $a$. The script is `scripts/qsp/inversion_table.py`.

**Result.** For Chebyshev iteration, $n=726$, the degree is 1451, the maximum $1.76\,\kappa$ and the total about $4.0\cdot10^5$. For the CKS polynomial, $b=151{,}971$, the degree is 2697, the maximum $2.49\,\kappa$ and the total about $1.05\cdot10^6$. The eigenstate filter has $\ell=726$ and degree 1452. For $\kappa=20$, the degrees are 289 and 539, with the same two maxima relative to $\kappa$. For $\kappa=1000$, Chebyshev iteration has degree 14,509 and the maximum $1.76\,\kappa$.
