"""
Stabilizer Rényi Entropy (Magic) Computation.

This module implements the computation of the second stabilizer Rényi entropy M₂,
which quantifies non-stabilizerness (magic) of quantum states.

M₂(|ψ⟩) = −log₂[2^{−n} Σ_{P ∈ 𝒫ₙ} ⟨ψ|P|ψ⟩⁴]

This is a gauge-invariant resource under the encoding gauge.
"""

from __future__ import annotations

import numpy as np
from typing import List, Optional, Union
from dataclasses import dataclass
import itertools
from functools import lru_cache
import warnings


def _popcount(arr: np.ndarray) -> np.ndarray:
    """Vectorised population count for a non-negative int64 array."""
    a = arr.astype(np.int64).copy()
    count = np.zeros_like(a)
    while a.any():
        count += a & 1
        a >>= 1
    return count


@dataclass
class MagicResult:
    """Result of magic computation."""

    m2: float  # Second stabilizer Rényi entropy
    stabilizer_fidelity: float  # Max |⟨ψ|P|ψ⟩|² over P ∈ 𝒫ₙ
    is_stabilizer: bool  # Whether M₂ = 0 (within tolerance)
    pauli_expectations: Optional[np.ndarray] = None  # ⟨ψ|P|ψ⟩ for all P


