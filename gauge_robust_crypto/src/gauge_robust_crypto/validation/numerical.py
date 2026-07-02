"""
Numerical Validation and Security Parameter Estimation.

This module provides tools for:
1. Validating gauge invariance of DLA dimension and M₂
2. Computing security parameters for circuit families
3. Numerical experiments to support the average-case hardness assumption
4. Benchmarking circuit families at different system sizes
"""

from __future__ import annotations

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Union, Callable, Any
from enum import Enum
import json
import time
from pathlib import Path

from ..core import (
    EncodingType,
    EncodingFamily,
    JordanWignerEncoding,
    CliffordUnitary,
    compute_m2,
)
from ..core.encodings import _unpack_pauli
from ..circuits import (
    VQACircuit,
    FermiHubbardHVA,
    RandomKLocalFermionHamiltonian,
    analyze_circuit_family,
)


# Hard ceiling on system size for *exact* statevector validation. Beyond this,
# building the 2^n x 2^n unitary and enumerating 4^n Paulis for exact magic is
# infeasible (and unbounded loops here are what cause out-of-memory crashes).
# Exact validation is meant to confirm the small-n trends; cryptographic-scale
# parameters are extrapolated, not brute-forced.
#
# This is deliberately conservative (n=6, i.e. n_sites<=3 for Fermi-Hubbard):
# the CORRECT Hubbard DLA requires the grouped-generator (PauliSum) closure,
# which is far more expensive than the single-Pauli closure used for the
# random k-local family -- measured runtimes: n=4 ~0.1s, n=6 ~50s, n=8 >900s
# (still climbing when capped). Raise this only if you are prepared for
# minutes-to-hours of runtime at n=8+; the random k-local family alone is
# cheap up to much larger n if you want to push that family further.
MAX_EXACT_QUBITS = 6


class ValidationTask(Enum):
    """Types of validation tasks."""

    GAUGE_INVARIANCE = "gauge_invariance"
    DLA_SCALING = "dla_scaling"
    M2_SCALING = "m2_scaling"
    SECURITY_PARAMETERS = "security_parameters"
    FULL_ANALYSIS = "full_analysis"


@dataclass
class ValidationResult:
    """Result of a validation task."""

    task: ValidationTask
    circuit_family: str
    n_qubits: int
    n_layers: int
    encoding: EncodingType
    success: bool
    data: Dict[str, Any]
    runtime_seconds: float
    error_message: Optional[str] = None


class GaugeInvarianceValidator:
    """
    Validate gauge invariance of DLA dimension and M₂ across encodings.

    Implements the numerical verification of Lemma 1 from the encoding gauge paper:
    - dim(𝔤) is invariant under Clifford conjugation
    - M₂ is invariant under Clifford conjugation
    """

    def __init__(self, circuit: VQACircuit):
        self.circuit = circuit

    def validate(self, reference_state: np.ndarray, encodings: Optional[List[EncodingType]] = None) -> Dict[str, Any]:
        """
        Validate gauge invariance for a given circuit and reference state.

        Delegates to ``circuit.verify_gauge_invariance()``, the single source
        of truth for this check: it dispatches between the fast symbolic
        Clifford-conjugation path (singleton generators) and the exact dense
        conjugation path (grouped generators, e.g. Fermi-Hubbard HVA), which
        matters for correctness -- see ``VQACircuit.verify_gauge_invariance``.

        Returns:
            Dictionary with validation results
        """
        if encodings is None:
            encodings = [
                EncodingType.JORDAN_WIGNER,
                EncodingType.BRAVYI_KITAEV,
                EncodingType.PARITY,
                EncodingType.TERNARY_TREE,
            ]

        results = {
            "n_qubits": self.circuit.n_qubits,
            "n_layers": self.circuit.n_layers,
            "encodings_tested": [e.value for e in encodings],
            "dla_dimensions": {},
            "m2_values": {},
            "invariance": {},
        }

        gauge_results = self.circuit.verify_gauge_invariance(reference_state, encodings)
        for enc_type in encodings:
            results["dla_dimensions"][enc_type.value] = gauge_results[enc_type]["dla_dim"]
            results["m2_values"][enc_type.value] = gauge_results[enc_type]["m2"]

        # Check invariance
        dla_dims = list(results["dla_dimensions"].values())
        m2_vals = list(results["m2_values"].values())

        results["invariance"]["dla_dimension"] = {
            "invariant": len(set(dla_dims)) == 1,
            "values": dla_dims,
            "variance": np.var(dla_dims) if len(dla_dims) > 1 else 0,
        }

        # M₂ may have small numerical differences
        m2_rounded = [round(v, 10) for v in m2_vals]
        results["invariance"]["m2"] = {
            "invariant": len(set(m2_rounded)) == 1,
            "values": m2_vals,
            "max_diff": max(m2_vals) - min(m2_vals) if m2_vals else 0,
        }

        return results


