# Gauge-Robust Quantum Cryptography

**Certified Majorana random circuits: universality, anticoncentration, and one-way puzzles**

Reference implementation for the research program of Abdullah Al Shafin and S.M. Yousuf Iqbal Tomal (BRAC University). The full research document is [`gauge_robust_quantum_crypto_finalized.md`](gauge_robust_quantum_crypto_finalized.md) (Version 5.5).

> **Version 5.0 note.** The cryptographic layer was repaired after a full audit. The earlier
> claims that the "gauge floor" proves security, that "gauge-robustness" is a new security
> property, and that a 2-design gives a pseudorandom unitary have been **withdrawn**: the
> gauge floor is an upper bound on known simulators, re-encoding robustness is automatic,
> and 2-designs are not pseudorandom. Every security statement is now either proved or a
> proved reduction to a named, standard-form assumption. See §1 of the research
> document. **Version 5.1** adds a worst-to-average-case reduction (Theorem W2A, §7.2).
> **Version 5.2** adds a classical attack study (O6) and an internal audit of the main
> theorems, which corrected the explicit Khurana–Tomer puzzle (§7.2, §11.3). **Version 5.5**
> records an internal review of C1, C2, W2A and the attack study and fixes its findings,
> including a cost bound in the certificate (§7.7), post-selection attacks, and
> revised concrete sizes: `n ≥ 100` for 128-bit security (§7.2).

## What the code establishes

**Symmetry classification (exact).**
- The Fermi-Hubbard HVA conserves spin-resolved particle number. Its dynamical Lie algebra is therefore confined: `dim 𝔤 = 24 / 343 / 4658` at `n = 4 / 6 / 8`, against a proved bound of `35 / 399 / 4899`.
- A single Majorana degree is confined by fermion parity. Random Majorana ("SYK-type") circuits with mixed degree `{3, 4}` reach the full `su(2ⁿ)`.

**Constructive certification.**
- A polynomial-time certificate proves full `su(2ⁿ)` for each sampled key.
- The certificate is also a *compiler*: it turns every Pauli rotation into an exact product of the instance's own gates, with angles in `{kπ/8}`.
- Since v5.5 the certificate is **cost-bounded**: key generation also checks that every compiler Pauli rotation needs at most `8n⁴` generator rotations. Without this check, a few certified instances compile at enormous cost (up to `1.8·10⁶` rotations at `n = 5`). Cost-certified keys are universal at polynomial depth, and their output probabilities are `#P`-hard in the worst case.

**Average-case hardness (`crypto/worst_to_average.py`, v5.1).** Each gate is a Cayley transform, `e^{−iθh} = (1 − iuh)²/(1 + u²)` with `u = tan(θ/2)`, and `u` is Cauchy-distributed when `θ` is uniform. A worst-case circuit is embedded into a random certified instance through the compiler. Interpolating `u` toward a random instance then makes output probabilities ratios of known polynomials, and Berlekamp–Welch decoding recovers the worst case from an oracle that is correct only on average.
- **Theorem W2A:** computing output probabilities of `𝒞_B` exactly is `#P`-hard on average.
- **Corollary W2A-R:** the same holds for additive error `2^{−O(M log M)}`, where `M` is the number of rotations.

The code runs every step exactly. It recovers `p(0)` as the identical rational number through an oracle that is wrong on 10–20% of instances.

**Crypto layer (`crypto/puzzles.py`).** All three items use the certified sampling family `𝒞_B`: a random stabilizer input, certified Majorana rotations, and a random X-mask.
- **Exact anticoncentration.** The family has *exactly* Haar-random second and third moments, which proves anticoncentration.
- **`XHOGPuzzle`.** A classically-secure one-way puzzle, equivalent to an inefficient-verifier proof of quantumness. Correctness is proved; classical security reduces to XQUATH.
- **Khurana–Tomer route.** Under one standard-form average-case hardness conjecture (AH) plus `P^#P ⊄ (io)BQP/qpoly`, `𝒞_B` yields one-way puzzles secure against quantum adversaries, and hence quantum commitments without one-way functions. The puzzle is KT's next-bit puzzle on the size-mixture distribution of their Theorem 5.1 (`kt_theorem51_sample`). **`NextBitPuzzle`** is the simpler native variant; its security needs the separate Conjecture NAH.

