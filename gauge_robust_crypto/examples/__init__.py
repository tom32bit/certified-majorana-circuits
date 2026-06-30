"""
Examples for Gauge-Robust Quantum Cryptography.

This package contains runnable examples demonstrating:
1. Basic circuit construction and gauge invariance
2. QC-OWF construction and evaluation
3. Gauge-Robust PRU construction
4. Security parameter estimation
5. Full validation suite
6. Encoding comparison
"""

from . import (
    basic_circuit,
    qc_owf,
    pru,
    security_estimation,
    full_validation,
    encoding_comparison,
)

__all__ = [
    "basic_circuit",
    "qc_owf",
    "pru",
    "security_estimation",
    "full_validation",
    "encoding_comparison",
]