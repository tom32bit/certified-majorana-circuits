"""
Utils module for Gauge-Robust Quantum Cryptography.

This package provides common utilities for state preparation,
random circuit generation, data serialization, and visualization.
"""

from .helpers import (
    random_statevector,
    computational_basis_state,
    neel_state,
    hartree_fock_state,
    random_product_state,
    pauli_expectation,
    fidelity,
    trace_distance,
    haar_random_unitary,
    approximate_2_design_unitary,
    serialize_state,
    deserialize_state,
    save_results,
    load_results,
    ExperimentConfig,
    run_experiment_grid,
    compute_statistics,
    format_results_table,
    estimate_classical_simulation_cost,
    security_parameter_table,
)

__all__ = [
    "random_statevector",
    "computational_basis_state",
    "neel_state",
    "hartree_fock_state",
    "random_product_state",
    "pauli_expectation",
    "fidelity",
    "trace_distance",
    "haar_random_unitary",
    "approximate_2_design_unitary",
    "serialize_state",
    "deserialize_state",
    "save_results",
    "load_results",
    "ExperimentConfig",
    "run_experiment_grid",
    "compute_statistics",
    "format_results_table",
    "estimate_classical_simulation_cost",
    "security_parameter_table",
]