#!/usr/bin/env python3
"""
Validation script for Gauge-Robust Quantum Cryptography.

Runs comprehensive numerical validation of gauge invariance,
DLA scaling, M₂ scaling, and security parameter estimation.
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
    run_hubbard_validation,
    run_random_k_local_validation,
    compare_encodings,
    NumericalValidator,
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run numerical validation for gauge-robust quantum cryptography"
    )
    parser.add_argument(
        "--family",
        type=str,
        choices=["fermi_hubbard", "random_klocal", "both"],
        default="both",
        help="Circuit family to validate",
    )
    parser.add_argument(
        "--max-sites",
        type=int,
        default=10,
        help="Maximum number of lattice sites for Fermi-Hubbard",
    )
    parser.add_argument(
        "--max-modes",
        type=int,
        default=10,
        help="Maximum number of fermionic modes for random k-local",
    )
    parser.add_argument(
        "--n-layers",
        type=int,
        default=2,
        help="Number of VQA layers",
    )
    parser.add_argument(
        "--t",
        type=float,
        default=1.0,
        help="Hopping parameter for Fermi-Hubbard",
    )
    parser.add_argument(
        "--U",
        type=float,
        default=8.0,
        help="Interaction strength for Fermi-Hubbard (strong coupling)",
    )
    parser.add_argument(
        "--k-local",
        type=int,
        default=3,
        help="Locality k for random k-local Hamiltonians",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="validation_results.json",
        help="Output file for results",
    )
    parser.add_argument(
        "--quick",
        action="store_true",
        help="Run quick validation (smaller system sizes)",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    print("=" * 70)
    print("GAUGE-ROBUST QUANTUM CRYPTOGRAPHY - NUMERICAL VALIDATION")
    print("=" * 70)

    all_results = {}

    if args.family in ["fermi_hubbard", "both"]:
        print("\n" + "=" * 70)
        print("VALIDATING FERMI-HUBBARD HVA")
        print("=" * 70)

        max_sites = 6 if args.quick else args.max_sites

        results = run_hubbard_validation(
            max_sites=max_sites,
            n_layers=args.n_layers,
            t=args.t,
            U=args.U,
        )
        all_results["fermi_hubbard"] = results

        # Save intermediate results
        with open(args.output.replace(".json", "_hubbard.json"), "w") as f:
            json.dump(results, f, indent=2, default=str)

    if args.family in ["random_klocal", "both"]:
        print("\n" + "=" * 70)
        print("VALIDATING RANDOM K-LOCAL HAMILTONIANS")
        print("=" * 70)

        max_modes = 6 if args.quick else args.max_modes

        results = run_random_k_local_validation(
            max_modes=max_modes,
            n_layers=args.n_layers,
            k_local=args.k_local,
        )
        all_results["random_klocal"] = results

        # Save intermediate results
        with open(args.output.replace(".json", "_klocal.json"), "w") as f:
            json.dump(results, f, indent=2, default=str)

    # Save combined results
    with open(args.output, "w") as f:
        json.dump(all_results, f, indent=2, default=str)

    print("\n" + "=" * 70)
    print("VALIDATION COMPLETE")
    print(f"Results saved to {args.output}")
    print("=" * 70)

    # Print summary
    if "fermi_hubbard" in all_results:
        summary = all_results["fermi_hubbard"].get("summary", {})
        print("\nFermi-Hubbard Summary:")
        for key, val in summary.items():
            print(f"  {key}: {val}")

    if "random_klocal" in all_results:
        summary = all_results["random_klocal"].get("summary", {})
        print("\nRandom k-local Summary:")
        for key, val in summary.items():
            print(f"  {key}: {val}")

    return 0


if __name__ == "__main__":
    sys.exit(main())