class StabilizerRenyiEntropy:
    """
    Compute the second stabilizer Rényi entropy M₂ for a quantum state.

    M₂(|ψ⟩) = −log₂[ 2^{−n} Σ_{P ∈ 𝒫ₙ} ⟨ψ|P|ψ⟩⁴ ]

    This measures the non-stabilizerness (magic) of the state.
    M₂ = 0 for stabilizer states; for Haar-random states the typical value is
    log₂((2ⁿ + 3)/4) ≈ n − 2, and M₂ < log₂(2ⁿ + 1) − 1 for every state.
    """

    def __init__(self, n_qubits: int):
        self.n_qubits = n_qubits
        self._pauli_strings: Optional[List] = None
        self._pauli_matrices: Optional[List[np.ndarray]] = None
        self._pauli_masks = None

    def _get_pauli_strings(self) -> List:
        """Get all Pauli strings (cached)."""
        if self._pauli_strings is None:
            self._pauli_strings = self._generate_all_paulis()
        return self._pauli_strings

    def _generate_all_paulis(self) -> List:
        """Generate all 4^n Pauli strings."""
        from .encodings import PauliString

        paulis = []
        for x_bits in itertools.product([0, 1], repeat=self.n_qubits):
            for z_bits in itertools.product([0, 1], repeat=self.n_qubits):
                x = np.array(x_bits, dtype=np.uint8)
                z = np.array(z_bits, dtype=np.uint8)
                paulis.append(PauliString(x, z))
        return paulis

    def _get_pauli_matrices(self) -> List[np.ndarray]:
        """Get dense matrices for all Pauli strings (cached)."""
        if self._pauli_matrices is None:
            paulis = self._get_pauli_strings()
            self._pauli_matrices = [p.to_matrix() for p in paulis]
        return self._pauli_matrices

    def _get_pauli_masks(self):
        """Cache (x_mask, z_mask, i_power) per Pauli for fast statevector expectations.

        Bit ordering matches ``PauliString.to_matrix``: qubit q occupies bit
        ``n_qubits - 1 - q`` of the basis index.
        """
        if getattr(self, "_pauli_masks", None) is None:
            n = self.n_qubits
            x_masks, z_masks, i_powers, phases = [], [], [], []
            for p in self._get_pauli_strings():
                xm = zm = 0
                n_y = 0
                for q in range(n):
                    bitpos = n - 1 - q
                    if p.x[q]:
                        xm |= 1 << bitpos
                    if p.z[q]:
                        zm |= 1 << bitpos
                    if p.x[q] and p.z[q]:
                        n_y += 1
                x_masks.append(xm)
                z_masks.append(zm)
                i_powers.append(n_y)
                phases.append(p.phase)
            self._pauli_masks = (
                np.array(x_masks, dtype=np.int64),
                np.array(z_masks, dtype=np.int64),
                np.array(i_powers, dtype=np.int64),
                np.array(phases, dtype=complex),
            )
        return self._pauli_masks

    def _expectations_statevector(self, psi: np.ndarray) -> np.ndarray:
        """⟨ψ|P|ψ⟩ for every Pauli P, computed in O(2^n) per Pauli.

        For a Pauli with X-support ``x_mask`` and Z-support ``z_mask`` (and n_Y
        Y-factors), P|b⟩ = phase · i^{n_Y} · (-1)^{<z,b>} |b ⊕ x⟩.
        """
        n = self.n_qubits
        dim = 2 ** n
        b = np.arange(dim, dtype=np.int64)
        x_masks, z_masks, i_powers, phases = self._get_pauli_masks()
        psi_conj = psi.conj()

        exps = np.empty(len(x_masks), dtype=complex)
        for k in range(len(x_masks)):
            xm = int(x_masks[k])
            zm = int(z_masks[k])
            sign = 1.0 - 2.0 * (_popcount(b & zm) & 1)  # (-1)^{<z,b>}
            # <P> = phase * i^{n_Y} * sum_b (-1)^{<z,b>} psi_b conj(psi_{b xor x})
            amp = np.dot(sign * psi, psi_conj[b ^ xm])
            exps[k] = phases[k] * (1j ** int(i_powers[k])) * amp
        return exps.real

    def compute_m2(
        self,
        state: Union[np.ndarray, "QuantumState"],
        method: str = "exact",
        tol: float = 1e-12,
    ) -> MagicResult:
        """
        Compute M₂ for a quantum state.

        Args:
            state: Statevector (2^n,) or density matrix (2^n, 2^n)
            method: "exact" (full sum), "monte_carlo" (sampling)
            tol: Tolerance for stabilizer state check

        Returns:
            MagicResult with M₂ and related quantities
        """
        if isinstance(state, np.ndarray):
            if state.ndim == 1:
                # Statevector: use the fast O(2^n)-per-Pauli expectation path.
                psi = state
                expectations = self._expectations_statevector(psi)
                dim = 2 ** self.n_qubits
                sum_fourth = np.sum(expectations**4)
                m2_value = -np.log2(sum_fourth / dim) if sum_fourth > 0 else float("inf")
                return MagicResult(
                    m2=float(m2_value),
                    stabilizer_fidelity=float(np.max(expectations**2)),
                    is_stabilizer=m2_value < tol,
                    pauli_expectations=expectations,
                )
            elif state.ndim == 2:
                # Density matrix
                density = state
            else:
                raise ValueError("State must be vector or matrix")
        else:
            # Assume it has a .statevector or .density_matrix property
            if hasattr(state, "statevector"):
                psi = state.statevector
                density = np.outer(psi, psi.conj())
            elif hasattr(state, "density_matrix"):
                density = state.density_matrix
            else:
                raise ValueError("Unknown state type")

        n = self.n_qubits
        dim = 2**n

        # Validate state
        if density.shape != (dim, dim):
            raise ValueError(f"State dimension mismatch: expected {dim}, got {density.shape}")

        pauli_matrices = self._get_pauli_matrices()

        # Compute ⟨ψ|P|ψ⟩ = Tr(P ρ)
        expectations = np.array([np.trace(P @ density).real for P in pauli_matrices])

        # M₂ = -log₂[2^{-n} Σ ⟨P⟩⁴]
        sum_fourth = np.sum(expectations**4)
        m2_value = -np.log2(sum_fourth / dim) if sum_fourth > 0 else float("inf")

        # Stabilizer fidelity: max |⟨ψ|P|ψ⟩|²
        stabilizer_fidelity = float(np.max(expectations**2))

        # Check if stabilizer state (M₂ = 0 within tolerance)
        is_stabilizer = m2_value < tol

        return MagicResult(
            m2=float(m2_value),
            stabilizer_fidelity=stabilizer_fidelity,
            is_stabilizer=is_stabilizer,
            pauli_expectations=expectations,
        )

    def compute_m2_statevector(self, psi: np.ndarray) -> float:
        """Compute M₂ directly from statevector (faster for pure states)."""
        n = self.n_qubits
        dim = 2**n

        if psi.shape != (dim,):
            raise ValueError(f"Statevector must have shape ({dim},)")

        expectations = self._expectations_statevector(psi)

        sum_fourth = np.sum(expectations**4)
        m2_value = -np.log2(sum_fourth / dim) if sum_fourth > 0 else float("inf")

        return float(m2_value)


