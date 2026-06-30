# Gauge-Robust Quantum Cryptography

**One-Way Functions and Pseudorandom Unitaries from Encoding-Invariant Quantum Resources**

This is the reference implementation for the research paper:
*"Gauge-Robust Quantum Cryptography: One-Way Functions and Pseudorandom Unitaries from Encoding-Invariant Quantum Resources"*

by Abdullah Al Shafin and S.M. Yousuf Iqbal Tomal, BRAC University.

## Overview

This library implements quantum cryptographic primitives whose security is grounded in **gauge-invariant quantum resources** from fermionic variational quantum algorithms (VQAs). The key innovation is **gauge-robustness**: security that is immune to representation-change attacks exploiting the Clifford-group symmetry of fermion-to-qubit encodings.

### Core Concepts

1. **Encoding Gauge**: The equivalence class of fermion-to-qubit encodings (Jordan-Wigner, Bravyi-Kitaev, etc.) related by Clifford unitaries.

2. **Gauge-Invariant Resources**:
   - **Dynamical Lie Algebra (DLA) dimension** `dim(𝔤)`: Controls expressivity and classical simulation cost
   - **Non-stabilizerness (magic) `M₂`**: Second stabilizer Rényi entropy

3. **Gauge Floor Theorem**: The encoding-optimized classical simulation cost is lower-bounded by `min(poly(dim(𝔤)), 2^{O(M₂)})`, independent of Pauli weight.

4. **Gauge-Robust Hardness**: A circuit family is gauge-robustly hard if it has large `dim(𝔤)` and large `M₂` in **all** encodings simultaneously.

### Cryptographic Primitives

1. **Quantum-Computable One-Way Functions (QC-OWFs)**: 
   - Evaluated by quantum VQA circuits
   - Classical input/output, quantum computation
   - Security against both classical and quantum adversaries
   - Dual hardness: gauge floor (classical) + 2-design inversion bound (quantum)

2. **Pseudorandom Unitaries (PRUs) with Gauge-Robustness**:
   - Keyed VQA circuits forming approximate 2-designs
   - Security holds even when adversary queries in re-encoded representations

### Circuit Families

1. **Fermi-Hubbard HVA**: Physically motivated, used in quantum chemistry
2. **Random k-local Hamiltonians**: Provably hard on average (k ≥ 3)

## Installation

```bash
git clone https://github.com/yourusername/gauge-robust-quantum-crypto.git
cd gauge-robust-quantum-crypto
pip install -e .
```

## Requirements

- Python 3.10+
- NumPy ≥ 1.24
- SciPy ≥ 1.10

## Quick Start

```python
from gauge_robust_crypto import (
    FermiHubbardHVA,
    RandomKLocalFermionHamiltonian,
    QuantumComputableOWF,
    GaugeRobustPRU,
    EncodingType,
)

# 1. Create a gauge-robust circuit family
circuit = FermiHubbardHVA(
    n_sites=4,           # 4 lattice sites = 8 qubits (spin up/down)
    n_layers=2,          # 2 HVA layers
    t=1.0,               # Hopping parameter
    U=8.0,               # Strong coupling regime
    encoding=EncodingType.JORDAN_WIGNER,
)

# 2. Verify gauge invariance of hardness witnesses
from gauge_robust_crypto.validation import GaugeInvarianceValidator

validator = GaugeInvarianceValidator(circuit)
reference_state = circuit.get_reference_state("half")
results = validator.validate(reference_state)

print(f"DLA invariant: {results['invariance']['dla_dimension']['invariant']}")
print(f"M₂ invariant: {results['invariance']['m2']['invariant']}")
print(f"DLA dimension: {results['dla_dimensions']}")
print(f"M₂ values: {results['m2_values']}")

# 3. Build a QC-OWF
owf = QuantumComputableOWF(circuit=circuit, security_param=8)

# Evaluate OWF
x = np.array([1, 0, 1, 0, 1, 0, 1, 0], dtype=np.uint8)
measurement = owf.evaluate(x)
print(f"OWF output: {measurement}")

# Get security parameters
params = owf.get_security_parameters()
print(f"Classical security: {params.classical_security_bits} bits")
print(f"Quantum security: {params.quantum_security_bits} bits")

# 4. Build a Gauge-Robust PRU
pru = GaugeRobustPRU(circuit=circuit, key_length=128)

# Sample unitary
key = b"my_secret_key_16"
U = pru.sample_unitary(key)
print(f"PRU unitary shape: {U.shape}")

# 5. Estimate security parameters for different system sizes
from gauge_robust_crypto.validation import SecurityParameterEstimator

def hubbard_factory(n_sites, n_layers):
    return FermiHubbardHVA(n_sites=n_sites, n_layers=n_layers, U=8.0)

estimator = SecurityParameterEstimator(hubbard_factory)
security_results = estimator.estimate_for_sizes([4, 6, 8, 10], n_layers=2)

for r in security_results:
    print(f"n={r['n_qubits']}: Classical {r['classical_security_bits']} bits, Quantum {r['quantum_security_bits']} bits")
```

