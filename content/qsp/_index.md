Quantum signal processing (QSP) and the quantum singular value transformation (QSVT) apply a polynomial to a block-encoded matrix. The degree of the polynomial is the number of queries to the block encoding, so a better polynomial gives a shorter circuit. In this guide I collect the techniques that I know for finding one.

A polynomial can be better in three ways:

- **Lower degree.** The circuit needs fewer queries for the same error.
- **Higher success probability.** The circuit needs fewer repetitions or less amplitude amplification.
- **Easier phase factors.** The classical computation before the quantum circuit is faster and more stable.

<div class="box">

**A note on reading the pages.** Each page starts with a short introduction. A box with the key facts follows: what we gain, when the technique applies, and which access to the matrix it needs. The full explanation comes after the box, and some pages end with numerical results.

This guide is my reading of the literature. Remarks marked *my own analysis* are derivations that I made for the guide. Nobody has reviewed them, so please check them before you rely on them. If you find an error, I would be glad to hear about it.

</div>

**When an improvement is possible.** For a general sparse Hermitian matrix $A$, the best polynomial is already optimal up to a constant factor. Every quantum algorithm that estimates an entry of $f(A)$ needs at least about as many queries as the degree of this polynomial [@montanaro2024]. Each technique in this guide therefore uses some additional information. Examples are a gap in the spectrum, a state of low energy, a different access to the matrix, or an output that is only an expectation value.

**Where to start.** The [[primer|five-minute introduction]] explains QSP and the terms that I use, and it lists tutorials for a full introduction. A good first technique is the [[endpoint-principle|resolution near the endpoints]], because most quadratic improvements in the guide are based on it. The post [[post:matrix-inversion-through-the-stages|Matrix inversion through the five stages]] applies the guide to one problem.
