#!/usr/bin/env python3
"""
Example 3: Gauge-Robust PRU Construction

This example demonstrates how to build a Pseudorandom Unitary
with gauge-robustness property.
"""

import numpy as np
from gauge_robust_crypto.circuits import FermiHubbardHVA
from gauge_robust_crypto.crypto import GaugeRobustPRU, generate_gauge_robust_pru


def main():
    print("=" * 60)
    print("Example 3: Gauge-Robust PRU")
    print("=" * 60)

    # Create PRU from Fermi-Hubbard HVA
    pru = generate_gauge_robust_pru(
        "fermi_hubbard_hva",
        n_sites=4,
        n_layers=2,
        key_length=128,
        U=8.0,
    )

    print(f"\nPRU Parameters:")
    params = pru.get_pru_parameters()
    for k, v in params.items():
        print(f"  {k}: {v}")

    # Sample unitaries from different keys
    key1 = b"secret_key_1_16b"
    key2 = b"secret_key_2_16b"

    print(f"\nSampling unitary from key 1...")
    U1 = pru.sample_unitary(key1)
    print(f"  Shape: {U1.shape}")
    print(f"  Is unitary: {np.allclose(U1 @ U1.conj().T, np.eye(256))}")

    print(f"\nSampling unitary from key 2...")
    U2 = pru.sample_unitary(key2)
    print(f"  Shape: {U2.shape}")

    # Check unitaries are different for different keys
    diff = np.linalg.norm(U1 - U2)
    print(f"\nDifference between U(key1) and U(key2): {diff:.4f}")
    print(f"Expected for independent Haar unitaries: ~{np.sqrt(2)*256:.1f}")

    # Apply to a quantum state
    print("\nApplying PRU to |0...0⟩ state...")
    state = np.zeros(256, dtype=complex)
    state[0] = 1.0

    output1 = pru.apply_unitary(key1, state)
    output2 = pru.apply_unitary(key2, state)

    # Output state entropies
    probs1 = np.abs(output1)**2
    probs2 = np.abs(output2)**2
    entropy1 = -np.sum(probs1 * np.log2(probs1 + 1e-16))
    entropy2 = -np.sum(probs2 * np.log2(probs2 + 1e-16))
    print(f"Output entropy (key1): {entropy1:.4f} (max = {np.log2(256):.4f})")
    print(f"Output entropy (key2): {entropy2:.4f}")

    # Demonstrate gauge-robustness conceptually
    print("\n--- Gauge-Robustness Concept ---")
    print("A standard PRU: security holds when adversary queries U_k")
    print("Gauge-Robust PRU: security holds even when adversary queries")
    print("  C_E U_k C_E† for ANY encoding E (Clifford conjugation)")
    print("")
    print("This is because DLA dimension and M₂ are invariant under")
    print("Clifford conjugation (Lemma 1 of encoding gauge paper).")
    print("The 2-design property is preserved in any encoding.")

    # PRU parameters
    print(f"\nPRU Parameters:")
    print(f"  Is 2-design depth: {params['is_2_design_depth']}")
    print(f"  Required depth for 2-design: {params['required_depth']}")
    print(f"  Current depth: {params['circuit_depth']}")

    return params


if __name__ == "__main__":
    main()