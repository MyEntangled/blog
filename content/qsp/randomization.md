=== stochastic-qsp
title: Stochastic QSP
summary: With a random choice between several polynomials, most of the error cancels, and the average degree is almost halved.
gain: Each run uses a polynomial that is drawn at random from a set of polynomials whose errors cancel on average. The error of the resulting channel is quadratic in the error of each polynomial, so the average degree for a given precision approaches one half of the usual degree.
condition: The application must tolerate a random mixture of circuits, and the cost must be the average circuit length. The longest circuits in the mixture keep the full degree.
access: any block encoding
changes: the average degree
kind: a constant factor that approaches 2, on average
keywords: martyn rall halving randomization mixing lemma channel error quadratic
related: random-chebyshev-sampling, jacobi-anger, randomized-block-encodings
---
A polynomial approximation always has some error. If we use the same polynomial in every run, this error is systematic. Suppose instead that we draw one of several polynomials at random in each run, and that their errors cancel on average. The remaining error is then only about the square of the individual error.

The degree usually grows with the logarithm of the inverse error. To reach the error $\varepsilon$, polynomials with the error $\sqrt{\varepsilon}$ are now sufficient, and most of them have about half the usual degree. A few circuits in the mixture still have the full length.

***

In stochastic QSP, a polynomial $P_i$ is drawn with probability $p_i$ and applied to the state [@martynrall2025]. The result is the channel

$$
\rho\ \mapsto\ \sum_i p_i\,P_i(A)\,\rho\,P_i(A)^\dagger .
$$

Its distance to $\rho\mapsto f(A)\rho f(A)^\dagger$ is of the order of the squared error of each $P_i$, plus the error of the average $\sum_ip_iP_i$. If the $P_i$ are chosen such that their errors cancel on average, only the quadratic term remains.

Most QSP degrees grow like $\log(1/\varepsilon)$, so a quadratically smaller error means that the average degree for a given $\varepsilon$ drops by a factor that approaches 1/2. This has been shown for real-time and imaginary-time evolution, phase estimation, ground-state preparation and matrix inversion [@martynrall2025]. The method can be combined with the other techniques of this guide whenever the polynomial is a truncated series.

## Maximum degree

The maximum degree does not become smaller. The average $\sum_ip_iP_i$ is itself a polynomial within about $\varepsilon$ of $f$, and its degree is at most the largest degree in the mixture. The long circuits have a small probability in the mixture, but they cannot be avoided [@martynrall2025]. Stochastic QSP therefore does not help if the circuit depth has a hard limit.

=== random-chebyshev-sampling
title: Random sampling of Chebyshev terms
summary: To estimate an expectation value, each run implements one random Chebyshev term. The circuits are short, but more runs are needed.
gain: To estimate an expectation value of $f(A)=\sum_ja_jT_j(A)$, each run draws one Chebyshev term at random and implements only this term. The circuits are only as deep as the drawn degree, and the number of runs grows with $\|a\|_1^2$, the square of the 1-norm of the coefficients.
condition: The output must be an expectation value, and the 1-norm $\|a\|_1$ must be small. If the terms of the Hamiltonian are sampled as well, in place of a block encoding, the cost grows at least quadratically with the degree.
access: a block encoding, or the Pauli terms of $H$ with their weights
changes: depth against repetitions
kind: shorter circuits, more runs
keywords: tosta de lima silva camilo aolita randomized semi-quantum matrix processing hadamard test chebyshev sampling gribling qsvt importance qdrift richardson extrapolation wang zhang hazra li shao chakraborty mcardle berta qubit efficient
related: stochastic-qsp, parallel-qsp, polynomials-of-a-unitary, chebyshev-truncation
---
A polynomial is a sum of Chebyshev terms. To estimate an expectation value, we do not have to implement the whole sum in one circuit. We can draw one term at random in each run, measure this term, and average over many runs.

For a smooth function, most of the weight lies in the terms of low degree, so most circuits are short. In return, more runs are needed. In the same way, the terms of the Hamiltonian can be sampled, and then no block encoding is needed.

***

Write $f(A)\approx\sum_ja_jT_j(A)$. The degree $j$ is drawn with probability $|a_j|/\|a\|_1$, and a Hadamard test without postselection estimates the corresponding term [@tosta2024]. Multiplied by $\|a\|_1\operatorname{sgn}(a_j)$, the result is an unbiased estimator whose variance grows like $\|a\|_1^2$. For the applications in that paper, the statistical overhead is similar to that of the fully quantum method, at worst up to logarithmic factors. The average depth is smaller. If $\|a\|_1$ is small, a linear combination of Chebyshev polynomials is also an alternative to QSP inside a single circuit [@gks2021].

The cost therefore depends on two numbers. The degree gives the depth of the deepest circuit, and $\|a\|_1^2$ gives the number of runs. Damping factors and smooth targets reduce both.

## Optimal sampling probabilities

