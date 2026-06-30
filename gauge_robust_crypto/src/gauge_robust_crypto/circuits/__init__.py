"""
Circuit families for Gauge-Robust Quantum Cryptography.

This module implements the explicit circuit families:
1. Fermi-Hubbard Hamiltonian Variational Ansatz (HVA)
2. Random k-local Fermion Hamiltonians
"""

from .hamiltonian_families import (
    CircuitFamily,
    CircuitParameters,
    CircuitFamilyConfig,
    VQACircuit,
    FermiHubbardHVA,
    RandomKLocalFermionHamiltonian,
    analyze_circuit_family,
)

__all__ = [
    "CircuitFamily",
    "CircuitParameters",
    "CircuitFamilyConfig",
    "VQACircuit",
    "FermiHubbardHVA",
    "RandomKLocalFermionHamiltonian",
    "analyze_circuit_family",
]