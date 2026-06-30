#!/usr/bin/env python3
"""
Analysis script for Gauge-Robust Quantum Cryptography.

Provides command-line tools for:
- Comparing encodings for a given circuit
- Analyzing a specific circuit family
- Generating security parameter tables
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from gauge_robust_crypto.circuits import (
    CircuitFamily,
    FermiHubbardHVA,
    RandomKLocalFermionHamiltonian,
)
from gauge_robust_crypto.validation import (
    compare_encodings,
    SecurityParameterEstimator,
)
from gauge_robust_crypto.crypto import (
    QuantumComputableOWF,
    GaugeRobustPRU,
    generate_qc_owf_family,
    generate_gauge_robust_pru,
)
from gauge_robust_crypto.utils import (
    security_parameter_table,
    estimate_classical_simulation_cost,
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Analyze gauge-robust quantum cryptographic constructions"
    )
    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Compare encodings
    compare_parser = subparsers.add_parser("compare", help="Compare encodings for a circuit")
    compare_parser.add_argument("--family", type=str, choices=["hubbard", "klocal"], required=True)
    compare_parser.add_argument("--n-sites", type=int, default=4)
    compare_parser.add_argument("--n-layers", type=int, default=2)
    compare_parser.add_argument("--U", type=float, default=8.0)
    compare_parser.add_argument("--k-local", type=int, default=3)
    compare_parser.add_argument("--output", type=str, default=None)

    # Security table
    table_parser = subparsers.add_parser("security-table", help="Generate security parameter table")
    table_parser.add_argument("--family", type=str, choices=["hubbard", "klocal"], required=True)
    table_parser.add_argument("--n-sites", type=int, nargs="+", default=[4, 6, 8, 10, 12])
    table_parser.add_argument("--n-layers", type=int, default=2)
    table_parser.add_argument("--U", type=float, default=8.0)
    table_parser.add_argument("--k-local", type=int, default=3)
    table_parser.add_argument("--output", type=str, default=None)

    # OWF demo
    owf_parser = subparsers.add_parser("owf-demo", help="Demonstrate QC-OWF evaluation")
    owf_parser.add_argument("--family", type=str, choices=["hubbard", "klocal"], default="hubbard")
    owf_parser.add_argument("--n-sites", type=int, default=4)
    owf_parser.add_argument("--n-layers", type=int, default=2)
    owf_parser.add_argument("--U", type=float, default=8.0)
    owf_parser.add_argument("--k-local", type=int, default=3)
    owf_parser.add_argument("--input", type=str, default=None, help="Input bitstring (e.g., 10101010)")

    # PRU demo
    pru_parser = subparsers.add_parser("pru-demo", help="Demonstrate PRU sampling")
    pru_parser.add_argument("--family", type=str, choices=["hubbard", "klocal"], default="hubbard")
    pru_parser.add_argument("--n-sites", type=int, default=4)
    pru_parser.add_argument("--n-layers", type=int, default=2)
    pru_parser.add_argument("--U", type=float, default=8.0)
    pru_parser.add_argument("--k-local", type=int, default=3)
    pru_parser.add_argument("--key", type=str, default="test_key_16byt")

    return parser.parse_args()


def create_circuit(args):
    """Create circuit based on arguments."""
    if args.family == "hubbard":
        return FermiHubbardHVA(
            n_sites=args.n_sites,
            n_layers=args.n_layers,
            U=args.U,
        )
    else:
        return RandomKLocalFermionHamiltonian(
            n_modes=args.n_sites,
            n_layers=args.n_layers,
            k_local=args.k_local,
            seed=42,
        )


def cmd_compare(args):
    """Compare encodings for a circuit."""
    circuit = create_circuit(args)
    state = circuit.get_reference_state("half")

    print(f"Comparing encodings for {args.family} (n_sites={args.n_sites}, n_layers={args.n_layers})")
    results = compare_encodings(circuit, state)

    print("\nResults:")
    for enc, data in results.items():
        if enc == "invariance_check":
            continue
        print(f"  {enc}:")
        print(f"    DLA dim: {data['dla_dimension']}")
        print(f"    M₂: {data['m2_value']:.4f}")
        print(f"    Avg Pauli weight: {data['avg_pauli_weight']:.2f}")

    print("\nInvariance Check:")
    inv = results["invariance_check"]
    print(f"  DLA invariant: {inv['dla_invariant']}")
    print(f"  M₂ invariant: {inv['m2_invariant']}")
    print(f"  DLA values: {inv['dla_values']}")
    print(f"  M₂ values: {inv['m2_values']}")

    if args.output:
        with open(args.output, "w") as f:
            json.dump(results, f, indent=2, default=str)
        print(f"\nResults saved to {args.output}")


def cmd_security_table(args):
    """Generate security parameter table."""
    def factory(n_sites, n_layers):
        if args.family == "hubbard":
            return FermiHubbardHVA(n_sites=n_sites, n_layers=n_layers, U=args.U)
        else:
            return RandomKLocalFermionHamiltonian(
                n_modes=n_sites, n_layers=n_layers, k_local=args.k_local, seed=42
            )

    estimator = SecurityParameterEstimator(factory)
    results = estimator.estimate_for_sizes(args.n_sites, args.n_layers)

    print(f"\nSecurity Parameter Table for {args.family}:")
    print(f"n_layers = {args.n_layers}")
    if args.family == "hubbard":
        print(f"U = {args.U}")
    else:
        print(f"k = {args.k_local}")
    print()

    table = security_parameter_table(
        n_qubits_range=[2 * n for n in args.n_sites],
        dla_dims={2 * r["n_sites"]: r["dla_dimension"] for r in results},
        m2_values={2 * r["n_sites"]: r["m2_value"] for r in results},
    )
    print(table)

    if args.output:
        with open(args.output, "w") as f:
            json.dump(results, f, indent=2, default=str)
        print(f"\nResults saved to {args.output}")


def cmd_owf_demo(args):
    """Demonstrate QC-OWF evaluation."""
    if args.family == "hubbard":
        owf = generate_qc_owf_family(
            CircuitFamily.FERMI_HUBBARD_HVA,
            n_sites=args.n_sites,
            n_layers=args.n_layers,
            security_param=2 * args.n_sites,
            U=args.U,
        )
    else:
        owf = generate_qc_owf_family(
            CircuitFamily.RANDOM_K_LOCAL,
            n_sites=args.n_sites,
            n_layers=args.n_layers,
            security_param=args.n_sites,
            k_local=args.k_local,
        )

    print(f"QC-OWF created with {owf.n_qubits} qubits")
    print(f"Circuit: {owf.circuit.__class__.__name__}")
    print(f"Parameters: {owf.circuit.get_parameter_count()}")

    # Parse input
    if args.input:
        x = np.array([int(b) for b in args.input], dtype=np.uint8)
    else:
        x = np.random.randint(0, 2, size=owf.circuit.get_parameter_count() * 32, dtype=np.uint8)
        print(f"Random input: {x[:32]}... (length {len(x)})")

    # Evaluate
    m = owf.evaluate(x)
    print(f"\nOWF Output (measurement): {m}")
    print(f"Output length: {len(m)} bits")

    # Deterministic version
    m_det = owf.evaluate_deterministic(x)
    print(f"Deterministic output: {m_det}")

    # Security parameters
    params = owf.get_security_parameters()
    print(f"\nSecurity Parameters:")
    print(f"  Classical security: {params.classical_security_bits} bits")
    print(f"  Quantum security: {params.quantum_security_bits} bits")
    print(f"  DLA dimension: {params.dla_dimension}")
    print(f"  M₂ value: {params.m2_value:.4f}")


def cmd_pru_demo(args):
    """Demonstrate PRU sampling."""
    if args.family == "hubbard":
        pru = generate_gauge_robust_pru(
            CircuitFamily.FERMI_HUBBARD_HVA,
            n_sites=args.n_sites,
            n_layers=args.n_layers,
            key_length=128,
            U=args.U,
        )
    else:
        pru = generate_gauge_robust_pru(
            CircuitFamily.RANDOM_K_LOCAL,
            n_sites=args.n_sites,
            n_layers=args.n_layers,
            key_length=128,
            k_local=args.k_local,
        )

    print(f"Gauge-Robust PRU created with {pru.n_qubits} qubits")
    print(f"Circuit: {pru.circuit.__class__.__name__}")
    print(f"Key length: {pru.key_length} bits")
    print(f"Circuit depth: {pru.circuit.n_layers}")

    # Parse key
    key_bytes = args.key.encode()
    key = key_bytes[:pru.key_length // 8]
    if len(key) < pru.key_length // 8:
        key = key.ljust(pru.key_length // 8, b'\0')

    # Sample unitary
    U = pru.sample_unitary(key)
    print(f"\nSampled unitary shape: {U.shape}")
    print(f"Is unitary: {np.allclose(U @ U.conj().T, np.eye(2**pru.n_qubits))}")

    # Apply to state
    state = np.zeros(2**pru.n_qubits, dtype=complex)
    state[0] = 1.0
    output = pru.apply_unitary(key, state)
    probs = np.abs(output) ** 2
    print(f"Output state entropy: {-np.sum(probs * np.log2(probs + 1e-16)):.4f}")

    # PRU parameters
    params = pru.get_pru_parameters()
    print(f"\nPRU Parameters:")
    for k, v in params.items():
        print(f"  {k}: {v}")


def main():
    args = parse_args()

    if args.command is None:
        print("Please specify a command. Use --help for options.")
        return 1

    commands = {
        "compare": cmd_compare,
        "security-table": cmd_security_table,
        "owf-demo": cmd_owf_demo,
        "pru-demo": cmd_pru_demo,
    }

    if args.command not in commands:
        print(f"Unknown command: {args.command}")
        return 1

    return commands[args.command](args)


if __name__ == "__main__":
    sys.exit(main())