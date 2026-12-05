# Certified Majorana Circuits

**Certified Majorana random circuits: universality, anticoncentration, and one-way puzzles**

Reference implementation for the paper *Certified Majorana Random Circuits: Universality,
Anticoncentration, and One-Way Puzzles* by Abdullah Al Shafin and S. M. Yousuf Iqbal Tomal
(Department of Computer Science and Engineering, BRAC University). Every number in the paper is
reproduced by [`scripts/reproduce_numerics.py`](gauge_robust_crypto/scripts/reproduce_numerics.py);
section, theorem and table numbers below refer to the paper.

## What the code establishes

**Symmetry classification (Section 3).**
- The Fermi-Hubbard Hamiltonian variational ansatz conserves spin-resolved particle number, so
  its dynamical Lie algebra is confined: `dim 𝔤 = 24 / 343 / 4658` at `n = 4 / 6 / 8`, against
  the proved bound `35 / 399 / 4899`.
- A single Majorana degree is confined by fermion parity. Random Majorana ("SYK-type") circuits
  with mixed degree `{3, 4}` reach the full `su(2ⁿ)`.

**Constructive certification (Section 4).**
- A polynomial-time certificate proves full `su(2ⁿ)` for each sampled key.
- The certificate is also a *compiler*: it turns every Pauli rotation into an exact product of the
  instance's own gates, with angles in `{kπ/8}`.
- The certificate is cost-bounded: key generation also checks that every compiler Pauli rotation
  needs at most `8n⁴` generator rotations. Certified keys are therefore universal at polynomial
  depth, and their output probabilities are `#P`-hard in the worst case.

**Anticoncentration (Section 5; `crypto/puzzles.py`, `validation/anticoncentration.py`).**
- The certified sampling family `𝒞_B` (random stabilizer input, certified Majorana rotations,
  random X-mask) has *exactly* Haar-random second and third moments, which proves
  anticoncentration.
- For uniform-phase Pauli-rotation circuits, the average collision probability equals a
  Lagrangian-intersection statistic of random symplectic transvections. It is computable by
  GF(2) linear algebra far beyond statevector sizes; the numerics reach `n = 48`.

**Average-case hardness (Section 6; `crypto/worst_to_average.py`).** Each gate is a Cayley
transform, `e^{−iθh} = (1 − iuh)²/(1 + u²)` with `u = tan(θ/2)`, and `u` is Cauchy-distributed
when `θ` is uniform. A worst-case circuit is embedded into a random certified instance through
the compiler; interpolating `u` toward a random instance makes output probabilities ratios of
known polynomials, and Berlekamp–Welch decoding recovers the worst case from an oracle that is
correct only on average.
- Theorem 6.5: computing output probabilities of `𝒞_B` exactly is `#P`-hard on average.
- Corollary 6.6: the same holds for additive error `2^{−O(M log M)}`, where `M` is the number of
  rotations.

The code runs every step exactly: it recovers `p(0)` as the identical rational number through an
oracle that is wrong on 10–20% of instances.

**One-way puzzles (Section 7; `crypto/puzzles.py`).**
- `XHOGPuzzle`: a classically-secure one-way puzzle, equivalently an inefficient-verifier proof of
  quantumness. Correctness is proved; classical security reduces to XQUATH (Theorem 7.4).
- Khurana–Tomer route (Theorem 7.7): under one standard-form average-case hardness conjecture (AH)
  and `P^#P ⊄ (io)BQP/qpoly`, `𝒞_B` yields one-way puzzles secure against quantum adversaries, and
  hence quantum bit commitments. The puzzle is Khurana and Tomer's next-bit puzzle on the
  distribution built in their Theorem 5.1 (`kt_theorem51_sample`). `NextBitPuzzle` is the simpler
  native variant; its security needs the separate assumption NAH (Remark 7.8).

**Classical attack study (Section 8; `crypto/attacks.py`).** The structured classical attacks are
emulated exactly at `n = 6–14`:
- Clifford rounding and near-Clifford simulation, costed by stabilizer extent, for continuous
  angles and the `q = 4` grid;
- near-Gaussian (fermionic) rounding and expansion;
- Pauli-path truncation;
- gate omission and patching;
- low-degree spoofers, including the LP optimum, and full-support samplers built from few-body
  correlators;
- post-selection: outputting the heaviest string under the attacker's own approximation;
- Majorana and Pauli propagation against XQUATH, via exact Heisenberg-operator weights (Remark 8.3);
- a tensor-network contraction-order search (optional dependency `cotengra`), which never beats
  contracting in circuit order, i.e. statevector simulation.

