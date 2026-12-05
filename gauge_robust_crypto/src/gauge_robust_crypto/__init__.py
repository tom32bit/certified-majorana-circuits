"""
Certified Majorana Circuits

Reference implementation for certified Majorana random circuits: symmetry
classification, the universality certificate and compiler, anticoncentration,
one-way puzzles, the worst-to-average reduction and the attack study.
"""

__version__ = "1.0.0"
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