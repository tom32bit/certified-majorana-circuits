"""
Crypto module for Gauge-Robust Quantum Cryptography.

Repaired crypto layer (research document Version 5.0):
- ``puzzles``: one-way puzzles from certified Majorana random circuits --
  the k-circuit XHOG puzzle (classically-secure one-way puzzle / IV-PoQ,
  correctness proven, classical security under XQUATH) and the
  Khurana-Tomer route (one-way puzzles secure against quantum adversaries
  under Conjecture AH, via the derived distribution of KT Theorem 5.1;
  ``NextBitPuzzle`` is the simpler native variant, secure under Conjecture NAH).
- ``worst_to_average``: the worst-to-average-case reduction for exact
  output probabilities of C_B (Theorem W2A, Corollary W2A-R): worst-case
  embedding, the Cayley rational path, Cauchy closeness bounds and exact
  Berlekamp-Welch decoding.
- ``attacks``: classical attack baselines for C_B (open item O6): near-Clifford
  simulation, Pauli-path truncation, gate omission / patching, low-degree
  spoofers (Proposition FS), and analytic cost models.
- ``primitives``: legacy single-output function and candidate PRU (kept for
  API stability; see their docstrings for what they do and do not provide).
"""

from .primitives import (
    SecurityGame,
    QCParameters,
    SecurityResult,
    PseudorandomFunction,
    QuantumComputableOWF,
    GaugeRobustPRU,
    estimate_security_parameters,
    generate_qc_owf_family,
    generate_gauge_robust_pru,
)
from .puzzles import (
    SamplingInstance,
    CertifiedSamplingFamily,
    XHOGPuzzle,
    NextBitPuzzle,
    kt_theorem51_sample,
    collision_statistics,
    haar_collision_moment,
    haar_third_moment,
)
from .worst_to_average import (
    RotationPath,
    ExactRotationPath,
    CorruptedExactOracle,
    embed_worst_case,
    recover_probability_exact,
    berlekamp_welch,
    cauchy_kl,
    path_tv_bound,
    exact_reduction_parameters,
    robust_reduction_parameters,
)
from .attacks import (
    run_attack_suite,
    attack_cost_table,
    low_degree_sampler,
    low_degree_spoofing_bound,
    near_clifford_cost_to_fidelity,
    rotation_extent,
)

__all__ = [
    "SecurityGame",
    "QCParameters",
    "SecurityResult",
    "PseudorandomFunction",
    "QuantumComputableOWF",
    "GaugeRobustPRU",
    "estimate_security_parameters",
    "generate_qc_owf_family",
    "generate_gauge_robust_pru",
    "SamplingInstance",
    "CertifiedSamplingFamily",
    "XHOGPuzzle",
    "NextBitPuzzle",
    "kt_theorem51_sample",
    "collision_statistics",
    "haar_collision_moment",
    "haar_third_moment",
    "RotationPath",
    "ExactRotationPath",
    "CorruptedExactOracle",
    "embed_worst_case",
    "recover_probability_exact",
    "berlekamp_welch",
    "cauchy_kl",
    "path_tv_bound",
    "exact_reduction_parameters",
    "robust_reduction_parameters",
    "run_attack_suite",
    "attack_cost_table",
    "low_degree_sampler",
    "low_degree_spoofing_bound",
    "near_clifford_cost_to_fidelity",
    "rotation_extent",
]
