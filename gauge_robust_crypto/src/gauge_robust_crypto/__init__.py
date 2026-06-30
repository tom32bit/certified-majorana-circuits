"""
Gauge-Robust Quantum Cryptography

A research implementation of gauge-robust quantum cryptographic primitives
based on encoding-invariant quantum resources from fermionic VQAs.
"""

__version__ = "0.1.0"
__author__ = "Abdullah Al Shafin, S.M. Yousuf Iqbal Tomal"
__affiliation__ = "BRAC University"

from .core.encodings import (
    FermionToQubitEncoding,
    JordanWignerEncoding,
    BravyiKitaevEncoding,
    ParityEncoding,
    TernaryTreeEncoding,
    EncodingFamily,
    get_encoding,
    list_encodings,
)
from .core.dla import (
    DynamicalLieAlgebra,
    compute_dla_dimension,
    compute_dla_basis,
    is_su_algebra,
)
from .core.magic import (
    StabilizerRenyiEntropy,
    compute_m2,
    compute_stabilizer_renyi_entropy,
    is_stabilizer_state,
)

__all__ = [
    "FermionToQubitEncoding",
    "JordanWignerEncoding",
    "BravyiKitaevEncoding",
    "ParityEncoding",
    "TernaryTreeEncoding",
    "EncodingFamily",
    "get_encoding",
    "list_encodings",
    "DynamicalLieAlgebra",
    "compute_dla_dimension",
    "compute_dla_basis",
    "is_su_algebra",
    "StabilizerRenyiEntropy",
    "compute_m2",
    "compute_stabilizer_renyi_entropy",
    "is_stabilizer_state",
]