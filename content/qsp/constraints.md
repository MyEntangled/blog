=== even-odd-lcu
title: Even and odd parts combined with LCU
navtitle: Even and odd parts with LCU
summary: A linear combination of two circuits implements a target without definite parity, with half the success amplitude.
gain: Every polynomial with $|P|\le1$ is the sum of an even and an odd part, and standard QSVT can implement each part. A linear combination of unitaries (LCU) adds them, and the success amplitude is halved.
condition: The method works with any block encoding and needs one additional ancilla qubit. Variants of QSP without a parity condition avoid the factor of 2, but they need a different access model.
access: any block encoding
changes: the amplitude: twice the queries with amplification, four times the repetitions without
kind: removes the parity condition, for half the amplitude
keywords: parity even odd linear combination of unitaries lcu success amplitude definite parity indefinite parity
related: gqsp, real-part, jacobi-anger
---
Standard QSVT implements only polynomials that are even or odd. Most target functions are neither. However, every function is the sum of an even part and an odd part. We can implement the two parts separately and add them with a linear combination of unitaries.

The combination divides the result by 2, so the success probability falls by a factor of 4. This means four times as many repetitions, or about twice as many queries with amplitude amplification.

***

Write $P=P_{\text{even}}+P_{\text{odd}}$ with $P_{\text{even}}(x)=\tfrac12(P(x)+P(-x))$ and $P_{\text{odd}}(x)=\tfrac12(P(x)-P(-x))$. If $|P|\le1$ on $[-1,1]$, both parts are bounded by 1 as well, so each one can be implemented with QSVT. The linear combination

$$
\tfrac12\big(U_{\text{even}}+U_{\text{odd}}\big)\ \text{ block-encodes }\ \tfrac12P(A),
$$

so the success amplitude is halved [@gslw2019]. This is used, for example, in ground-state preparation [@lintong2020ground]. A complex target is split in the same way into its real and imaginary parts.

::fig even-odd-lcu | Schematic. A target without definite parity, and its even and odd parts. Each part satisfies the parity condition of standard QSVT, and their sum is the target.

## Ways to avoid the factor of 2

[[gqsp|Generalized QSP]] has no parity condition, but it needs controlled access to a unitary. With [[qet-u|QET-U]], many targets can be written as even polynomials of $\cos(\tau H/2)$ after a shift of the energy. In Hamiltonian simulation, the cosine and the sine are the even and the odd part of the target, so the same factor appears there (see [[jacobi-anger]]).

=== real-part
title: Target function in the real part
summary: If the target is placed in the real part of the QSP polynomial, its values at $\pm1$ can be chosen freely.
gain: The polynomial $P$ of a QSP circuit always satisfies $|P(\pm1)|=1$, but its real part has no such restriction. Every real polynomial $f$ with definite parity and $|f|<1$ on $[-1,1]$ is the real part of a QSP polynomial.
condition: The target must be real, have a definite parity and stay strictly below 1 in absolute value. One additional ancilla qubit is needed to extract the real part.
access: any block encoding
changes: the allowed targets, not the degree
kind: removes the condition at $\pm1$
keywords: symmetric qsp real part wx convention phase factors wang dong lin landscape
related: margins-and-symmetry, even-odd-lcu, phase-algorithms
---
A QSP circuit produces a complex polynomial whose absolute value is exactly 1 at both ends of $[-1,1]$. Most target functions do not have this property. The solution is to put the target only into the real part of the polynomial, which can take any value at the ends. One additional ancilla qubit extracts the real part.

***

In the $W_x$ convention, the QSP unitary is

$$
U_\Phi(x)=e^{i\phi_0Z}\prod_{j=1}^{d}W(x)\,e^{i\phi_jZ},\qquad W(x)=\begin{pmatrix}x&i\sqrt{1-x^2}\\ i\sqrt{1-x^2}&x\end{pmatrix}.
$$

Its top-left entry $P$ satisfies $|P|^2+(1-x^2)|Q|^2=1$, so $|P(\pm1)|=1$ [@gslw2019]. If only $\operatorname{Re}P$ has to match the target, any real polynomial $f$ with definite parity and $\|f\|_\infty<1$ can be realized. A circuit with one additional ancilla qubit extracts the real part [@gslw2019].

::fig real-part | QSP with the symmetric phase factors $(\pi/4,0.35,-0.6,0.35,\pi/4)$. The modulus $|P|$ equals 1 at $x=\pm1$, while $\operatorname{Re}P$ is about $-0.1$ there.

## Symmetric phase factors

A common choice is $\phi_j=\phi_{d-j}$ [@wangdonglin2022]. With this symmetry, the numerical search for the phase factors becomes reliable. The page [[margins-and-symmetry]] contains the precise statements.

=== polynomials-of-a-unitary
title: Generalized QSP, QET-U and Laurent polynomials
navtitle: Generalized QSP and QET-U
summary: Variants of QSP for a controlled unitary, such as a walk operator or a time evolution, in which the parity condition disappears.
gain: With controlled access to a unitary $U$, every polynomial $P(U)$ with $|P|\le1$ on the unit circle can be implemented, without a parity condition. For Hamiltonian simulation, a single circuit covers the cosine and the sine, and the number of controlled walk steps is halved.
condition: We need controlled access to a unitary, such as a qubitized walk operator or a time evolution $e^{-i\tau H}$. The halving assumes that a controlled choice between a forward and a backward step costs about as much as a plain controlled step.
access: a controlled unitary: a walk operator or $e^{-i\tau H}$
changes: the amplitude: no factor from a linear combination
kind: a constant factor of 2
keywords: motlagh wiebe generalized quantum signal processing gqsp su2 rotations controlled unitary complementary polynomial dong lin tong early fault tolerant ground state preparation energy estimation time evolution access cos haah product decomposition periodic functions phase wang zhang yu skelton laurent trigonometric polynomials of a unitary
related: even-odd-lcu, jacobi-anger, phase-algorithms, bisection-thresholds, smooth-filters, phase-estimation-windows, convex-optimization
---
Standard QSP works on a block encoding of a matrix. In many algorithms, we instead have a unitary, for example a time evolution or the qubitized walk operator. The information then lies in the phases of its eigenvalues.

