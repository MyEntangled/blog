=== lchs-kernels
title: Linear combination of Hamiltonian simulation (LCHS)
summary: Dissipative dynamics is written as an integral of unitary evolutions, and a good kernel function keeps these evolutions short.
gain: In LCHS, a dissipative evolution is written as an integral of unitary evolutions, and the kernel function of the integral determines the longest evolution time. An improved kernel lowers the cutoff of the integral from order $1/\varepsilon$ to order $(\log(1/\varepsilon))^{1/\beta}$ for $0<\beta<1$.
condition: The method applies to non-unitary dynamics $e^{-At}$ with $A=L+iH$ and $L\succeq0$.
access: Hamiltonian simulation of $kL+H$
changes: the degree (the longest evolution time)
kind: exponential in the precision: $1/\varepsilon\to\operatorname{polylog}(1/\varepsilon)$
keywords: lchs an liu lin childs kernel function non-unitary dynamics differential equations integral representation
related: hubbard-stratonovich, rational-and-exponential-sums, smooth-filters
---
A quantum computer implements unitary evolutions, but many problems, such as heat flow or damped vibrations, are dissipative. In LCHS, the dissipative evolution is written as a weighted average of unitary evolutions.

The weights are given by a kernel function, and there is some freedom in its choice. With the first known kernel, the weights decay slowly, and very long evolutions have to be included. Later kernels decay much faster, so the longest evolution time grows only polylogarithmically with the precision.

***

For $A=L+iH$ with $L\succeq0$, the operator $e^{-At}$ can be written as an integral of unitary evolutions under $kL+H$, where $k$ is a real parameter [@anliulin2023]. In the scalar case, the general identity reads [@anchildslin2026]

$$
e^{-x}=\int_{\mathbb{R}}\frac{f(k)}{1-ik}\,e^{-ikx}\,dk\qquad(x\ge0),
$$

and for operators $e^{-At}=\int f(k)(1-ik)^{-1}e^{-i(kL+H)t}\,dk$. A quadrature rule turns the integral into a linear combination of Hamiltonian simulations. The integral has to be truncated at some $|k|\le K$, and the evolution times grow with $K$.

## Choice of the kernel function

In the original identity, $f(k)=1/(\pi(1+ik))$, so the weight is $1/(\pi(1+k^2))$. It decays only like $1/k^2$, and a truncation error $\varepsilon$ needs $K$ of order $1/\varepsilon$. The improved kernel is

$$
f(z)=\frac{1}{2\pi\,e^{-2^\beta}\,e^{(1+iz)^\beta}},\qquad0<\beta<1 .
$$

Its weight $|f(k)/(1-ik)|$ decays like $e^{-\cos(\pi\beta/2)|k|^\beta}/|k|$ for large $|k|$, so $K$ of order $(\log(1/\varepsilon))^{1/\beta}$ suffices. This is an exponential improvement in the precision [@anchildslin2026].

::fig lchs-kernels | The modulus of the weight $f(k)/(1-ik)$ for the original kernel and for the improved kernel with two values of $\beta$. The cutoff $K$ for a given truncation error is where each curve crosses the error level.

The kernel function plays the same role as the polynomial in QSP. Its decay corresponds to the decay of Chebyshev coefficients, and in both cases the position of the singularities determines the rate.

=== faber-polynomials
title: Faber polynomials for non-normal matrices
summary: The counterpart of Chebyshev polynomials for matrices with complex eigenvalues.
gain: Chebyshev polynomials are adapted to the interval $[-1,1]$. Faber polynomials are their counterpart for a region of the complex plane. With them, functions of a matrix with complex eigenvalues can be approximated, and the degree depends on the shape of the region.
condition: We need a block encoding of the matrix and a known region that contains its eigenvalues. For strongly non-normal matrices, the region has to contain the numerical range or a pseudospectrum. Otherwise the error bound contains the condition number of the eigenvectors.
access: a block encoding of a non-normal matrix
changes: the degree
kind: extends the design to eigenvalues in the complex plane
keywords: low su quantum eigenvalue processing faber polynomials non-normal complex spectrum conformal map
related: chebyshev-truncation, endpoint-principle
---
QSVT acts on singular values. For the matrices that describe flows or damped systems, however, we often need a function of the eigenvalues. These eigenvalues can be complex, and they fill a region of the plane instead of an interval.

Faber polynomials are the counterpart of Chebyshev polynomials for such a region. With them, the eigenvalues of a non-normal matrix can be transformed on a quantum computer.

***