Their decay laws are validated and their costs tabulated up to `n = 100`. All of them cost
`2^{Θ(M)}` with `M = Θ(n⁴)` rotations per layer, so exact simulation (`≈ 2ⁿ·M`) is the best known
attack.
- With post-selection, an exact simulator scores about `n ln 2 + γ` per circuit and needs to break
  only about 1% of the puzzle's circuits.
- Breaking the XHOG puzzle then costs about `2^{87}` operations at `n = 60` and `2^{130}` at
  `n = 100` (`λ = 128`); we recommend `n ≥ 100` for 128-bit security against known attacks.
- Proposition 8.1 proves that samplers with fixed low-degree Fourier support fail. Samplers that
  post-process few-body correlators fall outside it.
- One layer is `≈ 10⁸` CNOTs at `n = 100`, which is fault-tolerant scale.

**Encodings (Section 9.1).** Jordan–Wigner, parity, Fenwick-tree Bravyi–Kitaev and ternary-tree
encodings are all checked against the canonical anticommutation relations. Invariance of `dim 𝔤`
and `M₂` is verified by rebuilding circuits *natively* in each encoding; Pauli weight changes, as
expected.

**Conjectural:** the approximate average-case hardness conjecture (AH; relative error `1/poly`)
and XQUATH; anticoncentration of the native (untwirled) ensemble; pseudorandomness of keyed
Family-B circuits. Open problems are listed in Section 9.4.

## Installation

```bash
cd gauge_robust_crypto
pip install -e .          # numpy and scipy only
```

Requires Python ≥ 3.10. The Python import name is `gauge_robust_crypto`.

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

# 2. The certified sampling family C_B and its exact anticoncentration
fam = CertifiedSamplingFamily(6, n_layers=1, circuit=c)
rng = np.random.default_rng(0)
print(collision_statistics(fam, 200, rng))   # 2nd/3rd moments match Haar exactly in expectation

# 3. The k-circuit XHOG puzzle (classically-secure one-way puzzle / IV-PoQ)
pz = XHOGPuzzle(fam, b=1.5)
puzzle, key = pz.samp(rng)                   # quantum sampler (simulated here)
print(pz.ver(puzzle, key))                   # unbounded verifier: True
print(pz.correctness_error_bound())          # proven bound (Maurer's inequality)
print(pz.classical_soundness_threshold())    # under XQUATH: classical success < 1/b + delta (Theorem 7.4)
```

Encoding invariance, with the circuit rebuilt natively in each encoding:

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
│   │   ├── worst_to_average.py  # Cayley path, Cauchy closeness, exact Berlekamp–Welch (Theorem 6.5)
│   │   └── attacks.py       # classical attack baselines, decay laws, cost model (Section 8)
│   ├── validation/
│   │   ├── anticoncentration.py  # collision identity, Pauli-mixing chain, transvection Monte Carlo
│   │   └── numerical.py          # encoding-invariance validation, DLA and M2 scaling
│   └── utils/helpers.py
├── tests/test_all.py         # unit tests and machine checks of proof steps (one needs cotengra)
└── scripts/
    ├── reproduce_numerics.py   # reproduces the numerical results of the paper
    └── sync_notebook.py        # regenerates the Kaggle notebook from the sources
```

## Tests, numerics and the notebook

```bash
cd gauge_robust_crypto
pytest tests/                                          # ~70 s
python scripts/reproduce_numerics.py                   # default sections (seeded; ~45 min)
python scripts/reproduce_numerics.py --only w2a        # worst-to-average reduction (~2 min)
python scripts/reproduce_numerics.py --only attacks    # attack study (~10 min; tensor-network part needs `pip install cotengra`)
python scripts/reproduce_numerics.py --only dla --slow # Family-B closures incl. n = 8 (~12 min)
python scripts/sync_notebook.py --check                # notebook in sync with the sources?
```

The sections `chain`, `spectrum`, `universality`, `xhog` and `transvection` share one random
stream and should be run together (the default); `w2a` and `attacks` use their own streams.
Table B.1 of the paper maps each result to its script section and tests.

[`gauge_robust_crypto_kaggle.ipynb`](gauge_robust_crypto_kaggle.ipynb) is self-contained: it writes
the package to disk, runs smoke tests and demonstrations, and optionally runs the heavy
computations (exact `n = 8` Hubbard DLA, test suite, validations).

## Citation

Please cite the paper and this software; [`CITATION.cff`](CITATION.cff) has the software
metadata.

```bibtex
@misc{ShafinTomal2026,
  author = {Shafin, Abdullah Al and Tomal, S. M. Yousuf Iqbal},
  title  = {Certified Majorana Random Circuits: Universality, Anticoncentration, and One-Way Puzzles},
  year   = {2026}
}
```

## License

MIT License — see [LICENSE](LICENSE).
