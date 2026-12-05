"""
Crypto module for Certified Majorana Circuits (paper, Sections 5-8).

- ``puzzles``: one-way puzzles from certified Majorana random circuits --
  the k-circuit XHOG puzzle (classically-secure one-way puzzle / IV-PoQ,
  correctness proven, classical security under XQUATH; paper, Theorem 7.4)
  and the Khurana-Tomer route (one-way puzzles secure against quantum
  adversaries under Conjecture 7.1 (AH), via the derived distribution of
  KT Theorem 5.1; paper, Theorem 7.7). ``NextBitPuzzle`` is the simpler
  native variant, secure under NAH (paper, Remark 7.8).
- ``worst_to_average``: the worst-to-average-case reduction for exact
  output probabilities of C_B (paper, Theorem 6.5 and Corollary 6.6):
  worst-case embedding, the Cayley rational path, Cauchy closeness bounds
  and exact Berlekamp-Welch decoding.
- ``attacks``: classical attack baselines for C_B (paper, Section 8):
  near-Clifford simulation, Pauli-path truncation, gate omission / patching,
  low-degree spoofers (Proposition 8.1), and analytic cost models.
"""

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