## Project Structure

```
gauge_robust_crypto/
├── src/gauge_robust_crypto/
│   ├── core/           # Fundamental mathematical structures
│   │   ├── encodings.py    # Fermion-to-qubit encodings, encoding gauge
│   │   ├── dla.py          # Dynamical Lie algebra computation
│   │   └── magic.py        # Stabilizer Rényi entropy (M₂)
│   ├── circuits/       # Explicit circuit families
│   │   └── hamiltonian_families.py  # Fermi-Hubbard HVA, Random k-local
│   ├── crypto/         # Cryptographic primitives
│   │   └── primitives.py   # QC-OWF, PRU with gauge-robustness
│   ├── validation/     # Numerical validation tools
│   │   └── numerical.py    # Gauge invariance, scaling, security estimation
│   └── utils/          # Helper functions
│       └── helpers.py      # State prep, serialization, experiment grids
├── tests/              # Test suite
├── scripts/            # Command-line tools
└── docs/               # Documentation
```

## Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=gauge_robust_crypto

# Run specific test class
pytest tests/test_all.py::TestFermiHubbardHVA -v
```

## Numerical Validation

```bash
# Run full validation for Fermi-Hubbard HVA
python scripts/validate.py --family fermi_hubbard --max-sb --max-sites 12

# Run validation for random k-local
python scripts/validate.py --family random_klocal --max-modes 12
```

## Key Features

- **Gauge Invariance Verification**: Numerically verify Lemma 1 (DLA and M₂ invariance) across all standard encodings
- **DLA Computation**: Sparse Lie closure algorithm scaling to ~24 qubits
- **Magic Computation**: Exact M₂ for up to ~12 qubits, Monte Carlo for larger systems
- **Security Parameter Estimation**: Concrete bit-security estimates for classical and quantum adversaries
- **Extensible Design**: Easy to add new circuit families and encodings

## Research Context

This implementation corresponds to the paper:
> **Gauge-Robust Quantum Cryptography: One-Way Functions and Pseudorandom Unitaries from Encoding-Invariant Quantum Resources**
> 
> *Abdullah Al Shafin, S.M. Yousuf Iqbal Tomal*
> 
> *Department of Computer Science and Engineering, BRAC University*

Building on:
- *"The Encoding Gauge of Fermionic Variational Quantum Algorithms: Classical Simulability is Relative, Trainability is Invariant"*
- Kretschmer, Qian & Tal (STOC 2025): *"Quantum-Computable One-Way Functions Without One-Way Functions"*

## License

MIT License - see LICENSE file for details.

## Citation

If you use this code in your research, please cite:

```bibtex
@article{shafin2026gauge,
  title={Gauge-Robust Quantum Cryptography: One-Way Functions and Pseudorandom Unitaries from Encoding-Invariant Quantum Resources},
  author={Shafin, Abdullah Al and Tomal, S.M. Yousuf Iqbal},
  journal={arXiv preprint},
  year={2026}
}
```

## Contributing

This is a research reference implementation. For questions or collaborations, please contact the authors.