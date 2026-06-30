"""
Example: Comparing Encodings
============================

Compare Pauli weight, DLA dimension, and M₂ across different
fermion-to-qubit encodings for the same physical circuit.
"""

import numpy as np
from gauge_robust_crypto.circuits import FermiHubbardHVA, RandomKLocalFermionHamiltonian
from gauge_robust_crypto.validation import compare_encodings
from gauge_robust_crypto.core import EncodingType


def main():
    print("Encoding Comparison")
    print("=" * 50)

    # Test Fermi-Hubbard HVA
    print("\n1. Fermi-Hubbard HVA (n_sites=4, n_layers=2, U=8.0)")
    circuit = FermiHubbardHVA(n_sites=4, n_layers=2, U=8.0)
    state = circuit.get_reference_state("half")
    
    comparison = compare_encodings(circuit, state)
    
    print("\nResults:")
    print("-" * 70)
    print(f"{'Encoding':<20} {'DLA dim':<10} {'M₂':<8} {'Avg Weight':<12} {'Max Weight':<12}")
    print("-" * 70)
    for enc, data in comparison.items():
        if enc != "invariance_check":
            print(f"{enc:<20} {data['dla_dimension']:<10} {data['m2_value']:<8.4f} "
                  f"{data['avg_pauli_weight']:<12.2f} {data['max_pauli_weight']:<12}")
    
    print("\nInvariance Check:")
    inv = comparison["invariance_check"]
    print(f"  DLA invariant: {inv['dla_invariant']}")
    print(f"  M₂ invariant: {inv['m2_invariant']}")
    print(f"  DLA values: {inv['dla_values']}")
    print(f"  M₂ values: {[f'{v:.4f}' for v in inv['m2_values']]}")

    # Test Random k-local
    print("\n" + "=" * 50)
    print("2. Random k-local (n_modes=8, k=3, n_layers=1)")
    circuit2 = RandomKLocalFermionHamiltonian(n_modes=8, k_local=3, n_layers=1, seed=42)
    state2 = circuit2.get_reference_state()
    
    comparison2 = compare_encodings(circuit2, state2)
    
    print("\nResults:")
    print("-" * 70)
    print(f"{'Encoding':<20} {'DLA dim':<10} {'M₂':<8} {'Avg Weight':<12} {'Max Weight':<12}")
    print("-" * 70)
    for enc, data in comparison2.items():
        if enc != "invariance_check":
            print(f"{enc:<20} {data['dla_dimension']:<10} {data['m2_value']:<8.4f} "
                  f"{data['avg_pauli_weight']:<12.2f} {data['max_pauli_weight']:<12}")
    
    inv2 = comparison2["invariance_check"]
    print(f"\nInvariance: DLA={inv2['dla_invariant']}, M₂={inv2['m2_invariant']}")

    # Demonstrate Pauli weight difference
    print("\n" + "=" * 50)
    print("KEY INSIGHT: Pauli weight is COVARIANT (changes with encoding)")
    print("             DLA dimension and M₂ are INVARIANT (don't change)")
    print("=" * 50)


if __name__ == "__main__":
    main()