class DLAScalingAnalyzer:
    """
    Analyze DLA dimension scaling with system size.

    Fermi-Hubbard HVA conserves spin-up/spin-down particle number separately,
    so its DLA is PROVABLY confined to a symmetry sector and cannot reach
    su(2^n) (see ``FermiHubbardHVA.symmetry_dla_upper_bound``); exact data at
    n=4,6 (24/35, 343/399) shows it is not even a fixed fraction of that bound.
    For the random k-local family with mixed Majorana degree (default), DLA
    reaches the full su(2^n) exactly at every tested size (n=5,6,7,8).
    """

    def __init__(
        self,
        circuit_factory: Callable[[int, int], VQACircuit],
        max_qubits: int = 20,
        step: int = 1,
    ):
        """
        Args:
            circuit_factory: (size_param, n_layers) -> VQACircuit. size_param is
                whatever the family's constructor calls its first argument
                (n_sites for Fermi-Hubbard, n_modes for random k-local) -- its
                relationship to n_qubits is family-dependent and NOT assumed
                here; we read the real ``circuit.n_qubits`` after construction.
            max_qubits: stop once a constructed circuit's n_qubits exceeds this.
            step: increment of size_param between successive circuits (NOT an
                n_qubits step -- families differ in qubits-per-size_param).
        """
        self.circuit_factory = circuit_factory
        self.max_qubits = max_qubits
        self.step = step

    def analyze(self, n_layers: int = 2) -> List[Dict[str, Any]]:
        """
        Analyze DLA scaling across system sizes.

        Returns:
            List of results for each system size
        """
        results = []
        size_param = 2
        while True:
            circuit = self.circuit_factory(size_param, n_layers)
            n_qubits = circuit.n_qubits
            if n_qubits > self.max_qubits or n_qubits > MAX_EXACT_QUBITS:
                break

            try:
                start = time.time()
                dla_dim = circuit.compute_dla_dimension()
                runtime = time.time() - start

                full_su = 4**n_qubits - 1
                result = {
                    "n_qubits": n_qubits,
                    "dla_dimension": dla_dim,
                    "full_su_dimension": full_su,
                    "is_full_su": dla_dim == full_su,
                    "ratio": dla_dim / full_su if full_su > 0 else 0,
                    "runtime_seconds": runtime,
                }
                results.append(result)
                print(f"n={n_qubits}: DLA dim = {dla_dim} / {full_su} = {dla_dim/full_su:.4f}")

            except Exception as e:
                print(f"Error at n={n_qubits}: {e}")
                results.append({
                    "n_qubits": n_qubits,
                    "error": str(e),
                })

            size_param += self.step

        return results

    def fit_scaling(self, results: List[Dict[str, Any]]) -> Dict[str, float]:
        """Fit scaling law to DLA dimension data."""
        valid = [r for r in results if "dla_dimension" in r and r["dla_dimension"] > 0]
        if len(valid) < 3:
            return {}

        n_qubits = np.array([r["n_qubits"] for r in valid])
        log_dim = np.log2(np.array([r["dla_dimension"] for r in valid]))

        # Fit polynomial in n
        coeffs = np.polyfit(n_qubits, log_dim, deg=2)
        return {
            "poly_coeffs": coeffs.tolist(),
            "scaling_exponent": coeffs[0],
            "linear_coeff": coeffs[1],
            "const_coeff": coeffs[2],
        }