**Collision identity (`validation/anticoncentration.py`).** For uniform-phase Pauli-rotation circuits, the average collision probability equals a Lagrangian-intersection statistic of random symplectic transvections. It is computable by GF(2) linear algebra far beyond statevector sizes; numerics reach `n = 48`.

**Attack study (`crypto/attacks.py`, v5.2–v5.5).** The structured classical attacks were emulated exactly at `n = 6–14`:
- Clifford rounding and near-Clifford simulation, costed by stabilizer extent, for continuous angles and the `q = 4` grid;
- near-Gaussian (fermionic) rounding and expansion;
- Pauli-path truncation;
- gate omission and patching;
- low-degree spoofers, including the LP optimum, and full-support samplers built from few-body correlators;
- post-selection: outputting the heaviest string under the attacker's own approximation (v5.5);
- Majorana and Pauli propagation against XQUATH, via exact Heisenberg-operator weights (Remark MP, v5.5).

A tensor-network contraction-order search (optional dependency `cotengra`) never beats contracting the network in circuit order, i.e. statevector simulation (v5.3).

Their decay laws are validated, and their costs are tabulated up to `n = 100`. All of them cost `2^{Θ(M)}` with `M = Θ(n⁴)` rotations per layer. Exact simulation (`≈ 2^{n}·M`) is therefore the best known attack.
- With post-selection, an exact simulator scores about `n ln 2 + γ` per circuit. It needs to break only about 1% of the puzzle's circuits.
- Breaking the XHOG puzzle then costs about `2^{87}` operations at `n = 60` and `2^{130}` at `n = 100` (`λ = 128`). We recommend `n ≥ 100` for 128-bit security against known attacks.
- A proved bound (Proposition FS) shows that samplers with fixed low-degree Fourier support fail. Samplers that post-process few-body correlators fall outside it.
- Caveat: one layer is `≈ 10⁸` CNOTs at `n = 100`, which is fault-tolerant scale.

**Encodings.** Jordan-Wigner, parity, Fenwick-tree Bravyi-Kitaev and ternary-tree encodings are all CAR-checked. Gauge invariance of `dim 𝔤` and `M₂` is verified by rebuilding circuits *natively* in each encoding; Pauli weight changes, as expected.

**Still conjectural:**
- the approximate average-case hardness conjecture (AH; relative error `1/poly`) and XQUATH;
- anticoncentration of the untwirled ensemble;
- pseudorandom-unitary security of keyed Family-B circuits.

The open items are listed in §11.1 of the research document.

## Installation

```bash
cd gauge_robust_crypto
pip install -e .          # numpy and scipy only
```

Requires Python ≥ 3.10.

## Quick start

```python
import numpy as np
from gauge_robust_crypto.circuits import RandomKLocalFermionHamiltonian
from gauge_robust_crypto.crypto import CertifiedSamplingFamily, XHOGPuzzle, collision_statistics
from gauge_robust_crypto.core import PauliString

# 1. Certified key generation: the instance carries a proof of full su(2^n) ...
c = RandomKLocalFermionHamiltonian.generate_certified(n_modes=6, seed=1)
ok, info = c.certify_universality()          # ... and an exact universality compiler
seq = c.compile_pauli_rotation(PauliString.from_string("XYZIIX"), np.pi / 8)
print(ok, info["max_gate_cost"], len(seq))   # exact gate sequence over the instance's own rotations

# 2. The certified sampling family C_B and its (exact) anticoncentration
fam = CertifiedSamplingFamily(6, n_layers=1, circuit=c)
rng = np.random.default_rng(0)
print(collision_statistics(fam, 200, rng))   # 2nd/3rd moments match Haar exactly in expectation

# 3. The k-circuit XHOG puzzle (classically-secure one-way puzzle / IV-PoQ)
pz = XHOGPuzzle(fam, b=1.5)
puzzle, key = pz.samp(rng)                   # quantum sampler (simulated here)
print(pz.ver(puzzle, key))                   # unbounded verifier: True
print(pz.correctness_error_bound())          # proven bound (Maurer's inequality)
print(pz.classical_soundness_threshold())    # under XQUATH: classical success < 1/b + delta (Theorem C1(ii))
```

Gauge invariance, rebuilt natively in each encoding:

```python
from gauge_robust_crypto.circuits import FermiHubbardHVA
from gauge_robust_crypto.core import EncodingType

h = FermiHubbardHVA(n_sites=2, n_layers=2, U=8.0)
encodings = [EncodingType.JORDAN_WIGNER, EncodingType.BRAVYI_KITAEV,
             EncodingType.PARITY, EncodingType.TERNARY_TREE]
res = h.verify_gauge_invariance(h.get_reference_state(), encodings)
print({k.value: (v["dla_dim"], round(v["m2"], 10), v["max_weight"]) for k, v in res.items()})
```

