---
title: "A surrogate model for nonlinear dynamics in the lattice Boltzmann method"
summary: "How a projection-based collision step can help keep quantum lattice Boltzmann simulations coherent."
date: "2026-05-31"
tags: [quantum-computing, lattice-boltzmann, fluid-dynamics]
math: true
---

In this post, I want to share the main idea behind a recent paper I wrote with
Matthias Möller and Norbert Hosters, "Quantum Lattice Boltzmann with Denoising
Collision Operators" [@duong2026qlbm]. The paper is technical, but the motivation
is simple: if we want quantum computers to simulate fluids, we need a way to
handle the nonlinearity of fluid dynamics.

## Lattice Boltzmann method
The lattice Boltzmann method, or LBM, describes a fluid through particle
populations on a lattice. The particles travel only along a finite, predetermined set
of velocities. At each grid point, we store a small set of numbers $f_i(x,t)$,
one for each discrete velocity direction $c_i$. Each time step has two main
processes. First, collision changes the local populations so that they relax
toward an equilibrium distribution. Then, streaming moves each population to a
neighboring lattice node along its velocity direction. The diagram below shows a
simple 2D lattice configuration.

![Example of an LBM lattice](/media/qlbm/lbm-lattice.png "A 2D LBM lattice with 5 velocity directions.")

On a quantum computer, streaming is the easy part. It is essentially a reversible
shift: if the velocity register says "move right", add one to the x coordinate;
if it says "move up", shift in that direction, and so on. Collision is the hard
part. In classical LBM, the equilibrium distribution depends on density and
velocity, and the velocity terms contain nonlinear products. Relaxation toward
equilibrium is also dissipative: information about the initial distribution is
lost. This mismatch is the main difficulty in simulating LBM on a quantum
computer, where operations are linear and reversible.

## Treatment of the nonlinear collision
Many quantum LBM approaches implement the collision step by interrupting the quantum
evolution. They measure the state, reconstruct enough classical information,
compute a new equilibrium, and prepare a fresh state. That can be useful for
proofs of concept, but every time step then comes with a large cost for measurement
and state preparation. Other approaches use larger linear embeddings, such as
Carleman-type constructions, but these can lead to deep circuits and demanding
resource requirements. We asked whether the collision step could instead be
reinterpreted in terms of operations that are native to a quantum computer.

Our approach treats the initial distribution as an out-of-equilibrium signal
that is denoised as it relaxes back toward equilibrium. In this interpretation,
the collision step implements the denoising process.

Geometrically, all equilibrium LBM populations form a high-dimensional smooth
surface, or *manifold*, inside the space of local population vectors. Each point
on this manifold corresponds to an equilibrium determined by a density $\rho$ and
velocity $\mathbf{u}$. After streaming, the local state generally moves away from
the equilibrium manifold. In classical LBM, collision pulls it back toward
equilibrium. Rather than compute this nonlinear relaxation directly, we
approximate the nearby equilibrium surface by its tangent space at a chosen
reference velocity $\hat{\mathbf{u}}$. We then model collision as an orthogonal
projection onto that tangent space.

More precisely, the quantum state stores the square roots of the particle
populations as amplitudes. Without going into the full encoding, the state
represents vectors of the form $\sqrt{\mathbf{f}} = (\sqrt{f_1}, \dots, \sqrt{f_q})$,
where $q$ is the number of discrete velocities. Vectors of the form
$\sqrt{\mathbf{f}^{\mathrm{eq}}(\rho,\mathbf{u})}$ describe the equilibrium manifold. At a
reference velocity $\hat{\mathbf{u}}$, we build a Jacobian $J$ whose columns are
the partial derivatives with respect to $\rho$ and $\mathbf{u}$. These columns
span the tangent space of the manifold at that point. The denoising collision operator
is the projector

$$
D(\hat{\mathbf{u}}) = J \left( J^\top J \right)^{-1} J^\top.
$$

As a projection onto this tangent space, the operator removes the components that
are orthogonal to it. We call it a
denoising operator because it filters out local non-equilibrium noise. In the
simplified picture below, the post-collision state
$\sqrt{\mathbf{f}^{\mathrm{col}}}$ lies on the tangent line at a reference point
on the manifold.

![Projection onto tangent space](/media/qlbm/projection.png)

## Results and outlook
In the rest of the paper, we analyze the properties and errors of this operator and
build a complete quantum algorithm around it. The collision operator is not unitary,
so we implement it through block encoding with an ancilla. The paper also
includes circuit implementations of multi-timestep LBM simulations with simple
boundary conditions.

The numerical experiments are encouraging, but they also point to an important
caveat: the results depend strongly on the reference velocity. The current
experiments show that a good $\hat{\mathbf{u}}$ can make the projection behave
like a useful collision operator, while a poor choice can visibly degrade the
simulation. One natural next step is to make $\hat{\mathbf{u}}$ depend on position
and time without making the circuit prohibitively deep. Another is to extend the
framework beyond the full-relaxation setting used here, allowing viscosity to be
tuned more flexibly.

A broader quantum-algorithmic problem comes from post-selection. Even if one
collision step succeeds with high probability, the probability of failure
accumulates over the steps. We show that standard oblivious amplitude amplification does
not solve this problem for an orthogonal projector. As a possible deterministic
route, we describe the use of double-bracket quantum algorithms to replace
post-selected projection with coherent evolution generated by $H = I - D$. This
is not yet an efficient recipe, but it points toward fully coherent,
multi-timestep quantum LBM.

For me, the main message is that nonlinear physics does not always have to enter
quantum algorithms through direct, sequential arithmetic. Sometimes we can use
the geometric structure imposed by the nonlinear dynamics. Here, we interpret
collision as denoising and approximate it with a projection.

The implementation is available on [GitHub](https://github.com/MyEntangled/denoise_qlbm),
with an archived version on [Zenodo](https://doi.org/10.5281/zenodo.19482608).