class M2ScalingAnalyzer:
    """Analyze M₂ (magic) scaling with system size and circuit depth."""

    def __init__(
        self,
        circuit_factory: Callable[[int, int], VQACircuit],
        max_qubits: int = 16,
        step: int = 1,
    ):
        """See ``DLAScalingAnalyzer.__init__`` for the meaning of
        ``size_param`` / ``step`` (family-agnostic: n_qubits is read from the
        constructed circuit, not assumed from the size parameter)."""
        self.circuit_factory = circuit_factory
        self.max_qubits = max_qubits
        self.step = step

    def analyze(
        self,
        n_layers_list: List[int],
        n_samples: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Analyze M₂ scaling for different depths and system sizes.

        Returns:
            List of results
        """
        results = []
        size_param = 2
        while True:
            probe_circuit = self.circuit_factory(size_param, n_layers_list[0])
            n_qubits = probe_circuit.n_qubits
            if n_qubits > self.max_qubits or n_qubits > MAX_EXACT_QUBITS:
                break

            for n_layers in n_layers_list:
                circuit = self.circuit_factory(size_param, n_layers)
                reference_state = circuit.get_reference_state()

                m2_values = []
                for _ in range(n_samples):
                    # Random parameters
                    params = np.random.uniform(0, 2 * np.pi, circuit.get_parameter_count())
                    output = circuit.apply_to_state(reference_state, params)
                    m2 = compute_m2(output, n_qubits)
                    m2_values.append(m2)

                results.append({
                    "n_qubits": n_qubits,
                    "n_layers": n_layers,
                    "m2_mean": float(np.mean(m2_values)),
                    "m2_std": float(np.std(m2_values)),
                    "m2_min": float(np.min(m2_values)),
                    "m2_max": float(np.max(m2_values)),
                    "max_m2": n_qubits,
                    "ratio_to_max": float(np.mean(m2_values) / n_qubits),
                })
                print(f"n={n_qubits}, L={n_layers}: M2 = {np.mean(m2_values):.3f} +/- {np.std(m2_values):.3f}")

            size_param += self.step

        return results


class SecurityParameterEstimator:
    """
    Estimate concrete security parameters for circuit families.

    Computes:
    - Classical security from gauge floor (DLA dim, M₂)
    - Quantum security from 2-design inversion bound
    - Required n for target security levels
    """

    SECURITY_LEVELS = [64, 128, 192, 256]

    def __init__(self, circuit_factory: Callable[[int, int], VQACircuit]):
        self.circuit_factory = circuit_factory

    def estimate_for_sizes(
        self,
        n_sites_list: List[int],
        n_layers: int,
    ) -> List[Dict[str, Any]]:
        """
        Estimate security parameters for multiple system sizes.

        Returns:
            List of security parameter estimates
        """
        results = []
        for n_sites in n_sites_list:
            circuit = self.circuit_factory(n_sites, n_layers)
            reference_state = circuit.get_reference_state()

            # Analyze circuit. Gauge invariance is skipped here (expensive per
            # size for grouped generators) -- it is checked once elsewhere
            # (GaugeInvarianceValidator / run_full_validation) at a fixed size.
            analysis = analyze_circuit_family(circuit, reference_state, check_gauge_invariance=False)

            # Estimate required n for target security levels
            dla_dim = analysis["dla_dimension"]
            m2 = analysis["m2_output"]
            classical_cost = min(dla_dim, 2**int(m2))

            # Classical security (applies regardless of full_su)
            classical_bits = int(np.log2(classical_cost)) if classical_cost > 0 else 0

            # Quantum security: only claimed when dim(g) reaches the full
            # su(2^n) -- a symmetry-restricted circuit (e.g. Fermi-Hubbard HVA)
            # cannot approximate a full-space Haar design at any depth.
            quantum_applicable = analysis["is_full_su"]
            quantum_bits = circuit.n_qubits // 2 if quantum_applicable else None

            # Required qubits for each security level (only meaningful when a
            # full-su(2^n) family is assumed to be used)
            required_qubits = {}
            for level in self.SECURITY_LEVELS:
                required_qubits[f"classical_{level}bit"] = max(2 * level, int(2**level))  # Approximate
                required_qubits[f"quantum_{level}bit"] = 2 * level

            result = {
                "n_sites": n_sites,
                "n_qubits": circuit.n_qubits,
                "n_layers": n_layers,
                "dla_dimension": dla_dim,
                "m2_value": m2,
                "classical_security_bits": classical_bits,
                "quantum_security_applicable": quantum_applicable,
                "quantum_security_bits": quantum_bits,
                "classical_cost_estimate": int(classical_cost),
                "quantum_inversion_bound": 2**quantum_bits if quantum_bits is not None else None,
                "required_qubits": required_qubits,
                "is_full_su": analysis["is_full_su"],
                "gauge_invariant": analysis["gauge_invariant_dla"] and analysis["gauge_invariant_m2"],
            }
            results.append(result)

            qbits_str = str(quantum_bits) if quantum_bits is not None else "N/A (not full su(2^n))"
            print(f"n={circuit.n_qubits}: Classical {classical_bits} bits, Quantum {qbits_str}")

        return results

    def find_minimum_qubits_for_security(
        self,
        target_classical_bits: int = 128,
        target_quantum_bits: int = 128,
        max_sites: int = MAX_EXACT_QUBITS // 2,
    ) -> Dict[str, int]:
        """
        Find minimum system size (within the exactly-simulable range) to achieve
        the target security level.

        Note: exact simulation only reaches ~MAX_EXACT_QUBITS qubits, far below
        cryptographic sizes, so this typically returns -1 (target not reached in
        range). It is a sanity scan, not a route to cryptographic parameters.

        Returns:
            Dictionary with minimum qubits for classical and quantum security
        """
        min_classical = None
        min_quantum = None

        # Never exceed the exact-simulation ceiling (prevents 2^n memory blow-up).
        max_sites = min(max_sites, MAX_EXACT_QUBITS // 2)

        for n_sites in range(2, max_sites + 1):
            circuit = self.circuit_factory(n_sites, 2)
            if circuit.n_qubits > MAX_EXACT_QUBITS:
                break
            reference_state = circuit.get_reference_state()
            analysis = analyze_circuit_family(circuit, reference_state, check_gauge_invariance=False)

            dla_dim = analysis["dla_dimension"]
            m2 = analysis["m2_output"]
            classical_cost = min(dla_dim, 2**int(m2))
            classical_bits = int(np.log2(classical_cost)) if classical_cost > 0 else 0
            # Quantum security only applies when dim(g) = su(2^n) (see estimate_for_sizes).
            quantum_bits = circuit.n_qubits // 2 if analysis["is_full_su"] else None

            if min_classical is None and classical_bits >= target_classical_bits:
                min_classical = circuit.n_qubits
            if min_quantum is None and quantum_bits is not None and quantum_bits >= target_quantum_bits:
                min_quantum = circuit.n_qubits

            if min_classical is not None and min_quantum is not None:
                break

        return {
            "min_qubits_classical": min_classical or -1,
            "min_qubits_quantum": min_quantum or -1,
            "target_classical_bits": target_classical_bits,
            "target_quantum_bits": target_quantum_bits,
        }


class NumericalValidator:
    """
    Comprehensive numerical validation suite.

    Runs all validation tasks and produces a complete report.
    """

    def __init__(
        self,
        circuit_factory: Callable[[int, int], VQACircuit],
        max_qubits: int = 16,
    ):
        self.circuit_factory = circuit_factory
        self.max_qubits = max_qubits

    def run_full_validation(
        self,
        n_layers: int = 2,
        n_sites_list: Optional[List[int]] = None,
    ) -> Dict[str, Any]:
        """
        Run complete validation suite.

        Returns:
            Comprehensive validation report
        """
        # Clamp everything to the exact-simulation ceiling so the suite cannot
        # try to allocate a 2^n matrix for an infeasible n (the usual cause of
        # out-of-memory crashes). The size_param -> n_qubits relationship is
        # family-dependent (Hubbard: n_qubits=2*n_sites; k-local: n_qubits=
        # n_modes), so we probe actual circuit.n_qubits rather than assume it.
        effective_max_qubits = min(self.max_qubits, MAX_EXACT_QUBITS)
        if n_sites_list is None:
            n_sites_list = []
            size_param = 2
            while True:
                probe = self.circuit_factory(size_param, n_layers)
                if probe.n_qubits > effective_max_qubits:
                    break
                n_sites_list.append(size_param)
                size_param += 1
        else:
            n_sites_list = [
                ns for ns in n_sites_list
                if self.circuit_factory(ns, n_layers).n_qubits <= MAX_EXACT_QUBITS
            ]

        report = {
            "circuit_family": self.circuit_factory.__name__,
            "n_layers": n_layers,
            "max_qubits": effective_max_qubits,
            "gauge_invariance": {},
            "dla_scaling": {},
            "m2_scaling": {},
            "security_parameters": {},
            "summary": {},
        }

        print("=" * 60)
        print("GAUGE INVARIANCE VALIDATION")
        print("=" * 60)

        # Gauge invariance is checked at the SMALLEST available size, not the
        # largest: it is a qualitative demonstration of Lemma 1 (which holds at
        # every size, proved), not a scaling study. For grouped generators
        # (Fermi-Hubbard HVA) this check uses exact dense Clifford conjugation,
        # whose cost grows quickly with dim(g) -- e.g. dense conjugation at
        # n=6 (dim(g)=343) took several minutes in testing, so we deliberately
        # do not run it at the largest swept size.
        gauge_check_sites = min(n_sites_list)
        circuit = self.circuit_factory(gauge_check_sites, n_layers)
        reference_state = circuit.get_reference_state()
        validator = GaugeInvarianceValidator(circuit)
        gauge_results = validator.validate(reference_state)
        gauge_results["n_qubits_checked"] = circuit.n_qubits
        report["gauge_invariance"] = gauge_results

        print(f"DLA invariance: {gauge_results['invariance']['dla_dimension']['invariant']}")
        print(f"M2 invariance: {gauge_results['invariance']['m2']['invariant']}")

        print("\n" + "=" * 60)
        print("DLA SCALING ANALYSIS")
        print("=" * 60)

        dla_analyzer = DLAScalingAnalyzer(self.circuit_factory, max_qubits=effective_max_qubits)
        dla_results = dla_analyzer.analyze(n_layers)
        report["dla_scaling"]["data"] = dla_results
        report["dla_scaling"]["fit"] = dla_analyzer.fit_scaling(dla_results)

        print("\n" + "=" * 60)
        print("M2 SCALING ANALYSIS")
        print("=" * 60)

        m2_analyzer = M2ScalingAnalyzer(self.circuit_factory, max_qubits=effective_max_qubits)
        m2_results = m2_analyzer.analyze([1, 2, 3, 4], n_samples=5)
        report["m2_scaling"]["data"] = m2_results

        print("\n" + "=" * 60)
        print("SECURITY PARAMETER ESTIMATION")
        print("=" * 60)

        sec_estimator = SecurityParameterEstimator(self.circuit_factory)
        sec_results = sec_estimator.estimate_for_sizes(n_sites_list, n_layers)
        report["security_parameters"]["data"] = sec_results
        report["security_parameters"]["minimum_qubits"] = sec_estimator.find_minimum_qubits_for_security(
            max_sites=effective_max_qubits // 2
        )

        # Summary
        report["summary"] = {
            "gauge_invariant_dla": gauge_results["invariance"]["dla_dimension"]["invariant"],
            "gauge_invariant_m2": gauge_results["invariance"]["m2"]["invariant"],
            "max_dla_ratio": max([r.get("ratio", 0) for r in dla_results if "ratio" in r]) if dla_results else 0,
            "max_m2_ratio": max([r["ratio_to_max"] for r in m2_results]) if m2_results else 0,
            "achieves_full_su": any(r.get("is_full_su", False) for r in dla_results),
            "security_128_classical_qubits": report["security_parameters"]["minimum_qubits"]["min_qubits_classical"],
            "security_128_quantum_qubits": report["security_parameters"]["minimum_qubits"]["min_qubits_quantum"],
        }

        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(json.dumps(report["summary"], indent=2))

        return report

    def save_report(self, report: Dict[str, Any], filepath: str):
        """Save validation report to JSON."""
        with open(filepath, "w") as f:
            # Convert numpy types to native Python types
            def convert(obj):
                if isinstance(obj, (np.integer, np.floating)):
                    return float(obj)
                elif isinstance(obj, np.ndarray):
                    return obj.tolist()
                elif isinstance(obj, dict):
                    return {k: convert(v) for k, v in obj.items()}
                elif isinstance(obj, list):
                    return [convert(v) for v in obj]
                elif isinstance(obj, (EncodingType,)):
                    return obj.value
                return obj

            json.dump(convert(report), f, indent=2)


def run_hubbard_validation(
    max_sites: int = 12,
    n_layers: int = 2,
    t: float = 1.0,
    U: float = 8.0,  # Strong coupling
) -> Dict[str, Any]:
    """Run validation for Fermi-Hubbard HVA."""

    def factory(n_sites: int, n_layers: int) -> FermiHubbardHVA:
        return FermiHubbardHVA(
            n_sites=n_sites,
            n_layers=n_layers,
            t=t,
            U=U,
            encoding=EncodingType.JORDAN_WIGNER,
        )

    validator = NumericalValidator(factory, max_qubits=2 * max_sites)
    return validator.run_full_validation(n_layers=n_layers)


def run_random_k_local_validation(
    max_modes: int = 12,
    n_layers: int = 2,
    k_local: Union[int, Tuple[int, ...]] = (3, 4),
) -> Dict[str, Any]:
    """Run validation for random k-local Hamiltonians. The default mixed
    Majorana degree (3, 4) is required for the DLA to reach the full
    su(2^n); see ``RandomKLocalFermionHamiltonian``."""

    def factory(n_modes: int, n_layers: int) -> RandomKLocalFermionHamiltonian:
        return RandomKLocalFermionHamiltonian(
            n_modes=n_modes,
            n_layers=n_layers,
            k_local=k_local,
            encoding=EncodingType.JORDAN_WIGNER,
            seed=42,
        )

    validator = NumericalValidator(factory, max_qubits=max_modes)
    return validator.run_full_validation(n_layers=n_layers)


def compare_encodings(
    circuit: VQACircuit,
    reference_state: np.ndarray,
) -> Dict[str, Any]:
    """
    Compare resource invariance of a circuit across all standard encodings.

    dim(g) and M2 (gauge-INVARIANT) are obtained via
    ``circuit.verify_gauge_invariance()``, the single correct source for that
    check (it dispatches to exact dense conjugation for grouped generators,
    e.g. Fermi-Hubbard HVA, and fast symbolic conjugation otherwise). Pauli
    weight (gauge-COVARIANT -- expected to differ across encodings) is
    computed separately, per grouped generator, as the max weight among its
    constituent Pauli terms.

    Returns detailed comparison table.
    """
    encodings = [
        EncodingType.JORDAN_WIGNER,
        EncodingType.BRAVYI_KITAEV,
        EncodingType.PARITY,
        EncodingType.TERNARY_TREE,
    ]

    n_qubits = circuit.n_qubits
    family = EncodingFamily(n_qubits)

    gauge_results = circuit.verify_gauge_invariance(reference_state, encodings)

    # Canonical (Jordan-Wigner) grouped generators, for the (covariant) weight
    # comparison. Support-only conjugation is fine for weight regardless of
    # any relative-sign subtlety in grouped generators (weight ignores sign).
    orig_encoding, orig_encoding_type = circuit.encoding, circuit.encoding_type
    circuit.encoding, circuit.encoding_type = JordanWignerEncoding(n_qubits), EncodingType.JORDAN_WIGNER
    base_grouped = circuit.build_grouped_generators()
    circuit.encoding, circuit.encoding_type = orig_encoding, orig_encoding_type

    comparison = {}
    for enc_type in encodings:
        cnot_network = family.get(enc_type).get_cnot_network()
        clifford = CliffordUnitary.from_cnot_network(n_qubits, cnot_network)

        weights = []
        for g in base_grouped:
            term_weights = [
                clifford.conjugate_pauli(_unpack_pauli(x, z, n_qubits)).weight()
                for (x, z) in g.keys()
            ]
            weights.append(max(term_weights) if term_weights else 0)

        comparison[enc_type.value] = {
            "dla_dimension": gauge_results[enc_type]["dla_dim"],
            "m2_value": gauge_results[enc_type]["m2"],
            "avg_pauli_weight": float(np.mean(weights)) if weights else 0,
            "max_pauli_weight": max(weights) if weights else 0,
            "generator_count": len(base_grouped),
        }

    # Check invariance
    dla_dims = [v["dla_dimension"] for v in comparison.values()]
    m2_vals = [v["m2_value"] for v in comparison.values()]

    comparison["invariance_check"] = {
        "dla_invariant": len(set(dla_dims)) == 1,
        "m2_invariant": len(set([round(v, 10) for v in m2_vals])) == 1,
        "dla_values": dla_dims,
        "m2_values": m2_vals,
    }

    return comparison