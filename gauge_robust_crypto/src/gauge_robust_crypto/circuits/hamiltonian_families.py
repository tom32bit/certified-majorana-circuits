"""
Circuit families for Gauge-Robust Quantum Cryptography.

This module implements the explicit circuit families described in the paper:
1. Fermi-Hubbard Hamiltonian Variational Ansatz (HVA)
2. Random k-local Fermion Hamiltonians

These families provide the physically motivated and provably hard circuit
constructions for QC-OWF and PRU schemes.
"""

from __future__ import annotations

import numpy as np
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional, Tuple, Dict, Union, Callable
from enum import Enum
import itertools
from functools import lru_cache

from ..core import (
    FermionToQubitEncoding,
    EncodingType,
    PauliString,
    EncodingFamily,
    JordanWignerEncoding,
    BravyiKitaevEncoding,
    ParityEncoding,
    TernaryTreeEncoding,
    CliffordUnitary,
    clifford_unitary_from_cnot_network,
    compute_dla_dimension,
    compute_dla_dimension_from_paulis,
    compute_dla_basis,
    is_su_algebra,
    compute_m2,
)


class CircuitFamily(Enum):
    """Enumeration of supported circuit families."""

    FERMI_HUBBARD_HVA = "fermi_hubbard_hva"
    RANDOM_K_LOCAL = "random_k_local"
    CUSTOM_HAMILTONIAN = "custom_hamiltonian"


@dataclass
class CircuitParameters:
    """Parameters for circuit construction."""

    n_qubits: int
    n_layers: int
    encoding: EncodingType = EncodingType.JORDAN_WIGNER
    parameters: Optional[np.ndarray] = None  # Circuit parameters θ

    def __post_init__(self):
        if self.parameters is None:
            self.parameters = np.random.uniform(0, 2 * np.pi, size=self.expected_param_count())

    def expected_param_count(self) -> int:
        """Return expected number of parameters (to be overridden)."""
        return 0


@dataclass
class CircuitFamilyConfig:
    """Configuration for a circuit family."""

    family: CircuitFamily
    n_sites: int
    n_layers: int
    encoding: EncodingType = EncodingType.JORDAN_WIGNER
    # Fermi-Hubbard specific
    t: float = 1.0
    U: float = 4.0
    # Random k-local specific
    k_local: int = 3
    seed: Optional[int] = None


