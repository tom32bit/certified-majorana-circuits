#!/usr/bin/env python3
"""
Example 2: QC-OWF Construction and Evaluation

This example demonstrates how to build and evaluate a 
Quantum-Computable One-Way Function from a gauge-robust circuit.
"""

import numpy as np
from gauge_robust_crypto.circuits import FermiHubbardHVA
from gauge_robust_crypto.crypto import QuantumComputableOWF, generate_qc_owf_family


def main():
    print("=" * 60)
    print("Example 2: QC-OWF Construction and Evaluation")
    print("=" * 60)

    # Method 1: Using factory function
    print("\n--- Using Factory Function ---")
    from gauge_robust_crypto.circuits import CircuitFamily
    owf = generate_qc_owf_family(
        CircuitFamily.FERMI_HUBBARD_HVA,
        n_sites=4,
        n_layers=2,
        security_param=8,
        U=8.0,
    )

    print(f"Circuit: {owf.circuit.__class__.__name__}")
    print(f"Qubits: {owf.n_qubits}")
    print(f"Parameters: {owf.circuit.get_parameter_count()}")

    # Evaluate OWF on a classical input
    x = np.array([1, 0, 1, 0, 1, 0, 1, 0], dtype=np.uint8)
    print(f"\nInput x: {x}")

    # Probabilistic evaluation (quantum measurement)
    m1 = owf.evaluate(x)
    m2 = owf.evaluate(x)
    print(f"Probabilistic output 1: {m1}")
    print(f"Probabilistic output 2: {m2}")
    print(f"Same? {np.array_equal(m1, m2)} (expected: False due to quantum randomness)")

    # Deterministic evaluation (most likely outcome)
    m_det = owf.evaluate_deterministic(x)
    print(f"Deterministic output: {m_det}")

    # Security parameters
    params = owf.get_security_parameters()
    print(f"\nSecurity Parameters:")
    print(f"  Classical security: {params.classical_security_bits} bits")
    print(f"  Quantum security: {params.quantum_security_bits} bits")
    print(f"  DLA dimension: {params.dla_dimension}")
    print(f"  M₂ value: {params.m2_value:.4f}")

    # Method 2: Manual construction
    print("\n--- Manual Construction ---")
    circuit = FermiHubbardHVA(n_sites=4, n_layers=2, U=8.0)
    owf2 = QuantumComputableOWF(
        circuit=circuit,
        security_param=8,
        param_discretization_bits=32,
    )

    x2 = np.random.randint(0, 2, size=128, dtype=np.uint8)
    m = owf2.evaluate(x2)
    print(f"Input: {x2[:16]}... (128 bits)")
    print(f"Output: {m}")

    # Security game against classical adversary
    print("\n--- Security Game Simulation ---")
    
    # Simple classical adversary: just guesses random preimage
    def dummy_adversary(measurement):
        # Returns random guess - should fail
        return np.random.randint(0, 2, size=128, dtype=np.uint8)

    result = owf2.security_game_classical_adversary(dummy_adversary, n_trials=100)
    print(f"Trials: {result.details['trials']}")
    print(f"Wins: {result.details['wins']}")
    print(f"Success probability: {result.details['success_probability']:.4f}")

    return params


if __name__ == "__main__":
    main()