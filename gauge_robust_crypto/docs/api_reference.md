# API Reference

## Core Module

### Encodings

```python
from gauge_robust_crypto.core import (
    EncodingType,
    JordanWignerEncoding,
    BravyiKitaevEncoding,
    ParityEncoding,
    TernaryTreeEncoding,
    EncodingFamily,
    PauliString,
    CliffordUnitary,
)
```

#### EncodingType
Enumeration of standard fermion-to-qubit encodings:
- `JORDAN_WIGNER`: Weight O(n)
- `BRAVYI_KITAEV`: Weight O(log n)
- `BRAVYI_KITAEV_TREE`: Alternative BK implementation
- `PARITY`: Parity encoding
- `TERNARY_TREE`: Weight-optimal O(log n)

#### PauliString
Efficient symplectic representation of Pauli strings.
```python
pauli = PauliString.from_string("XIIZY")
pauli.weight()  # Pauli weight
pauli.commutes_with(other)  # Commutation check
pauli.to_matrix()  # Dense matrix representation
```

#### EncodingFamily
Collection of all standard encodings for a given number of modes.
```python
family = EncodingFamily(n_modes=4)
jw = family.get(EncodingType.JORDAN_WIGNER)
bk = family.get(EncodingType.BRAVYI_KITAEV)
```

### DLA (Dynamical Lie Algebra)

```python
from gauge_robust_crypto.core import (
    compute_dla_dimension,
    compute_dla_basis,
    is_su_algebra,
    DynamicalLieAlgebra,
    DLABasis,
    SparseDLASolver,
)
```

#### compute_dla_dimension
```python
dim = compute_dla_dimension(n_qubits, generators)
# generators: list of Hermitian matrices
```

#### is_su_algebra
Check if DLA equals su(2^n).

### Magic (Stabilizer Rényi Entropy)

```python
from gauge_robust_crypto.core import (
    compute_m2,
    compute_stabilizer_renyi_entropy,
    is_stabilizer_state,
    compute_magic_monotones,
    MagicResult,
)
```

#### compute_m2
```python
m2 = compute_m2(state, n_qubits)
# state: statevector or density matrix
```

## Circuits Module

### Fermi-Hubbard HVA

```python
from gauge_robust_crypto.circuits import FermiHubbardHVA

circuit = FermiHubbardHVA(
    n_sites=4,
    n_layers=2,
    t=1.0,
    U=8.0,  # Strong coupling
    encoding=EncodingType.JORDAN_WIGNER,
)

# Build generators
generators = circuit.build_generators()

# Get unitary
U = circuit.get_unitary(parameters)

# Apply to state
output = circuit.apply_to_state(reference_state, parameters)

# Reference states
state = circuit.get_reference_state("half")  # Half-filling Neel state
state = circuit.get_reference_state("empty")
state = circuit.get_reference_state("neel")
```

### Random k-local Hamiltonian

```python
from gauge_robust_crypto.circuits import RandomKLocalFermionHamiltonian

circuit = RandomKLocalFermionHamiltonian(
    n_modes=8,
    k_local=3,  # k >= 3 for su(2^n)
    n_layers=2,
    encoding=EncodingType.JORDAN_WIGNER,
    seed=42,
)

# Verify DLA = su(2^n)
is_su, dim = circuit.verify_dla_su()
```

### Analysis Functions

```python
from gauge_robust_crypto.circuits import analyze_circuit_family

analysis = analyze_circuit_family(circuit, reference_state)
# Returns: dla_dimension, m2_output, is_full_su, gauge_invariance, etc.
```

## Crypto Module

### QC-OWF (Quantum-Computable One-Way Function)

```python
from gauge_robust_crypto.crypto import (
    QuantumComputableOWF,
    generate_qc_owf_family,
    estimate_security_parameters,
)

# Create from circuit family
owf = generate_qc_owf_family(
    CircuitFamily.FERMI_HUBBARD_HVA,
    n_sites=4,
    n_layers=2,
    security_param=8,
    U=8.0,
)

# Evaluate OWF
x = np.array([1, 0, 1, 0, ...], dtype=np.uint8)
measurement = owf.evaluate(x)

# Deterministic variant (most likely outcome)
measurement = owf.evaluate_deterministic(x)

# Security parameters
params = owf.get_security_parameters()
# classical_security_bits, quantum_security_bits, dla_dimension, m2_value
```

### Gauge-Robust PRU

```python
from gauge_robust_crypto.crypto import (
    GaugeRobustPRU,
    generate_gauge_robust_pru,
)

pru = generate_gauge_robust_pru(
    CircuitFamily.FERMI_HUBBARD_HVA,
    n_sites=4,
    n_layers=2,
    key_length=128,
    U=8.0,
)

# Sample unitary
key = b"secret_key_16byt"
U = pru.sample_unitary(key)

# Apply to state
output = pru.apply_unitary(key, state)

# Security games
result = pru.security_game_distinguisher(distinguisher, n_queries=100)
result = pru.gauge_robustness_game(distinguisher, n_queries=100)
```

## Validation Module

### Gauge Invariance Validator

```python
from gauge_robust_crypto.validation import GaugeInvarianceValidator

validator = GaugeInvarianceValidator(circuit)
results = validator.validate(reference_state)
# Returns DLA and M₂ values for each encoding, plus invariance checks
```

### Scaling Analyzers

```python
from gauge_robust_crypto.validation import (
    DLAScalingAnalyzer,
    M2ScalingAnalyzer,
)

# DLA scaling with system size
dla_analyzer = DLAScalingAnalyzer(circuit_factory, max_qubits=20)
results = dla_analyzer.analyze(n_layers=2)
fit = dla_analyzer.fit_scaling(results)

# M₂ scaling with depth and system size
m2_analyzer = M2ScalingAnalyzer(circuit_factory, max_qubits=16)
results = m2_analyzer.analyze([1, 2, 3, 4], n_samples=10)
```

### Security Parameter Estimation

```python
from gauge_robust_crypto.validation import SecurityParameterEstimator

estimator = SecurityParameterEstimator(circuit_factory)
results = estimator.estimate_for_sizes([4, 6, 8, 10], n_layers=2)
min_qubits = estimator.find_minimum_qubits_for_security(
    target_classical_bits=128,
    target_quantum_bits=128,
)
```

### Full Numerical Validation

```python
from gauge_robust_crypto.validation import NumericalValidator

validator = NumericalValidator(circuit_factory, max_qubits=16)
report = validator.run_full_validation(n_layers=2, n_sites_list=[2, 3, 4, 5, 6])
validator.save_report(report, "validation_report.json")
```

## Utility Functions

```python
from gauge_robust_crypto.utils import (
    random_statevector,
    computational_basis_state,
    neel_state,
    hartree_fock_state,
    fidelity,
    trace_distance,
    haar_random_unitary,
    estimate_classical_simulation_cost,
    security_parameter_table,
    save_results,
    load_results,
)
```

## Command-Line Tools

```bash
# Run validation
grqc-validate --family fermi_hubbard --max-sites 12 --n-layers 2

# Analyze circuit
grqc-analyze compare --family hubbard --n-sites 4 --n-layers 2
grqc-analyze security-table --family hubbard --n-sites 4 6 8 10 --n-layers 2
grqc-analyze owf-demo --family hubbard --n-sites 4 --n-layers 2
grqc-analyze pru-demo --family hubbard --n-sites 4 --n-layers 2
```