Quantum algorithms for the eigenvalues of non-normal matrices use Chebyshev polynomials if the spectrum is real and Faber polynomials if it is complex [@lowsu2024].

Let $K$ be a compact set in the complex plane with a connected complement, and let $\Phi$ be the conformal map from the exterior of $K$ onto the exterior of the unit disk. The Faber polynomial $F_n$ is the polynomial part of $\Phi(z)^n$ at infinity. Expansions in Faber polynomials are near-best approximations on $K$, as Chebyshev expansions are on $[-1,1]$. For the interval $[-1,1]$ itself, $F_n=2T_n$ for $n\ge1$.

## Non-normality

For a non-normal matrix, a small error at the eigenvalues does not guarantee a small error of the matrix function. If $A=V\Lambda V^{-1}$, then

$$
\|p(A)-f(A)\|\ \le\ \kappa(V)\,\max_{\lambda\in\sigma(A)}|p(\lambda)-f(\lambda)|,\qquad \kappa(V)=\|V\|\,\|V^{-1}\| .
$$

If the eigenvectors are ill-conditioned, the factor $\kappa(V)$ can be very large. There are also bounds without this factor, for a region $K$ that contains the numerical range of $A$ or a pseudospectrum [@lowsu2024]. For strongly non-normal matrices, such a larger region is the right choice.

## Shape of the region

A tight region gives a lower degree, just as a small normalization factor does for Hermitian matrices.

> **My own analysis.** Corners of the boundary that point outward play the role of the endpoints $\pm1$, because the conformal map $\Phi$ is singular there. The two ends of an interval are the extreme case, and $\Phi$ behaves like a square root near them (see [[endpoint-principle]]). Along a smooth part of the boundary, there is no such improvement.

=== rational-and-exponential-sums
title: Rational functions and sums of exponentials
summary: For some targets, rational functions and sums of exponentials need far fewer terms than polynomials, but each term is more expensive.
gain: Rational functions and sums of exponentials can approximate some functions with far fewer terms than polynomials. For example, rational functions of degree $d$ approximate $|x|$ on $[-1,1]$ with error $e^{-\Theta(\sqrt{d})}$, while polynomials of degree $d$ reach only $\Theta(1/d)$.
condition: On a quantum computer, each pole requires a shifted inversion and each exponential a simulation. There is a net gain only if few poles are needed and they lie far from the spectrum.
access: inversions or imaginary-time evolutions as subroutines
changes: the number of terms, against a cost for each term
kind: exponential in the number of terms, with a cost for each term
keywords: newman rational approximation sachdeva vishnoi exponential sum aaa lawson poles shifted inverse
related: lchs-kernels, inverse-polynomials, open-directions
---
A quantum computer can also apply a ratio of two polynomials or a sum of a few exponentials. For some functions, these are much better approximations than a polynomial of similar degree. The standard example is $|x|$ with its kink at zero.

The small number of terms can be misleading, because each term is expensive. Each pole of a rational function requires a separate matrix inversion. The method is useful only if a few poles suffice and they are far from the eigenvalues.

***

## Sums of exponentials

On $[\varepsilon,1]$, the function $1/x$ is a positive combination of $\operatorname{poly}(\log(1/(\varepsilon\delta)))$ exponentials $e^{-t_jx}$ with relative error $\delta$ [@sv2014]. Each term is an imaginary-time evolution (see [[powers-and-exponentials]]).

## Rational functions

By Newman's theorem, rational functions approximate $|x|$ on $[-1,1]$ with error $e^{-\Theta(\sqrt{d})}$, while polynomials reach only $\Theta(1/d)$ [@sv2014]. The construction is explicit. With $a=e^{-1/\sqrt{n}}$ and $p(x)=\prod_{k=0}^{n-1}(x+a^k)$,

$$
r(x)=x\,\frac{p(x)-p(-x)}{p(x)+p(-x)}
$$

satisfies $\max_{[-1,1]}\big||x|-r(x)\big|\le3e^{-\sqrt{n}}$. For other functions, the AAA algorithm produces near-best rational approximations numerically, and the AAA–Lawson variant improves them toward the minimax solution [@aaa2018; @aaalawson2020].

::fig rational-and-exponential-sums | Newman's theorem for uniform approximation of $|x|$ on $[-1,1]$: Chebyshev interpolants of degree $d$ compared with Newman's rational function of degree $n$ and the bound $3e^{-\sqrt{n}}$.

> **My own analysis.** A pole at distance $\eta$ from the spectrum costs an inversion with a condition number of order $1/\eta$. This is why poles close to the spectrum cancel the gain from the smaller number of terms.
