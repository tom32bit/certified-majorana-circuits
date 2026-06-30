"""
Validation module for Gauge-Robust Quantum Cryptography.

This package contains numerical validation and security parameter estimation tools.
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
]