class StabilizerRenyiEntropySparse:
    """
    Sparse computation of M₂ for large n using Pauli sampling.

    For n > ~12, exact computation is infeasible. This class implements
    Monte Carlo estimation of M₂.
    """

    def __init__(self, n_qubits: int, seed: Optional[int] = None):
        self.n_qubits = n_qubits
        self.rng = np.random.default_rng(seed)
        self._pauli_basis = self._generate_pauli_basis()

    def _generate_pauli_basis(self) -> List:
        """Generate Pauli basis for sampling."""
        from .encodings import PauliString

        paulis = []
        for x_bits in itertools.product([0, 1], repeat=self.n_qubits):
            for z_bits in itertools.product([0, 1], repeat=self.n_qubits):
                x = np.array(x_bits, dtype=np.uint8)
                z = np.array(z_bits, dtype=np.uint8)
                paulis.append(PauliString(x, z))
        return paulis

    def estimate_m2(
        self,
        state: np.ndarray,
        n_samples: int = 10000,
    ) -> MagicResult:
        """
        Estimate M₂ using Monte Carlo sampling over Pauli group.

        Args:
            state: Statevector (2^n,)
            n_samples: Number of Pauli strings to sample

        Returns:
            MagicResult with estimated M₂
        """
        dim = 2**self.n_qubits
        pauli_matrices = [p.to_matrix() for p in self._pauli_basis]

        # Sample random Pauli strings
        indices = self.rng.integers(0, len(pauli_matrices), size=n_samples)

        expectations = np.array(
            [np.trace(pauli_matrices[i] @ np.outer(state, state.conj())).real for i in indices]
        )

        # Estimate the sum using sample mean
        sum_fourth_est = (4**self.n_qubits / n_samples) * np.sum(expectations**4)
        m2_est = -np.log2(sum_fourth_est / dim) if sum_fourth_est > 0 else float("inf")

        stabilizer_fidelity = float(np.max(expectations**2))
        is_stabilizer = m2_est < 1e-10

        return MagicResult(
            m2=float(m2_est),
            stabilizer_fidelity=stabilizer_fidelity,
            is_stabilizer=is_stabilizer,
        )


def compute_m2(state: np.ndarray, n_qubits: Optional[int] = None) -> float:
    """
    Compute the second stabilizer Rényi entropy M₂.

    Args:
        state: Statevector (2^n,) or density matrix (2^n, 2^n)
        n_qubits: Number of qubits (inferred if not provided)

    Returns:
        M₂ value
    """
    if n_qubits is None:
        if state.ndim == 1:
            n_qubits = int(np.log2(len(state)))
        else:
            n_qubits = int(np.log2(state.shape[0]))

    calculator = StabilizerRenyiEntropy(n_qubits)
    result = calculator.compute_m2(state)
    return result.m2


def compute_stabilizer_renyi_entropy(
    state: np.ndarray, n_qubits: int, method: str = "exact"
) -> MagicResult:
    """
    Compute full stabilizer Rényi entropy result.

    Args:
        state: Quantum state
        n_qubits: Number of qubits
        method: Computation method

    Returns:
        MagicResult with full details
    """
    calculator = StabilizerRenyiEntropy(n_qubits)
    return calculator.compute_m2(state, method=method)


def is_stabilizer_state(state: np.ndarray, n_qubits: int, tol: float = 1e-12) -> bool:
    """
    Check if a state is a stabilizer state (M₂ = 0).

    Args:
        state: Quantum state
        n_qubits: Number of qubits
        tol: Tolerance for M₂ = 0

    Returns:
        True if state is a stabilizer state within tolerance
    """
    m2 = compute_m2(state, n_qubits)
    return m2 < tol


def compute_magic_monotones(state: np.ndarray, n_qubits: int) -> Dict[str, float]:
    """
    Compute multiple magic monotones for a state.

    Returns:
        Dictionary with M₂, stabilizer fidelity, and other measures
    """
    calc = StabilizerRenyiEntropy(n_qubits)
    result = calc.compute_m2(state)

    return {
        "M2": result.m2,
        "stabilizer_fidelity": result.stabilizer_fidelity,
        "is_stabilizer": result.is_stabilizer,
        "mana": np.log2(result.stabilizer_fidelity * (2**n_qubits)) if result.stabilizer_fidelity > 0 else 0,
    }


class QuantumState:
    """Simple wrapper for quantum states."""

    def __init__(self, statevector: Optional[np.ndarray] = None, density_matrix: Optional[np.ndarray] = None):
        if statevector is not None:
            self.statevector = statevector
            self.density_matrix = np.outer(statevector, statevector.conj())
            self.n_qubits = int(np.log2(len(statevector)))
        elif density_matrix is not None:
            self.density_matrix = density_matrix
            self.n_qubits = int(np.log2(density_matrix.shape[0]))
            self.statevector = None
        else:
            raise ValueError("Must provide statevector or density_matrix")

    def __repr__(self):
        return f"QuantumState(n_qubits={self.n_qubits})"


def pauli_expectation(state: np.ndarray, pauli: "PauliString") -> complex:
    """Compute ⟨ψ|P|ψ⟩ for a pure state."""
    P = pauli.to_matrix()
    return state.conj() @ (P @ state)


def stabilizer_rank(state: np.ndarray, n_qubits: int, tol: float = 1e-10) -> int:
    """
    Estimate stabilizer rank of a state (number of stabilizer states in decomposition).

    This is an approximate lower bound based on M₂.
    """
    m2 = compute_m2(state, n_qubits)
    # Stabilizer rank χ satisfies χ ≥ 2^{M₂/2}
    return int(np.ceil(2 ** (m2 / 2)))