> **My own analysis.** Suppose that the circuit for $T_j$ costs $c_j$ and is drawn with probability $q_j$. The variance per sample is $\sum_ja_j^2/q_j$ minus the square of the mean, so the cost for a given precision is about $\big(\sum_ja_j^2/q_j\big)\big(\sum_jq_jc_j\big)$. By the Cauchy–Schwarz inequality, the minimum is reached at $q_j\propto|a_j|/\sqrt{c_j}$, where the cost equals $\big(\sum_j|a_j|\sqrt{c_j}\big)^2$. With $q_j\propto|a_j|$, it is $\|a\|_1\sum_j|a_j|c_j$, which is never smaller. The numbers below show that the difference is modest.

## Sampling without a block encoding {#without-a-block-encoding}

The block encoding can be replaced by importance sampling of the Hamiltonian terms, or by qDRIFT combined with generalized QSP and Richardson extrapolation. In this access model, any randomized method needs a cost that is at least quadratic in the degree $d$ [@wang2025rqsvt]. With a description of the matrix in the Pauli basis, matrix functions can be sampled with only $\log N+1$ qubits [@wangmcardle2024].

> **My own analysis.** Since the cost grows at least like $d^2$, a technique that lowers the degree by a factor $c$ lowers the cost of these methods by about $c^2$.

## Numerical results

**Setup: depth of the sampled circuits.** The target $e^{-4(x+1)}$ on $[-1,1]$, with Chebyshev coefficients from interpolation at 201 points. The mean degree is $\sum_jj\,|a_j|/\|a\|_1$, and the deterministic degree is the index of the last coefficient whose modulus exceeds $10^{-10}$.

**Result.** The mean sampled degree is 1.5, while the deterministic expansion to this accuracy needs all terms up to degree 16.

::fig random-chebyshev-sampling | The sampling probabilities $|a_j|/\|a\|_1$ for $e^{-4(x+1)}$.

**Setup: optimal sampling probabilities.** Chebyshev coefficients from interpolation at 1024 points, with entries below $10^{-14}$ set to zero, for five targets. The cost model is $c_j=j+c_0$, with an overhead $c_0\in\{1,10\}$ per circuit. The gain is the ratio $\|a\|_1\sum_j|a_j|c_j\,/\,(\sum_j|a_j|\sqrt{c_j})^2$ from the note above.

**Result.** The optimal probabilities save at most about a quarter of the cost in these examples, and less when each circuit has a fixed overhead.

| target | gain, $c_0=1$ | gain, $c_0=10$ |
|---|---|---|
| $e^{-8(x+1)}$ | 1.08 | 1.00 |
| $e^{-40(x+1)}$ | 1.11 | 1.02 |
| $\cos(20x)$ | 1.10 | 1.03 |
| $\cos(100x)$ | 1.09 | 1.06 |
| $\operatorname{erf}(20x)$ | 1.32 | 1.07 |

=== parallel-qsp
title: Parallel QSP
summary: A polynomial is factored into polynomials of lower degree, which run at the same time on several copies of the state.
gain: A polynomial of degree $d$ is factored into $k$ bounded polynomials of degree about $d/k$, and each factor runs on its own copy of the state. The query depth for the estimation of $\operatorname{tr}(P(\rho))$ drops to $O(d/k)$, while the number of measurements grows by a factor of order $\operatorname{poly}(d)\cdot2^{O(k)}$.
condition: The output must be a trace of the form $\operatorname{tr}(P(\rho))$, and $k$ copies of $\rho$ must be available at the same time. The factor $2^{O(k)}$ limits $k$ to small values.
access: $k$ copies of the state
changes: depth against copies and repetitions
kind: a shorter circuit: $d\to d/k$
keywords: martyn rossi cheng liu chuang parallel factorization swap test depth copies
related: multivariable-qsp, random-chebyshev-sampling
---
A long QSP circuit can sometimes be replaced by several shorter ones that run at the same time on separate copies of the state. The polynomial is written as a product of polynomials of lower degree, each circuit implements one factor, and a generalized swap test multiplies the results.

This is useful on early hardware, where the circuit depth is limited. In return, more qubits and more measurements are needed.

***

In parallel QSP, a polynomial $P$ of degree $d$ is written as a product of $k$ polynomials $P_1,\dots,P_k$ of degree $O(d/k)$, and each factor is applied to its own copy of $\rho$. A generalized swap test then gives an estimate of $\operatorname{tr}(P(\rho))$ [@martyn2025parallel].

The factorization groups the roots of $P$ into $k$ factors, and each factor has to stay bounded. The number of additional measurements depends on this choice.

::fig parallel-qsp | Left: one register and a QSP circuit for the polynomial $P$. Right: $k$ registers, each with a QSP circuit for one factor $P_j$ of degree about $d/k$. The generalized swap test multiplies the factors. The ancilla qubits of the QSP circuits are not shown.