class VQACircuit(ABC):
    """Abstract base class for variational quantum algorithm circuits."""

    def __init__(
        self,
        n_qubits: int,
        n_layers: int,
        encoding: EncodingType = EncodingType.JORDAN_WIGNER,
    ):
        self.n_qubits = n_qubits
        self.n_layers = n_layers
        self.encoding_type = encoding
        self.encoding = self._get_encoding(encoding)
        self.generators: List[PauliString] = []
        self.parameters: np.ndarray = np.array([])
        self._circuit_unitaries: List[np.ndarray] = []

    def _get_encoding(self, encoding_type: EncodingType) -> FermionToQubitEncoding:
        """Get encoding instance."""
        if encoding_type == EncodingType.JORDAN_WIGNER:
            return JordanWignerEncoding(self.n_qubits)
        elif encoding_type == EncodingType.BRAVYI_KITAEV:
            return BravyiKitaevEncoding(self.n_qubits)
        elif encoding_type == EncodingType.PARITY:
            return ParityEncoding(self.n_qubits)
        elif encoding_type == EncodingType.TERNARY_TREE:
            return TernaryTreeEncoding(self.n_qubits)
        else:
            raise ValueError(f"Unsupported encoding: {encoding_type}")

    @abstractmethod
    def build_generators(self) -> List[PauliString]:
        """Build the Hamiltonian generators for this circuit."""
        pass

    @abstractmethod
    def get_parameter_count(self) -> int:
        """Get total number of circuit parameters."""
        pass

    def set_parameters(self, parameters: np.ndarray):
        """Set circuit parameters."""
        expected = self.get_parameter_count()
        if len(parameters) != expected:
            raise ValueError(f"Expected {expected} parameters, got {len(parameters)}")
        self.parameters = parameters

    def get_unitary(self, parameters: Optional[np.ndarray] = None) -> np.ndarray:
        """Get the full unitary matrix of the circuit."""
        if parameters is None or len(parameters) == 0:
            expected = self.get_parameter_count()
            parameters = np.random.uniform(0, 2 * np.pi, size=expected)
        return self._compute_unitary(parameters)

    @abstractmethod
    def _compute_unitary(self, parameters: np.ndarray) -> np.ndarray:
        """Compute the circuit unitary."""
        pass

    @staticmethod
    def _expm(A: np.ndarray) -> np.ndarray:
        """Exponential of an anti-Hermitian generator ``A = -i theta H``.

        Circuit factors are built as ``_expm(-1j * theta * H)`` with ``H``
        Hermitian, so ``A`` is anti-Hermitian and ``exp(A)`` is unitary. We
        recover the Hermitian ``H' = i A`` (``eigh`` requires a Hermitian input)
        and return ``V exp(-i w) V^dagger``. The Hermitian part is taken
        explicitly to stay robust to small numerical asymmetries.
        """
        H = 1j * A
        H = 0.5 * (H + H.conj().T)
        w, V = np.linalg.eigh(H)
        return (V * np.exp(-1j * w)) @ V.conj().T

    def apply_to_state(self, state: np.ndarray, parameters: Optional[np.ndarray] = None) -> np.ndarray:
        """Apply circuit to a statevector."""
        U = self.get_unitary(parameters)
        return U @ state

    def measure_output(self, state: np.ndarray, parameters: Optional[np.ndarray] = None) -> np.ndarray:
        """Get measurement probabilities in computational basis."""
        output_state = self.apply_to_state(state, parameters)
        probs = np.abs(output_state) ** 2
        return probs

    def sample_output(self, state: np.ndarray, parameters: Optional[np.ndarray] = None, shots: int = 1) -> np.ndarray:
        """Sample measurement outcomes."""
        probs = self.measure_output(state, parameters)
        outcomes = np.random.choice(len(probs), size=shots, p=probs)
        return outcomes

    def compute_dla_dimension(self) -> int:
        """Compute DLA dimension of this circuit.

        The generators are Pauli strings, so the algebra has a Pauli basis and
        the sparse Pauli Lie-closure gives the same dimension as the dense real
        Lie closure, far more cheaply.
        """
        return compute_dla_dimension_from_paulis(self.build_generators())

    def compute_m2_output(self, reference_state: np.ndarray) -> float:
        """Compute M₂ of the output state."""
        output = self.apply_to_state(reference_state)
        return compute_m2(output, self.n_qubits)

    def verify_gauge_invariance(
        self, reference_state: np.ndarray, encodings: Optional[List[EncodingType]] = None
    ) -> Dict[EncodingType, Dict[str, float]]:
        """
        Verify gauge invariance of DLA dimension and M₂ (Lemma 1).

        Lemma 1 is a statement about Clifford re-encodings: dim(C 𝔤 C†) = dim(𝔤)
        and M₂(C|ψ⟩) = M₂(|ψ⟩) for every Clifford C. We therefore fix the
        canonical (Jordan-Wigner) physics once and apply the Clifford C_E that
        realises each encoding E from JW, rather than rebuilding approximate
        encodings independently. This validates exactly what Lemma 1 asserts.

        Returns dict mapping encoding -> {dla_dim, m2}.
        """
        if encodings is None:
            encodings = [EncodingType.JORDAN_WIGNER, EncodingType.BRAVYI_KITAEV, EncodingType.PARITY]

        family = EncodingFamily(self.n_qubits)

        # Canonical (Jordan-Wigner) generators and output state.
        canonical_generators = JordanWignerEncoding(self.n_qubits)
        saved_encoding, saved_encoding_type = self.encoding, self.encoding_type
        self.encoding, self.encoding_type = canonical_generators, EncodingType.JORDAN_WIGNER
        base_generators = self.build_generators()
        base_output = self.apply_to_state(reference_state)
        self.encoding, self.encoding_type = saved_encoding, saved_encoding_type

        results = {}
        for enc_type in encodings:
            cnot_network = family.get(enc_type).get_cnot_network()
            clifford = CliffordUnitary.from_cnot_network(self.n_qubits, cnot_network)

            # dim(C 𝔤 C†): conjugate each generator Pauli by the Clifford.
            conj_generators = [clifford.conjugate_pauli(g) for g in base_generators]
            dla_dim = compute_dla_dimension_from_paulis(conj_generators)

            # M₂(C|ψ⟩): apply the dense Clifford unitary to the canonical state.
            clifford_mat = clifford_unitary_from_cnot_network(self.n_qubits, cnot_network)
            m2 = compute_m2(clifford_mat @ base_output, self.n_qubits)

            results[enc_type] = {"dla_dim": dla_dim, "m2": m2}

        return results


