"""
Validation module for Gauge-Robust Quantum Cryptography.

This package contains numerical validation, necessary-condition diagnostics
and anticoncentration tools (collision identity, Pauli-mixing chain).
"""

from .numerical import (
    ValidationTask,
    ValidationResult,
    GaugeInvarianceValidator,
    DLAScalingAnalyzer,
    M2ScalingAnalyzer,
    SecurityParameterEstimator,
    NumericalValidator,
    run_hubbard_validation,
    run_random_k_local_validation,
    compare_encodings,
)
from .anticoncentration import (
    symplectic_generators,
    collision_exact_chain,
    collision_coin_enumeration,
    collision_transvection_mc,
    pauli_mixing_spectrum,
)

__all__ = [
    "ValidationTask",
    "ValidationResult",
    "GaugeInvarianceValidator",
    "DLAScalingAnalyzer",
    "M2ScalingAnalyzer",
    "SecurityParameterEstimator",
    "NumericalValidator",
    "run_hubbard_validation",
    "run_random_k_local_validation",
    "compare_encodings",
    "symplectic_generators",
    "collision_exact_chain",
    "collision_coin_enumeration",
    "collision_transvection_mc",
    "pauli_mixing_spectrum",
]
