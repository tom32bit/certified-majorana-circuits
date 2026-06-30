"""
Example: Security Parameter Estimation
======================================

Estimate concrete security parameters for different system sizes.
"""

import numpy as np
from gauge_robust_crypto.circuits import FermiHubbardHVA
from gauge_robust_crypto.validation import SecurityParameterEstimator


def main():
    print("Security Parameter Estimation")
    print("=" * 50)

    def hubbard_factory(n_sites, n_layers):
        return FermiHubbardHVA(
            n_sites=n_sites,
            n_layers=n_layers,
            U=8.0,  # Strong coupling
        )

    estimator = SecurityParameterEstimator(hubbard_factory)

    # Estimate for multiple system sizes
    print("\nEstimating security for n_sites = 2, 3, 4, 5, 6, 7, 8")
    results = estimator.estimate_for_sizes([2, 3, 4, 5, 6, 7, 8], n_layers=2)

    print("\nSecurity Parameters:")
    print("-" * 80)
    print(f"{'n_sites':<8} {'n_qubits':<10} {'DLA dim':<12} {'M₂':<8} {'Classical (bits)':<18} {'Quantum (bits)':<15}")
    print("-" * 80)
    for r in results:
        print(f"{r['n_sites']:<8} {r['n_qubits']:<10} {r['dla_dimension']:<12} {r['m2_value']:<8.2f} "
              f"{r['classical_security_bits']:<18} {r['quantum_security_bits']:<15}")

    # Find minimum qubits for target security
    print("\n" + "=" * 50)
    print("Finding minimum qubits for 128-bit security:")
    min_qubits = estimator.find_minimum_qubits_for_security(
        target_classical_bits=128,
        target_quantum_bits=128,
        max_sites=20,
    )
    print(f"Classical 128-bit: {min_qubits['min_qubits_classical']} qubits")
    print(f"Quantum 128-bit: {min_qubits['min_qubits_quantum']} qubits")

    # Also check 64-bit (NISK-friendly) and 256-bit
    for target in [64, 192, 256]:
        min_q = estimator.find_minimum_qubits_for_security(
            target_classical_bits=target,
            target_quantum_bits=target,
            max_sites=30,
        )
        print(f"  {target}-bit: classical={min_q['min_qubits_classical']} qubits, "
              f"quantum={min_q['min_qubits_quantum']} qubits")


if __name__ == "__main__":
    main()