class FermiHubbardHVA(VQACircuit):
    """
    Fermi-Hubbard Hamiltonian Variational Ansatz (HVA).

    The 1D Fermi-Hubbard model:
    H = -t Σᵢ Σ_σ (c†_{i,σ} c_{i+1,σ} + h.c.) + U Σᵢ n_{i,↑} n_{i,↓}

    The HVA circuit uses trotterized evolution:
    U(θ) = Π_{l=1}^{L} [e^{-iθ_{l,1} H_hop} e^{-iθ_{l,2} H_int}]

    At strong coupling (U/t >> 1), the model is believed to have large DLA
    dimension and high non-stabilizerness.
    """

    def __init__(
        self,
        n_sites: int,
        n_layers: int,
        t: float = 1.0,
        U: float = 4.0,
        encoding: EncodingType = EncodingType.JORDAN_WIGNER,
        boundary_condition: str = "open",
    ):
        """
        Initialize Fermi-Hubbard HVA.

        Args:
            n_sites: Number of lattice sites (L)
            n_layers: Number of HVA layers
            t: Hopping parameter
            U: On-site interaction strength
            encoding: Fermion-to-qubit encoding
            boundary_condition: "open" or "periodic"
        """
        self.n_sites = n_sites
        self.t = t
        self.U = U
        self.boundary_condition = boundary_condition
        self.n_qubits = 2 * n_sites  # Spin-up and spin-down

        super().__init__(self.n_qubits, n_layers, encoding)

        self.generators = self.build_generators()
        self._param_slices = self._compute_param_slices()

    def _compute_param_slices(self) -> Dict[str, slice]:
        """Compute parameter slices for each generator."""
        slices = {}
        idx = 0
        for layer in range(self.n_layers):
            for name in ["hop_up", "hop_down", "int"]:
                if name in ["hop_up", "hop_down"]:
                    n_params = self.n_sites - 1
                    if self.boundary_condition == "periodic":
                        n_params = self.n_sites
                else:
                    n_params = self.n_sites
                slices[f"layer{layer}_{name}"] = slice(idx, idx + n_params)
                idx += n_params
        return slices

    def build_generators(self) -> List[PauliString]:
        """Build the generators: hopping and interaction terms (Pauli strings for DLA)."""
        generators = []

        for layer in range(self.n_layers):
            # Hopping terms for spin-up and spin-down
            hop_up_terms = []
            hop_down_terms = []

            for i in range(self.n_sites - 1):
                # c†_{i,↑} c_{i+1,↑} + h.c.
                terms = self.encoding.hopping_term_pauli(i, i + 1)
                hop_up_terms.extend(terms)

                # c†_{i,↓} c_{i+1,↓} + h.c. (spin-down modes are offset by n_sites)
                terms = self.encoding.hopping_term_pauli(i + self.n_sites, i + 1 + self.n_sites)
                hop_down_terms.extend(terms)

            if self.boundary_condition == "periodic":
                # Add boundary hopping
                terms = self.encoding.hopping_term_pauli(self.n_sites - 1, 0)
                hop_up_terms.extend(terms)
                terms = self.encoding.hopping_term_pauli(2 * self.n_sites - 1, self.n_sites)
                hop_down_terms.extend(terms)

            # Combine hopping terms for this layer
            if hop_up_terms:
                # For HVA, each term gets its own parameter
                # We store individual terms as separate generators
                generators.extend(hop_up_terms)
                generators.extend(hop_down_terms)

            # Interaction terms: n_{i,↑} n_{i,↓}
            for i in range(self.n_sites):
                terms = self.encoding.interaction_term_pauli(i)
                generators.extend(terms)

        return generators

    def get_parameter_count(self) -> int:
        """Total number of parameters."""
        n_hop = (self.n_sites - 1) * 2  # up and down
        if self.boundary_condition == "periodic":
            n_hop = self.n_sites * 2
        n_int = self.n_sites
        return self.n_layers * (n_hop + n_int)

    def _compute_unitary(self, parameters: np.ndarray) -> np.ndarray:
        """Compute the full HVA unitary."""
        dim = 2**self.n_qubits
        if len(self.parameters) == 0:
            self.parameters = np.random.uniform(0, 2 * np.pi, size=self.get_parameter_count())
        if parameters is None or len(parameters) == 0:
            parameters = self.parameters

        U = np.eye(dim, dtype=complex)
        param_idx = 0

        for layer in range(self.n_layers):
            # Hopping terms
            for i in range(self.n_sites - 1):
                # Spin-up hopping
                terms = self.encoding.hopping_term_mat(i, i + 1)
                H_hop = sum(c * m for c, m in terms)
                U = self._expm(-1j * parameters[param_idx] * H_hop) @ U
                param_idx += 1

                # Spin-down hopping
                terms = self.encoding.hopping_term_mat(i + self.n_sites, i + 1 + self.n_sites)
                H_hop = sum(c * m for c, m in terms)
                U = self._expm(-1j * parameters[param_idx] * H_hop) @ U
                param_idx += 1

            if self.boundary_condition == "periodic":
                terms = self.encoding.hopping_term_mat(self.n_sites - 1, 0)
                H_hop = sum(c * m for c, m in terms)
                U = self._expm(-1j * parameters[param_idx] * H_hop) @ U
                param_idx += 1

                terms = self.encoding.hopping_term_mat(2 * self.n_sites - 1, self.n_sites)
                H_hop = sum(c * m for c, m in terms)
                U = self._expm(-1j * parameters[param_idx] * H_hop) @ U
                param_idx += 1

            # Interaction terms
            for i in range(self.n_sites):
                terms = self.encoding.interaction_term_mat(i)
                H_int = sum(c * m for c, m in terms)
                U = self._expm(-1j * parameters[param_idx] * H_int) @ U
                param_idx += 1

        return U

    def get_hamiltonian(self) -> np.ndarray:
        """Get the full Fermi-Hubbard Hamiltonian matrix (Hermitian)."""
        H = np.zeros((2**self.n_qubits, 2**self.n_qubits), dtype=complex)

        # Hopping: use the Hermitian operator c†_i c_j + c†_j c_i (hopping_term_mat),
        # not the bare (anti-Hermitian) Majorana bilinears.
        for i in range(self.n_sites - 1):
            for spin_offset in [0, self.n_sites]:
                for coeff, mat in self.encoding.hopping_term_mat(
                    i + spin_offset, i + 1 + spin_offset
                ):
                    H += (-self.t) * coeff * mat

        if self.boundary_condition == "periodic":
            for spin_offset in [0, self.n_sites]:
                for coeff, mat in self.encoding.hopping_term_mat(
                    (self.n_sites - 1) + spin_offset, spin_offset
                ):
                    H += (-self.t) * coeff * mat

        # Interaction: U * n_{i,up} n_{i,down}
        for i in range(self.n_sites):
            for coeff, mat in self.encoding.interaction_term_mat(i):
                H += self.U * coeff * mat

        return H

    def get_reference_state(self, filling: str = "half") -> np.ndarray:
        """
        Get a reference state (e.g., Hartree-Fock).

        Args:
            filling: "half" (half-filling), "empty", "full", or "neel"

        Returns:
            Statevector
        """
        dim = 2**self.n_qubits
        state = np.zeros(dim, dtype=complex)

        if filling == "half":
            # Half-filled: one fermion per site on average
            # Neel state: |↑↓↑↓...⟩
            config = 0
            for i in range(self.n_sites):
                if i % 2 == 0:
                    # Spin-up occupied
                    config |= 1 << (2 * i)
                else:
                    # Spin-down occupied
                    config |= 1 << (2 * i + 1)
            state[config] = 1.0
        elif filling == "empty":
            state[0] = 1.0
        elif filling == "full":
            state[-1] = 1.0
        elif filling == "neel":
            # Alternating spin-up/spin-down
            config = 0
            for i in range(self.n_sites):
                config |= 1 << (2 * i)
            state[config] = 1.0
        else:
            raise ValueError(f"Unknown filling: {filling}")

        return state

    def get_param_bounds(self) -> List[Tuple[float, float]]:
        """Get suggested parameter bounds for optimization."""
        bounds = []
        for layer in range(self.n_layers):
            n_hop = (self.n_sites - 1) * 2
            if self.boundary_condition == "periodic":
                n_hop = self.n_sites * 2
            n_int = self.n_sites
            # Hopping parameters: typically small
            bounds.extend([(-np.pi, np.pi)] * n_hop)
            # Interaction parameters: can be larger
            bounds.extend([(-np.pi, np.pi)] * n_int)
        return bounds