## Project structure

```
gauge_robust_crypto/
├── src/gauge_robust_crypto/
│   ├── core/
│   │   ├── encodings.py     # JW / parity / Bravyi-Kitaev / ternary-tree (CAR-checked), Pauli algebra, Lie closures
│   │   ├── pauli_fast.py    # O(2^n) statevector kernels for Pauli rotations
│   │   ├── stabilizer.py    # exact uniform random stabilizer states (3-design), preparation circuits,
│   │   │                    # Clifford+T gate lists
│   │   ├── dla.py           # dense / sparse DLA computation
│   │   └── magic.py         # stabilizer Rényi entropy M2
│   ├── circuits/
│   │   └── hamiltonian_families.py  # Fermi-Hubbard HVA (charge-sector DLA), random Majorana family,
│   │                                # DLA certificate, certified-universality compiler
│   ├── crypto/
│   │   ├── puzzles.py       # certified sampling family, XHOG puzzle, Khurana–Tomer next-bit puzzle
│   │   ├── worst_to_average.py  # Cayley path, Cauchy closeness, exact Berlekamp–Welch (Theorem W2A)
│   │   ├── attacks.py       # classical attack baselines, decay laws, cost model (O6)
│   │   └── primitives.py    # legacy single-output function, candidate (conjectural) PRU
│   ├── validation/
│   │   ├── anticoncentration.py  # collision identity, Pauli-mixing chain, transvection Monte Carlo
│   │   └── numerical.py          # gauge-invariance validation, scaling, necessary-condition diagnostics
│   └── utils/helpers.py
├── tests/test_all.py         # 135 tests (one needs the optional cotengra)
└── scripts/
    ├── reproduce_v5_numerics.py   # reproduces every v5.x number in the research document
    └── sync_notebook.py           # regenerates the Kaggle notebook from the sources
```

## Tests, numerics and the notebook

```bash
cd gauge_robust_crypto
pytest tests/                                   # 135 tests, ~70 s
python scripts/reproduce_v5_numerics.py         # all v5.x numbers (seeded; transvection part ~30 min)
python scripts/reproduce_v5_numerics.py --only w2a   # worst-to-average section (~2 min)
python scripts/reproduce_v5_numerics.py --only attacks   # attack study (~10 min; tensor-network part needs `pip install cotengra`)
python scripts/sync_notebook.py --check         # notebook in sync with the sources?
python scripts/sync_notebook.py                 # regenerate gauge_robust_crypto_kaggle.ipynb
```

[`gauge_robust_crypto_kaggle.ipynb`](gauge_robust_crypto_kaggle.ipynb) is self-contained: it writes the package to disk, runs the smoke tests and demonstrations, and optionally runs the heavy computations (exact `n=8` Hubbard DLA, test suite, validations).

## Research context

Builds on:
- the authors' *"The Encoding Gauge of Fermionic Variational Quantum Algorithms: Classical Simulability is Relative, Trainability is Invariant"*;
- Khurana & Tomer, *"Founding Quantum Cryptography on Quantum Advantage"* (arXiv:2409.15248);
- Morimae, Shirakawa & Yamakawa, *"Cryptographic Characterization of Quantum Advantage"* (arXiv:2410.00499);
- Aaronson & Gunn (XQUATH, arXiv:1910.12085);
- Bouland–Fefferman–Nirkhe–Vazirani and Movassagh (worst-to-average reductions; the Cayley path).

Closest prior work, against which the paper is positioned:
- Fermion Sampling (Oszmaniec et al., PRX Quantum 2022);
- Pauli Lie-algebra classification (Aguilar et al., arXiv:2408.00081).

Working title of the paper (research document §6.1): *"Certified Majorana Random Circuits: Universality, Anticoncentration, and One-Way Puzzles."*

## License

MIT License — see [LICENSE](LICENSE).

## Citation

```bibtex
@misc{shafin2026certified,
  title  = {Certified Majorana Random Circuits: Universality, Anticoncentration, and One-Way Puzzles},
  author = {Shafin, Abdullah Al and Tomal, S.M. Yousuf Iqbal},
  note   = {Research document v5.5 and reference implementation},
  year   = {2026}
}
```
