"""
Core module for Gauge-Robust Quantum Cryptography.

This package contains the fundamental mathematical structures:
- Fermion-to-qubit encodings and the encoding gauge
- Dynamical Lie Algebra (DLA) computation
- Stabilizer Rényi entropy (magic) computation
"""

from .encodings import (
    EncodingType,
    EncodingConfig,
    PauliString,
    PauliSum,
    FermionToQubitEncoding,
    JordanWignerEncoding,
    BravyiKitaevEncoding,
    BravyiKitaevTreeEncoding,
    ParityEncoding,
    TernaryTreeEncoding,
    EncodingFamily,
    CliffordUnitary,
    get_encoding,
    list_encodings,
    verify_lemma1_invariance,
    compute_dla_dimension_from_paulis,
    clifford_unitary_from_cnot_network,
    pauli_sum_from_terms,
    pauli_sum_bracket,
    pauli_sum_lie_closure,
    compute_dla_dimension_from_pauli_sums,
    pauli_sum_to_dense,
)

from .dla import (
    DLABasis,
    DynamicalLieAlgebra,
    SparseDLASolver,
    compute_dla_dimension,
    compute_dla_basis,
    is_su_algebra,
    pauli_weight,
    get_pauli_basis,
)

from .magic import (
    MagicResult,
    StabilizerRenyiEntropy,
    StabilizerRenyiEntropySparse,
    QuantumState,
    compute_m2,
    compute_stabilizer_renyi_entropy,
    is_stabilizer_state,
    compute_magic_monotones,
    pauli_expectation,
    stabilizer_rank,
)

__all__ = [
    # Encodings
    "EncodingType",
    "EncodingConfig",
    "PauliString",
    "PauliSum",
    "FermionToQubitEncoding",
    "JordanWignerEncoding",
    "BravyiKitaevEncoding",
    "BravyiKitaevTreeEncoding",
    "ParityEncoding",
    "TernaryTreeEncoding",
    "EncodingFamily",
    "CliffordUnitary",
    "get_encoding",
    "list_encodings",
    "verify_lemma1_invariance",
    "compute_dla_dimension_from_paulis",
    "clifford_unitary_from_cnot_network",
    "pauli_sum_from_terms",
    "pauli_sum_bracket",
    "pauli_sum_lie_closure",
    "compute_dla_dimension_from_pauli_sums",
    "pauli_sum_to_dense",
    # DLA
    "DLABasis",
    "DynamicalLieAlgebra",
    "SparseDLASolver",
    "compute_dla_dimension",
    "compute_dla_basis",
    "is_su_algebra",
    "pauli_weight",
    "get_pauli_basis",
    # Magic
    "MagicResult",
    "StabilizerRenyiEntropy",
    "StabilizerRenyiEntropySparse",
    "QuantumState",
    "compute_m2",
    "compute_stabilizer_renyi_entropy",
    "is_stabilizer_state",
    "compute_magic_monotones",
    "pauli_expectation",
    "stabilizer_rank",
]