class RandomKLocalFermionHamiltonian(VQACircuit):
    """
    Random k-local Fermion Hamiltonian circuit family.

    For k ≥ 3, a random k-local Hamiltonian generates su(2^n) with probability 1.
    This provides a provably hard circuit family for cryptographic constructions.

    The Hamiltonian:
    H = Σ_{S ⊆ [n], |S|=k} J_S O_S

    where J_S ~ N(0, 1/√C(n,k)) and O_S are random k-body fermionic operators.
    """

    def __init__(
        self,
        n_modes: int,
        k_local: int = 3,
        n_layers: int = 1,
        encoding: EncodingType = EncodingType.JORDAN_WIGNER,
        seed: Optional[int] = None,
        coupling_scale: float = 1.0,
    ):
        """
        Initialize random k-local Hamiltonian circuit.

        Args:
            n_modes: Number of fermionic modes (qubits)
            k_local: Locality of interactions (k ≥ 3 for su(2^n))
            n_layers: Number of circuit layers
            encoding: Fermion-to-qubit encoding
            seed: Random seed for reproducibility
            coupling_scale: Scale of random couplings
        """
        self.n_modes = n_modes
        self.k_local = k_local
        self.coupling_scale = coupling_scale
        self.rng = np.random.default_rng(seed)

        super().__init__(n_modes, n_layers, encoding)

        # Generate random Hamiltonian
        self.hamiltonian_terms = self._generate_hamiltonian()
        self.generators = self.build_generators()

    def _generate_hamiltonian(self) -> List[Tuple[float, PauliString]]:
        """Generate random k-local Hamiltonian terms.

        Each term is a random Majorana monomial γ_{a_1}…γ_{a_k} on a k-subset of
        modes, where for every selected mode a random Majorana type (γ_{2j} or
        γ_{2j+1}) is drawn. The monomial is a Pauli string; we keep its (x, z)
        support (a genuinely Hermitian Pauli — generically containing X/Y/Z, not
        only diagonal Z) and attach a real Gaussian coupling. Unlike a product of
        number operators (which is diagonal and yields an abelian DLA), these
        generators are non-commuting and, for k ≥ 3, close to su(2ⁿ) generically.
        """
        terms = []
        n = self.n_modes
        subsets = list(itertools.combinations(range(n), self.k_local))
        n_terms = len(subsets)
        std = 1.0 / np.sqrt(n_terms) if n_terms > 0 else 1.0
        for subset in subsets:
            coeff = self.rng.normal(0, std) * self.coupling_scale
            monomial = PauliString.identity(n)
            for mode in subset:
                majorana_type = int(self.rng.integers(0, 2))
                monomial = monomial * self.encoding.majorana_to_pauli(mode, majorana_type)
            # Strip the (anti-)Hermitian global phase: the bare (x, z) Pauli is
            # Hermitian, which is what a Hamiltonian generator must be.
            hermitian_term = PauliString(monomial.x.copy(), monomial.z.copy(), phase=1.0)
            terms.append((coeff, hermitian_term))
        return terms

    def build_generators(self) -> List[PauliString]:
        """Build generators from Hamiltonian terms."""
        return [pauli for coeff, pauli in self.hamiltonian_terms]

    def get_parameter_count(self) -> int:
        """Each layer has one parameter per Hamiltonian term."""
        return self.n_layers * len(self.hamiltonian_terms)

    def _compute_unitary(self, parameters: np.ndarray) -> np.ndarray:
        """Compute unitary for random Hamiltonian circuit."""
        dim = 2**self.n_qubits
        U = np.eye(dim, dtype=complex)

        for layer in range(self.n_layers):
            for term_idx, (coeff, pauli) in enumerate(self.hamiltonian_terms):
                param_idx = layer * len(self.hamiltonian_terms) + term_idx
                H_term = coeff * pauli.to_matrix()
                U = self._expm(-1j * parameters[param_idx] * H_term) @ U

        return U

    def verify_dla_su(self, max_dim: Optional[int] = None) -> Tuple[bool, int]:
        """
        Verify if DLA = su(2^n).

        Returns:
            Tuple (is_full_su, dimension)
        """
        from ..core import SparseDLASolver

        solver = SparseDLASolver(self.n_qubits)
        _, dim = solver.compute_dla_pauli(self.generators, max_dim=max_dim)
        full_dim = 4**self.n_qubits - 1
        return dim == full_dim, dim

    def get_reference_state(self) -> np.ndarray:
        """Get a random computational basis state as reference."""
        state = np.zeros(2**self.n_qubits, dtype=complex)
        idx = self.rng.integers(0, 2**self.n_qubits)
        state[idx] = 1.0
        return state


