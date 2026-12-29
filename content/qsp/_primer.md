lead: What QSP does, which conditions the polynomial has to satisfy, how the cost is counted, and which terms this guide uses.

A quantum computer can apply a matrix only as a part of a larger unitary circuit. In a block encoding, the matrix is divided by a normalization factor and placed in the top-left block of a unitary.

Quantum signal processing runs the block encoding several times and rotates one additional qubit between the runs. The result is a polynomial of the matrix. The rotation angles, which are called phase factors, determine the polynomial, and the number of runs is its degree.

Many quantum algorithms have this form. Hamiltonian simulation, linear systems, ground-state preparation and energy estimation all require a function of a matrix, and a polynomial approximates this function. A lower degree means a shorter circuit. This guide is about ways to lower the degree.

***

## The circuit

Let $U$ be a block encoding of $A/\lambda$. This means that $A/\lambda$ is the top-left block of the unitary $U$, which acts on the system and on $m$ ancilla qubits. A QSVT circuit applies $U$ and $U^\dagger$ alternately, $d$ times in total. After each of them, the ancilla qubits undergo a phase rotation by one of the phase factors $\phi_1,\dots,\phi_d$.

::fig qsvt-circuit | Top: a QSVT circuit of degree $d$. The last query is $U$ for odd $d$ and $U^\dagger$ for even $d$. Bottom: the phase rotation $e^{i\phi_j(2\Pi-I)}$ with $\Pi=|0^m\rangle\langle0^m|$ uses one additional qubit. The open circles mean that the NOT gates act only if all $m$ ancilla qubits are in the state $|0\rangle$.

The top-left block of the whole circuit is $P(A/\lambda)$ for a polynomial $P$ of degree at most $d$ [@gslw2019; @martyn2021]. We measure the ancilla qubits at the end. If all results are 0, the polynomial has been applied to the state $|\psi\rangle$.

For a Hermitian matrix, the polynomial acts on the eigenvalues. For a general matrix $A=\sum_k\sigma_k|u_k\rangle\langle v_k|$, it acts on the singular values. An odd $P$ then gives $\sum_kP(\sigma_k)|u_k\rangle\langle v_k|$, which is not $P(A)$. Functions of the eigenvalues of a non-normal matrix need other tools (see [[faber-polynomials]]).

## Three conditions on the polynomial

1. **Degree.** A polynomial of degree $d$ needs $d$ queries to the block encoding.
2. **Bound.** The result is a block of a unitary, so $|P(x)|\le1$ for all $x\in[-1,1]$, also where the matrix has no eigenvalues. A target such as $1/x$ has to be scaled down, which lowers the success probability.
3. **Parity.** In standard QSVT, $P$ is even or odd, with the parity of $d$. Other targets need a linear combination of two circuits (see [[even-odd-lcu]]) or a different access model (see [[gqsp]]).

In the $W_x$ convention of QSP, there is a complementary polynomial $Q$ with $|P|^2+(1-x^2)|Q|^2=1$, so $|P(\pm1)|=1$. This is no restriction if only the real part of $P$ has to match the target (see [[real-part]]).

## The cost of a run

Suppose that a run with a polynomial of degree $d$ succeeds with probability $p=\|P(A)|\psi\rangle\|^2$. If the circuit is repeated until it succeeds, the cost is about $d/p$ queries. With amplitude amplification, it is about $d/\sqrt{p}$. I call $\sqrt{p}$ the *success amplitude*. With amplification, half the degree is worth as much as twice the success amplitude.

For most targets, the degree follows a simple rule. The polynomial has to resolve some feature of width $\delta$, such as a gap in the spectrum, the transition of a step, or the distance $1/\kappa$ from a singularity. Then

$$
d\;\approx\;C\,\Big(\frac{1}{\delta}\Big)^{a}\log\frac{1}{\varepsilon},
$$

with $a=1$ in the middle of $[-1,1]$ and $a=\tfrac12$ near an endpoint (see [[endpoint-principle]]).

## The normalization factor

The variable of the polynomial is $x=E/\lambda$, where $E$ is an energy and $\lambda$ the normalization factor of the block encoding. An energy difference $\Delta E$ has the width $\Delta E/\lambda$ in $x$, so a larger $\lambda$ requires a higher degree. The smallest possible value is the spectral norm $\|H\|$. For a linear combination of unitaries (LCU), $\lambda$ is the 1-norm of the coefficients, which can be much larger.

Several techniques require that the low energies lie near $x=-1$. This is the case only if $\lambda$ is close to the absolute value of the ground energy. With a larger $\lambda$, the low energies lie somewhere in the middle of $[-1,1]$, where the resolution of a polynomial is lower.

## Notation

- $A$ or $H$ denotes the matrix in the block encoding, $\lambda$ its normalization factor, and $x=E/\lambda\in[-1,1]$ a scaled eigenvalue or singular value.
- $P$ is the polynomial, $d$ its degree, and $\varepsilon$ the error.
- $\delta$ and $\Delta$ denote widths and gaps, $\kappa$ a condition number, $\beta$ an inverse temperature, and $t$ a time.
- In generalized QSP, the only condition on a polynomial in a unitary is $|P|\le1$ on the unit circle [@motlagh2024].

## Further reading

I do not derive QSP or QSVT in this guide. One tutorial starts from single-qubit rotations [@martyn2021], and another one treats the polynomial approximations as truncated Chebyshev series [@tangtian2023]. A survey covers the phase factors [@lin2025icm], and a review covers block encodings [@joven2025]. The standard references for approximation theory are a textbook [@trefethen] and a monograph [@sv2014].
