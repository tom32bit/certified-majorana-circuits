"""
Utility functions for Gauge-Robust Quantum Cryptography.

This module provides common utilities for:
- State preparation
- Random circuit generation
- Data serialization
- Plotting and visualization helpers
"""

from __future__ import annotations

import numpy as np
from typing import List, Tuple, Optional, Dict, Any, Callable
from dataclasses import dataclass
import json
import pickle
from pathlib import Path
import itertools


def random_statevector(n_qubits: int, seed: Optional[int] = None) -> np.ndarray:
    """Generate a random Haar-distributed statevector."""
    rng = np.random.default_rng(seed)
    # Generate random complex Gaussian and normalize
    psi = rng.normal(0, 1, size=(2**n_qubits,)) + 1j * rng.normal(0, 1, size=(2**n_qubits,))
    psi = psi / np.linalg.norm(psi)
    return psi


def computational_basis_state(n_qubits: int, index: int) -> np.ndarray:
    """Create a computational basis state |index⟩."""
    state = np.zeros(2**n_qubits, dtype=complex)
    state[index % (2**n_qubits)] = 1.0
    return state


def neel_state(n_qubits: int) -> np.ndarray:
    """Create Neel state |0101...⟩ for even number of qubits."""
    state = np.zeros(2**n_qubits, dtype=complex)
    # |0101...⟩
    index = sum(1 << (2 * i + 1) for i in range(n_qubits // 2))
    state[index] = 1.0
    return state


def hartree_fock_state(n_qubits: int, n_electrons: int) -> np.ndarray:
    """Create Hartree-Fock state with n_electrons occupied orbitals."""
    state = np.zeros(2**n_qubits, dtype=complex)
    # Fill lowest n_electrons orbitals
    index = (1 << n_electrons) - 1
    state[index] = 1.0
    return state


def random_product_state(n_qubits: int, seed: Optional[int] = None) -> np.ndarray:
    """Generate a random product state."""
    rng = np.random.default_rng(seed)
    # Random single-qubit states
    single_qubit_states = []
    for _ in range(n_qubits):
        theta = rng.uniform(0, np.pi)
        phi = rng.uniform(0, 2 * np.pi)
        psi = np.array([np.cos(theta / 2), np.sin(theta / 2) * np.exp(1j * phi)])
        single_qubit_states.append(psi)

    # Tensor product
    state = single_qubit_states[0]
    for psi in single_qubit_states[1:]:
        state = np.kron(state, psi)
    return state


def pauli_expectation(state: np.ndarray, pauli_string: "PauliString") -> complex:
    """Compute ⟨ψ|P|ψ⟩ for a Pauli string."""
    P = pauli_string.to_matrix()
    return state.conj() @ (P @ state)


def fidelity(state1: np.ndarray, state2: np.ndarray) -> float:
    """Compute fidelity |⟨ψ₁|ψ₂⟩|² between two pure states."""
    return float(np.abs(np.vdot(state1, state2))**2)


def trace_distance(rho1: np.ndarray, rho2: np.ndarray) -> float:
    """Compute trace distance between two density matrices."""
    diff = rho1 - rho2
    eigvals = np.linalg.eigvalsh(diff)
    return 0.5 * np.sum(np.abs(eigvals))


def haar_random_unitary(n_qubits: int, seed: Optional[int] = None) -> np.ndarray:
    """Generate a Haar-random unitary matrix."""
    rng = np.random.default_rng(seed)
    dim = 2**n_qubits
    # Ginibre ensemble + QR decomposition
    Z = rng.normal(0, 1, size=(dim, dim)) + 1j * rng.normal(0, 1, size=(dim, dim))
    Q, R = np.linalg.qr(Z)
    # Fix phases to make it Haar-random
    Lambda = np.diag(R) / np.abs(np.diag(R))
    return Q @ np.diag(Lambda)


def _embed_gate(gate: np.ndarray, qubits: Tuple[int, ...], n_qubits: int) -> np.ndarray:
    """Embed a small gate acting on ``qubits`` into the full 2^n space.

    Uses the MSB-first qubit ordering of ``PauliString.to_matrix`` (qubit q is
    bit ``n_qubits - 1 - q``).
    """
    dim = 2 ** n_qubits
    k = len(qubits)
    full = np.zeros((dim, dim), dtype=complex)
    rest = [q for q in range(n_qubits) if q not in qubits]

    def bit(idx, q):
        return (idx >> (n_qubits - 1 - q)) & 1

    def set_bit(idx, q, val):
        mask = 1 << (n_qubits - 1 - q)
        return (idx | mask) if val else (idx & ~mask)

    for col in range(dim):
        sub_col = 0
        for b, q in enumerate(qubits):
            sub_col |= bit(col, q) << (k - 1 - b)
        for sub_row in range(2 ** k):
            amp = gate[sub_row, sub_col]
            if amp == 0:
                continue
            row = col
            for b, q in enumerate(qubits):
                row = set_bit(row, q, (sub_row >> (k - 1 - b)) & 1)
            # carry over the untouched qubits (already equal in row/col)
            full[row, col] += amp
    return full


def approximate_2_design_unitary(n_qubits: int, depth: int, seed: Optional[int] = None) -> np.ndarray:
    """Generate an approximate unitary 2-design from a random local circuit.

    Each layer applies Haar-random single-qubit gates to every qubit followed by
    Haar-random two-qubit gates on a brickwork of neighbouring pairs. With
    sufficient depth this converges to an approximate 2-design (Brandão-Harrow-
    Horodecki 2016).
    """
    rng = np.random.default_rng(seed)
    dim = 2 ** n_qubits
    U = np.eye(dim, dtype=complex)

    for layer in range(depth):
        # Random single-qubit gates on all qubits.
        for q in range(n_qubits):
            u = haar_random_unitary(1, seed=int(rng.integers(0, 2**31 - 1)))
            U = _embed_gate(u, (q,), n_qubits) @ U

        # Random two-qubit gates on a brickwork pattern (alternating offset).
        offset = layer % 2
        for q in range(offset, n_qubits - 1, 2):
            u = haar_random_unitary(2, seed=int(rng.integers(0, 2**31 - 1)))
            U = _embed_gate(u, (q, q + 1), n_qubits) @ U

    return U


def serialize_state(state: np.ndarray, filepath: str):
    """Serialize quantum state to file."""
    data = {
        "n_qubits": int(np.log2(len(state))),
        "state": state.tolist(),
    }
    with open(filepath, "w") as f:
        json.dump(data, f)


def deserialize_state(filepath: str) -> np.ndarray:
    """Deserialize quantum state from file."""
    with open(filepath, "r") as f:
        data = json.load(f)
    return np.array(data["state"], dtype=complex)


def save_results(results: Dict[str, Any], filepath: str):
    """Save validation results to JSON."""
    # Convert numpy arrays to lists
    def convert(obj):
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, dict):
            return {k: convert(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert(v) for v in obj]
        else:
            return obj

    with open(filepath, "w") as f:
        json.dump(convert(results), f, indent=2)


def load_results(filepath: str) -> Dict[str, Any]:
    """Load validation results from JSON."""
    with open(filepath, "r") as f:
        return json.load(f)


@dataclass
class ExperimentConfig:
    """Configuration for a numerical experiment."""

    name: str
    circuit_type: str
    n_qubits: List[int]
    n_layers: List[int]
    encodings: List[str]
    n_samples: int = 10
    seed: Optional[int] = None

    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "circuit_type": self.circuit_type,
            "n_qubits": self.n_qubits,
            "n_layers": self.n_layers,
            "encodings": self.encodings,
            "n_samples": self.n_samples,
            "seed": self.seed,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "ExperimentConfig":
        return cls(**data)


def run_experiment_grid(
    config: ExperimentConfig,
    experiment_fn: Callable,
    output_dir: str = "results",
) -> List[Dict[str, Any]]:
    """
    Run a grid of experiments with different parameters.

    Args:
        config: Experiment configuration
        experiment_fn: Function to run for each parameter combination
        output_dir: Directory to save results

    Returns:
        List of results for each parameter combination
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    results = []
    rng = np.random.default_rng(config.seed)

    for n_qubits in config.n_qubits:
        for n_layers in config.n_layers:
            for encoding in config.encodings:
                for sample in range(config.n_samples):
                    seed = rng.integers(0, 2**31 - 1)

                    try:
                        result = experiment_fn(
                            n_qubits=n_qubits,
                            n_layers=n_layers,
                            encoding=encoding,
                            seed=seed,
                        )
                        result["config"] = {
                            "n_qubits": n_qubits,
                            "n_layers": n_layers,
                            "encoding": encoding,
                            "sample": sample,
                            "seed": seed,
                        }
                        results.append(result)
                    except Exception as e:
                        results.append({
                            "config": {
                                "n_qubits": n_qubits,
                                "n_layers": n_layers,
                                "encoding": encoding,
                                "sample": sample,
                                "seed": seed,
                            },
                            "error": str(e),
                        })

    # Save all results
    save_results({
        "config": config.to_dict(),
        "results": results,
    }, f"{output_dir}/{config.name}_results.json")

    return results


def compute_statistics(data: List[float]) -> Dict[str, float]:
    """Compute basic statistics on a list of values."""
    arr = np.array(data)
    return {
        "mean": float(np.mean(arr)),
        "std": float(np.std(arr)),
        "min": float(np.min(arr)),
        "max": float(np.max(arr)),
        "median": float(np.median(arr)),
        "q25": float(np.percentile(arr, 25)),
        "q75": float(np.percentile(arr, 75)),
        "count": len(arr),
    }


def format_results_table(results: List[Dict], key: str) -> str:
    """Format results as a markdown table."""
    if not results:
        return "No results"

    # Group by n_qubits
    grouped = {}
    for r in results:
        if "error" in r:
            continue
        nq = r.get("config", {}).get("n_qubits", 0)
        if nq not in grouped:
            grouped[nq] = []
        grouped[nq].append(r[key])

    lines = ["| n_qubits | mean | std | min | max | count |", "|---|---|---|---|---|---|"]
    for nq in sorted(grouped.keys()):
        stats = compute_statistics(grouped[nq])
        lines.append(f"| {nq} | {stats['mean']:.3f} | {stats['std']:.3f} | {stats['min']:.3f} | {stats['max']:.3f} | {stats['count']} |")

    return "\n".join(lines)


def estimate_classical_simulation_cost(
    dla_dim: int,
    m2: float,
    n_qubits: int,
) -> Dict[str, float]:
    """
    Cost scales of the KNOWN classical simulators (Pauli propagation,
    Lie-algebraic, stabilizer-rank).

    Proposition 1 of the encoding-gauge paper: the encoding-optimised cost of
    these methods is cost* <= min(n^{O(W)}, poly(dim g), 2^{O(M2)}), and
    min(poly(dim g), 2^{O(M2)}) is the encoding-INDEPENDENT part of that upper
    bound. Large dim g and M2 are therefore NECESSARY for classical hardness
    (otherwise one of these simulators is efficient in every encoding) but NOT
    sufficient -- other algorithms (tensor networks, ...) are not covered. The
    "*_bits" entries below are diagnostics of this filter, not security levels.
    """
    # Lie-algebraic simulation cost
    lie_cost = dla_dim**2  # poly(dim(𝔤)) with degree ~2

    # Stabilizer-rank simulation cost
    stabilizer_cost = 2**(m2 + 2)  # 2^{O(M₂)}

    # Pauli weight based (encoding-dependent, lower bound)
    # Best encoding has weight ~log n
    pauli_cost = n_qubits**(2 * np.log2(n_qubits))  # n^{O(log n)}

    gauge_floor = min(lie_cost, stabilizer_cost)

    return {
        "lie_algebraic_cost": float(lie_cost),
        "stabilizer_rank_cost": float(stabilizer_cost),
        "pauli_weight_cost": float(pauli_cost),
        "gauge_floor_cost": float(gauge_floor),
        "gauge_floor_bits": float(np.log2(gauge_floor)) if gauge_floor > 0 else 0,
        "simulation_barrier_bits": float(np.log2(gauge_floor)) if gauge_floor > 0 else 0,
    }


def security_parameter_table(
    n_qubits_range: List[int],
    dla_dims: Dict[int, int],
    m2_values: Dict[int, float],
) -> str:
    """Markdown table of the necessary-condition diagnostics (simulation
    barrier of the known simulators). No security levels are reported: none
    follow from dim(g) and M2 alone (see ``estimate_classical_simulation_cost``)."""
    lines = [
        "| n_qubits | DLA Dimension | M₂ | Simulation barrier (bits, necessary condition) |",
        "|---|---|---|---|",
    ]

    for n in n_qubits_range:
        dla = dla_dims.get(n, 0)
        m2 = m2_values.get(n, 0.0)
        cost = estimate_classical_simulation_cost(dla, m2, n)
        lines.append(f"| {n} | {dla} | {m2:.2f} | {cost['simulation_barrier_bits']:.1f} |")

    return "\n".join(lines)