class CustomHamiltonianVQA(VQACircuit):
    """Custom Hamiltonian VQA for user-defined Hamiltonians."""

    def __init__(
        self,
        n_qubits: int,
        hamiltonian_terms: List[Tuple[float, PauliString]],
        n_layers: int,
        encoding: EncodingType = EncodingType.JORDAN_WIGNER,
    ):
        self.hamiltonian_terms = hamiltonian_terms
        super().__init__(n_qubits, n_layers, encoding)
        self.generators = self.build_generators()

    def build_generators(self) -> List[PauliString]:
        return [pauli for coeff, pauli in self.hamiltonian_terms]

    def get_parameter_count(self) -> int:
        return self.n_layers * len(self.hamiltonian_terms)

    def _compute_unitary(self, parameters: np.ndarray) -> np.ndarray:
        dim = 2**self.n_qubits
        U = np.eye(dim, dtype=complex)

        for layer in range(self.n_layers):
            for term_idx, (coeff, pauli) in enumerate(self.hamiltonian_terms):
                param_idx = layer * len(self.hamiltonian_terms) + term_idx
                H_term = coeff * pauli.to_matrix()
                U = self._expm(-1j * parameters[param_idx] * H_term) @ U

        return U


def create_circuit_family(config: CircuitFamilyConfig) -> VQACircuit:
    """Factory function to create circuit families from config."""
    if config.family == CircuitFamily.FERMI_HUBBARD_HVA:
        return FermiHubbardHVA(
            n_sites=config.n_sites,
            n_layers=config.n_layers,
            t=config.t,
            U=config.U,
            encoding=config.encoding,
        )
    elif config.family == CircuitFamily.RANDOM_K_LOCAL:
        return RandomKLocalFermionHamiltonian(
            n_modes=config.n_sites,
            k_local=config.k_local,
            n_layers=config.n_layers,
            encoding=config.encoding,
            seed=config.seed,
        )
    else:
        raise ValueError(f"Unknown circuit family: {config.family}")