Three related methods work directly with such a unitary. Generalized QSP allows an arbitrary single-qubit rotation between two applications of the unitary. It can implement every polynomial with absolute value at most 1 on the unit circle, whether or not the polynomial has a parity. QET-U needs only controlled time evolution, and a shift of the energy costs only one phase gate. If the target is a periodic function of the phase, it can be approximated directly with trigonometric polynomials.

In all three cases, the even and odd parts need not be combined with an LCU, which saves a factor of 2.

***

## Generalized QSP {#generalized-qsp}

Generalized QSP applies general $SU(2)$ rotations to one ancilla qubit between applications of the controlled unitary $|0\rangle\langle0|\otimes U+|1\rangle\langle1|\otimes I$ [@motlagh2024]. The first rotation $R(\theta_0,\phi_0,\lambda)$ has three angles, and each later rotation $R(\theta_j,\phi_j)$ has two. With $d$ applications of the controlled unitary, the $\langle0|\cdot|0\rangle$ block is a polynomial $P(U)=\sum_{k=0}^{d}p_kU^k$, and the only condition on $P$ is

$$
|P(z)|\le1\qquad\text{for } |z|=1 .
$$

By the Fejér–Riesz theorem, there is a complementary polynomial $Q$ with $|P|^2+|Q|^2=1$ on the unit circle, and the rotations follow from the pair $(P,Q)$ (see [[complementary-polynomials]]). With a factor $U^{-d/2}$, the same circuits give Laurent polynomials in $U$.

::fig gqsp-circuit | The circuit of generalized QSP, with $d$ controlled applications of $U$ and $d+1$ rotations of one ancilla qubit. The open circles mean that $U$ acts if the ancilla qubit is in the state $|0\rangle$. If the measurement gives 0, the polynomial $P(U)$ has been applied to the state $|\psi\rangle$.

In standard QSP, Hamiltonian simulation needs separate circuits for the cosine and the sine. Generalized QSP on the qubitized walk operator needs one circuit and half as many controlled walk steps [@berry2024gqsp; @yamamoto2024]. In this circuit, a control qubit determines whether the walk steps forward or backward. The factor of 2 assumes that this costs about as much as a plain controlled step, which is argued to hold in many practical cases [@berry2024gqsp].

## From the unit circle to the interval

Most targets in this guide are bounded on $[-1,1]$, while generalized QSP requires a bound on the unit circle. There are two ways to connect them.

- **Walk operator.** The qubitized walk operator has the eigenvalues $e^{\pm i\theta}$ with $x=\cos\theta$ for every eigenvalue $x$ of the matrix. The target $p(\cos\theta)$ is a Laurent polynomial in $e^{i\theta}$, which can be implemented with forward and backward steps [@berry2024gqsp]. The full factor of 2 in the success amplitude is saved under the assumption above.
- **Generalized QSVT.** This method also covers non-Hermitian matrices. The polynomial has to be scaled down by a factor $s$ of at most order $\log d$, and $s<2$ in the examples that the paper checks [@sunderhauf2023gqsvt]. The factor $s$ replaces the factor of 2, so the net gain in amplitude is $2/s$.

## QET-U {#qet-u}

QET-U uses the controlled time evolution $U=e^{-i\tau H}$, a single ancilla qubit and no multi-qubit controls. With symmetric phase factors, it implements real even polynomials of

$$
x=\cos(\tau H/2)
$$

[@dlt2022]. A constant shift of $H$ costs only a phase gate on the control qubit, since $e^{-i\tau(H-c)}=e^{i\tau c}e^{-i\tau H}$. A step in $x$ can therefore be placed at any energy in the range where the cosine is monotone.

::fig qet-u | The QET-U variable $x=\cos(\tau(E-c)/2)$ for $\tau=0.8\pi$ and two shifts $c$. A fixed threshold in $x$ (dashed) corresponds to different energies, so the shift determines where the step lies.

QET-U was introduced for ground-state preparation and for ground-state energy estimation with a [[bisection-thresholds|binary search]]. The polynomials come from [[convex-optimization]]. Because the variable is already the angle $\tau E/2$, the resolution in $E$ is uniform and of order $1/(\tau d)$. There is no additional improvement near the ends of the range (see [[endpoint-principle]]).

## Laurent polynomials and phase processing {#laurent-polynomials}

QSP can also be formulated for periodic functions of $e^{i\theta}$, whose polynomials are Laurent polynomials $\sum_{k=-d}^{d}c_ke^{ik\theta}$ [@haah2019]. Quantum phase processing applies trigonometric polynomials to the eigenphases of a unitary, typically with one ancilla qubit. It is used for phase estimation and for the estimation of entropies [@wang2023qpp]. The approximation problem is then trigonometric, and classical window functions apply directly (see [[phase-estimation-windows]]). For some Laurent polynomials, the phase factors are hard to compute [@skelton2024] (see [[phase-algorithms]]).

## Choice of method

- **Generalized QSP** suits targets without definite parity when a walk operator or a time evolution can be controlled.
- **QET-U** suits thresholds in energy, as in ground-state preparation, when controlled time evolution is cheaper than a block encoding.
- **Laurent polynomials** suit targets that are periodic in the phase.
