"""
Example: Full Validation Suite
==============================

Run comprehensive numerical validation of gauge invariance,
DLA scaling, M₂ scaling, and security parameters.
"""

from gauge_robust_crypto.circuits import FermiHubbardHVA
from gauge_robust_crypto.validation import NumericalValidator


def main():
    print("Full Validation Suite for Fermi-Hubbard HVA")
    print("=" * 50)

    def hubbard_factory(n_sites, n_layers):
        return FermiHubbardHVA(
            n_sites=n_sites,
            n_layers=n_layers,
            U=8.0,
        )

    # Run validation for small system sizes (quick)
    print("\nRunning quick validation (n_sites = 2, 3, 4, 5, 6)...")
    validator = NumericalValidator(hubbard_factory, max_qubits=16)

    report = validator.run_full_validation(
        n_layers=2,
        n_sites_list=[2, 3, 4, 5, 6],
    )

    # Save full report
    validator.save_report(report, "validation_report.json")
    print("\nReport saved to validation_report.json")

    # Print summary
    summary = report["summary"]
    print("\n" + "=" * 50)
    print("VALIDATION SUMMARY")
    print("=" * 50)
    for key, val in summary.items():
        print(f"  {key}: {val}")

    # Key findings
    print("\n" + "=" * 50)
    print("KEY FINDINGS")
    print("=" * 50)
    if summary.get("gauge_invariant_dla"):
        print("✓ DLA dimension is gauge-invariant")
    else:
        print("✗ DLA dimension is NOT gauge-invariant")

    if summary.get("gauge_invariant_m2"):
        print("✓ M₂ is gauge-invariant")
    else:
        print("✗ M₂ is NOT gauge-invariant")

    if summary.get("achieves_full_su"):
        print("✓ Circuit family achieves full su(2ⁿ) at some sizes")
    else:
        print("⚠ Circuit family does not achieve full su(2ⁿ) at tested sizes")

    print(f"\nClassical security (128-bit): {summary.get('security_128_classical_qubits', 'N/A')} qubits")
    print(f"Quantum security (128-bit): {summary.get('security_128_quantum_qubits', 'N/A')} qubits")


if __name__ == "__main__":
    main()