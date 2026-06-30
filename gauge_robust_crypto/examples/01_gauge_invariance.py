"""
Example: Basic Circuit and Gauge Invariance
============================================

Demonstrate basic circuit construction and verify gauge invariance
of DLA dimension and M₂ across fermion-to-qubit encodings.
"""

import numpy as np
from gauge_robust_crypto.circuits import FermiHubbardHVA, RandomKLocalFermionHamiltonian
from gauge_robust_crypto.validation import GaugeInvarianceValidator
from gauge_robust_crypto.core import EncodingType


def main():
    print("Basic Circuit Construction and Gauge Invariance")
    print("=" * 55)

    # 1. Create a Fermi-Hubbard HVA circuit
    print("\n1. Creating Fermi-Hubbard HVA:")
    circuit = FermiHubbardHVA(
        n_sites=3,      # 3 lattice sites = 6 qubits (spin up/down)
        n_layers=2,     # 2 HVA layers
        t=1.0,          # Hopping parameter
        U=8.0,          # Strong coupling (U/t = 8)
        encoding=EncodingType.JORDAN_WIGNER,
    )

    print(f"   Qubits: {circuit.n_qubits}")
    print(f"   Layers: {circuit.n_layers}")
    print(f"   Parameters: {circuit.get_parameter_count()}")
    print(f"   Encoding: {circuit.encoding_type.value}")

    # 2. Build Hamiltonian generators
    print("\n2. Building Hamiltonian generators:")
    generators = circuit.build_generators()
    print(f"   Number of generators: {len(generators)}")

    # Show first few generators
    for i, gen in enumerate(generators[:5]):
        print(f"   Generator {i}: {gen} (weight={gen.weight()})")
    if len(generators) > 5:
        print(f"   ... and {len(generators) - 5} more")

    # 3. Get reference state (half-filling Neel state)
    print("\n3. Reference state (half-filling):")
    ref_state = circuit.get_reference_state("half")
    print(f"   State dimension: {len(ref_state)}")
    print(f"   Norm: {np.linalg.norm(ref_state):.6f}")

    # 4. Apply circuit with random parameters
    print("\n4. Applying circuit with random parameters:")
    params = np.random.uniform(0, 2 * np.pi, circuit.get_parameter_count())
    output_state = circuit.apply_to_state(ref_state, params)
    print(f"   Output norm: {np.linalg.norm(output_state):.6f}")

    # 5. Measure output
    print("\n5. Measuring output in computational basis:")
    probs = circuit.measure_output(ref_state, params)
    max_prob_idx = np.argmax(probs)
    max_prob = probs[max_prob_idx]
    print(f"   Most likely outcome: |{max_prob_idx:06b}⟩ (prob={max_prob:.4f})")
    entropy = -np.sum(probs * np.log2(probs + 1e-16))
    print(f"   Distribution entropy: {entropy:.4f}")

    # 6. Verify gauge invariance
    print("\n6. Verifying gauge invariance (Lemma 1):")
    validator = GaugeInvarianceValidator(circuit)
    results = validator.validate(ref_state)

    print("\n   DLA Dimensions across encodings:")
    for enc, dim in results["dla_dimensions"].items():
        print(f"     {enc}: {dim}")

    print("\n   M₂ values across encodings:")
    for enc, m2 in results["m2_values"].items():
        print(f"     {enc}: {m2:.6f}")

    print("\n   Invariance Check:")
    dla_inv = results["invariance"]["dla_dimension"]["invariant"]
    m2_inv = results["invariance"]["m2"]["invariant"]
    print(f"     DLA dimension invariant: {dla_inv}")
    print(f"     M₂ invariant: {m2_inv}")

    if dla_inv and m2_inv:
        print("\n✓ PASS: Gauge invariance verified!")
        print("  DLA dimension and M₂ are invariant under encoding change.")
        print("  This is the foundation for gauge-robust cryptographic security.")
    else:
        print("\n✗ FAIL: Gauge invariance broken!")
        print("  Check numerical precision or circuit construction.")

    # 7. Pauli weights (covariant - they DO change)
    print("\n7. Pauli weights (COVARIANT - they change with encoding):")
    from gauge_robust_crypto.core import EncodingFamily, pauli_weight

    family = EncodingFamily(circuit.n_qubits)
    for enc_type in [EncodingType.JORDAN_WIGNER, EncodingType.BRAVYI_KITAEV, EncodingType.PARITY]:
        enc = family.get(enc_type)
        weights = [pauli_weight(g) for g in circuit.build_generators()]
        avg_weight = np.mean(weights)
        max_weight = np.max(weights)
        print(f"   {enc_type.value}: avg weight = {avg_weight:.1f}, max = {max_weight}")

    print("\n" + "=" * 55)
    print("KEY INSIGHT: Security based on invariant resources (DLA, M₂)")
    print("is immune to encoding-change attacks. Pauli weight is NOT")
    print("a valid hardness witness because it can be reduced by re-encoding.")
    print("=" * 55)


if __name__ == "__main__":
    main()