def analyze_circuit_family(
    circuit: VQACircuit,
    reference_state: Optional[np.ndarray] = None,
    encodings: Optional[List[EncodingType]] = None,
) -> Dict:
    """
    Comprehensive analysis of a circuit family.

    Returns:
        Dictionary with DLA dimension, M₂, gauge invariance verification, etc.
    """
    if reference_state is None:
        reference_state = circuit.get_reference_state()

    results = {
        "n_qubits": circuit.n_qubits,
        "n_layers": circuit.n_layers,
        "encoding": circuit.encoding_type.value,
        "parameter_count": circuit.get_parameter_count(),
    }

    # DLA analysis (sparse Pauli closure; generators are Pauli strings)
    generators = circuit.build_generators()
    dla_dim = compute_dla_dimension_from_paulis(generators)
    full_su_dim = 4**circuit.n_qubits - 1
    results["dla_dimension"] = dla_dim
    results["is_full_su"] = dla_dim == full_su_dim
    results["full_su_dimension"] = full_su_dim

    # M₂ analysis
    output_state = circuit.apply_to_state(reference_state)
    m2 = compute_m2(output_state, circuit.n_qubits)
    results["m2_output"] = m2
    results["max_m2"] = circuit.n_qubits  # Maximum possible M₂

    # Gauge invariance
    if encodings is None:
        encodings = [EncodingType.JORDAN_WIGNER, EncodingType.BRAVYI_KITAEV, EncodingType.PARITY]

    gauge_results = circuit.verify_gauge_invariance(reference_state, encodings)
    results["gauge_invariance"] = {
        enc.value: {"dla_dim": v["dla_dim"], "m2": v["m2"]} for enc, v in gauge_results.items()
    }

    # Check invariance
    dla_dims = [v["dla_dim"] for v in gauge_results.values()]
    m2_vals = [v["m2"] for v in gauge_results.values()]
    results["gauge_invariant_dla"] = len(set(dla_dims)) == 1
    results["gauge_invariant_m2"] = len(set([round(v, 10) for v in m2_vals])) == 1

    return results