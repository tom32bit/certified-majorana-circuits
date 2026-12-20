# Certified Majorana Circuits

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25444906.svg)](https://doi.org/10.5281/zenodo.25444906)

**Certified Majorana random circuits: universality, anticoncentration, and one-way puzzles**

Reference implementation for the paper *Certified Majorana Random Circuits: Universality,
Anticoncentration, and One-Way Puzzles* by S. M. Yousuf Iqbal Tomal and Abdullah Al Shafin
(Department of Computer Science and Engineering, BRAC University). The numerical results of the paper
are reproduced by [`scripts/reproduce_numerics.py`](certified_majorana_circuits/scripts/reproduce_numerics.py)
and the test suite; section, theorem and table numbers below refer to the paper.

## What the code establishes

**Symmetry classification (Section III, Appendix D).**
- A single Majorana degree is confined: an even one by fermion parity, an odd one to about half of
  `su(2ⁿ)`. Random Majorana circuits with mixed degree `{3, 4}` reach the full `su(2ⁿ)`, except for
  rare flavour draws.
- For contrast, the Fermi-Hubbard Hamiltonian variational ansatz conserves spin-resolved particle
  number, so its dynamical Lie algebra is confined: `dim 𝔤 = 24 / 343 / 4658` at `n = 4 / 6 / 8`,
  against the proved bound `35 / 399 / 4899`.

**Constructive certification (Section IV).**
- A polynomial-time certificate proves full `su(2ⁿ)` for each instance.
- The certificate is also a *compiler*: it turns every Pauli rotation into an exact product of the
  instance's own gates, with angles in `{kπ/8}`.
- The certificate is cost-bounded: it also checks that every compiler Pauli rotation needs at most
  `8n⁴` generator rotations. Certified instances are therefore universal at polynomial depth, and
  their output probabilities are `#P`-hard in the worst case.
- Certified instances exist for every `n ≥ 5`, and a deterministic polynomial-time algorithm produces
  them (Corollary 15, `generate_deterministic`).

**Anticoncentration (Section V; `crypto/puzzles.py`, `validation/anticoncentration.py`).**
- The certified sampling family `𝒞_B` (random stabilizer input, certified Majorana rotations,
  random X-mask) has *exactly* Haar-random second and third moments, so it anticoncentrates by
  construction.
- For Pauli rotations with independent uniform phases, `2ⁿ` times the average collision probability equals a
  Lagrangian-intersection statistic of random symplectic transvections. It is computable by
  GF(2) linear algebra far beyond statevector sizes; the numerics reach `n = 48`.

**Average-case hardness (Section VI; `crypto/worst_to_average.py`).** Each gate is a Cayley
transform, `e^{−iθh} = (1 − iuh)²/(1 + u²)` with `u = tan(θ/2)`, and `u` is Cauchy-distributed
when `θ` is uniform. A worst-case circuit is embedded into a random certified instance through
the compiler; interpolating `u` toward a random instance makes output probabilities ratios of
known polynomials, and Berlekamp–Welch decoding recovers the worst case from an oracle that is
correct only on average.
- Theorem 25: computing output probabilities of `𝒞_B` exactly is `#P`-hard on average.
- Corollary 27: the same holds for additive error `2^{−O(M log M)}`, where `M` is the number of
  rotations, with the linear-programming decoder of Mathur and Kerenidis.

The code runs the exact reduction end to end on one-layer paths: it recovers `p(0)` as the identical
rational number through an oracle that corrupts each answer with probability 0.1 or 0.2.

**One-way puzzles (Section VII; `crypto/puzzles.py`).**
- `XHOGPuzzle`: a classically-secure one-way puzzle, equivalently an inefficient-verifier proof of
  quantumness. Correctness is proved; classical security rests on XQUATH (Theorem 33).
- Khurana–Tomer route (Theorem 36): under one standard-form average-case hardness conjecture (AH)
  and `P^#P/qpoly ⊄ ioBQP/qpoly`, `𝒞_B` yields one-way puzzles secure against quantum adversaries, and
  hence quantum bit commitments. The puzzle is Khurana and Tomer's next-bit puzzle on the
  distribution built in their Theorem 5.1 (`kt_theorem51_sample`). `NextBitPuzzle` is the simpler
  native variant; its security needs the separate assumption NAH (Remark 37).

**Classical attack study (Section VIII; `crypto/attacks.py`).** The structured classical attacks are
emulated exactly at `n = 6–14`:
- Clifford rounding and near-Clifford simulation, costed by stabilizer extent, for continuous
  angles and the `q = 4` grid;
- near-Gaussian (fermionic) rounding and expansion;
- truncated path expansions;
- gate omission and patching;
- low-degree spoofers, including the LP optimum, and full-support samplers built from few-body
  correlators;
- post-selection: outputting the heaviest string under the attacker's own approximation;
- Majorana and Pauli propagation against XQUATH, via exact Heisenberg-operator weights (Remark 41);
- a tensor-network contraction-order search (optional dependency `cotengra`), which finds no order
  cheaper than a direct statevector simulator.

Their decay laws are validated and their costs tabulated up to `n = 100`. All of them cost
`2^{Θ(M)}` with `M = Θ(n⁴)` rotations per layer, so exact simulation (`≈ 2ⁿ·M`) is the best known
attack.
- The generators are applied in a public random order. In a lexicographic order a simulator could fix
  output bits early and save 3.7 bits at `n = 100`; in a random order it saves less than 0.01 bit for
  `n ≥ 20` (`early_fixing_saving_bits`).
- With post-selection, an exact simulator scores about `n ln 2 + γ` per circuit and needs to break
  only about 1% of the puzzle's circuits.
- Breaking the XHOG puzzle then costs about `2^{87}` operations at `n = 60` and `2^{130}` at
  `n = 100` (`λ = 128`); we recommend `n ≥ 100` for 128-bit security against known attacks.
- Proposition 39 proves that samplers with fixed low-degree Fourier support fail. Samplers that
  post-process few-body correlators fall outside it.
- One layer is `≈ 10⁸` CNOTs at `n = 100`, which is fault-tolerant scale.

**Encodings (Section IX A, Appendix E).** Jordan–Wigner, parity, Fenwick-tree Bravyi–Kitaev and ternary-tree
encodings are all checked against the canonical anticommutation relations. Invariance of `dim 𝔤`
and `M₂` is verified by rebuilding circuits *natively* in each encoding; Pauli weight changes, as
expected.

**Conjectural:** the approximate average-case hardness conjecture (AH; relative error `1/poly`)
and XQUATH; anticoncentration of the native (untwirled) ensemble; pseudorandomness of keyed
Family-B circuits. Open problems are listed in Section IX D.

## Installation

```bash
cd certified_majorana_circuits
pip install -e .          # numpy and scipy only
```

Requires Python ≥ 3.10. The Python import name is `certified_majorana_circuits`.

## Quick start

```python
import numpy as np
from certified_majorana_circuits.circuits import RandomKLocalFermionHamiltonian
from certified_majorana_circuits.crypto import CertifiedSamplingFamily, XHOGPuzzle, collision_statistics
from certified_majorana_circuits.core import PauliString

# 1. Certified generation: the instance carries a proof of full su(2^n) ...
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
print(pz.classical_soundness_threshold())    # under XQUATH: classical success < 1/b + delta (Theorem 33)
```

Encoding invariance, with the circuit rebuilt natively in each encoding:

```python
from certified_majorana_circuits.circuits import FermiHubbardHVA
from certified_majorana_circuits.core import EncodingType

h = FermiHubbardHVA(n_sites=2, n_layers=2, U=8.0)
encodings = [EncodingType.JORDAN_WIGNER, EncodingType.BRAVYI_KITAEV,
             EncodingType.PARITY, EncodingType.TERNARY_TREE]
res = h.verify_gauge_invariance(h.get_reference_state(), encodings)
print({k.value: (v["dla_dim"], round(v["m2"], 10), v["max_weight"]) for k, v in res.items()})
```

## Project structure

```
certified_majorana_circuits/
├── src/certified_majorana_circuits/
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
│   │   ├── worst_to_average.py  # Cayley path, Cauchy closeness, exact Berlekamp–Welch (Theorem 25),
│   │   │                        # parameters of the robust version (Corollary 27)
│   │   └── attacks.py       # classical attack baselines, decay laws, cost model (Section VIII)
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
cd certified_majorana_circuits
pytest tests/                                          # 1-3 min
python scripts/reproduce_numerics.py                   # default sections (seeded; ~1 h)
python scripts/reproduce_numerics.py --only w2a        # worst-to-average reduction (~2 min)
python scripts/reproduce_numerics.py --only attacks    # attack study (~20 min; tensor-network part needs `pip install cotengra`)
python scripts/reproduce_numerics.py --only dla --slow # Lie closures of both families incl. n = 8 (~10 min)
python scripts/sync_notebook.py --check                # notebook in sync with the sources?
```

The sections `xhog` and `transvection` share one random stream and should be run together (the
default); the other sections can be run alone with the same results. `dla` runs only on request.
Table III of the paper maps each result to its script section and tests.

[`certified_majorana_circuits_kaggle.ipynb`](certified_majorana_circuits_kaggle.ipynb) is self-contained: it writes
the package to disk, runs smoke tests and demonstrations, and optionally runs the heavy
computations (exact `n = 8` Hubbard DLA, test suite, validations).

## Citation

Please cite the paper and this software; [`CITATION.cff`](CITATION.cff) has the software
metadata.

```bibtex
@misc{TomalShafin2026,
  author = {Tomal, S. M. Yousuf Iqbal and Shafin, Abdullah Al},
  title  = {Certified Majorana Random Circuits: Universality, Anticoncentration, and One-Way Puzzles},
  year   = {2026}
}
```

## License

MIT License — see [LICENSE](LICENSE).
