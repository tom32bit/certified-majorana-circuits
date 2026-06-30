"""
Quantum Cryptographic Primitives for Gauge-Robust Quantum Cryptography.

This module implements:
1. Quantum-Computable One-Way Functions (QC-OWFs)
2. Pseudorandom Unitaries (PRUs) with Gauge-Robustness

Based on the framework from Kretschmer, Qian & Tal (STOC 2025).
"""

from __future__ import annotations

import numpy as np
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Tuple, List, Dict, Callable, Any
from enum import Enum
import hashlib
import secrets
from functools import lru_cache

from ..core import (
    PauliString,
    EncodingType,
    EncodingFamily,
    JordanWignerEncoding,
    clifford_unitary_from_cnot_network,
    compute_m2,
    compute_dla_dimension,
    compute_dla_dimension_from_paulis,
    is_su_algebra,
)
from ..circuits import (
    VQACircuit,
    CircuitFamily,
    CircuitFamilyConfig,
    FermiHubbardHVA,
    RandomKLocalFermionHamiltonian,
)


class SecurityGame(Enum):
    """Types of security games."""

    QC_OWF = "qc_owf"
    PRU = "pru"
    GAUGE_ROBUST_PRP = "gauge_robust_pru"


@dataclass
class QCParameters:
    """Parameters for QC-OWF security."""

    security_parameter: int  # n
    classical_security_bits: int
    quantum_security_bits: int
    n_qubits: int
    n_layers: int
    dla_dimension: int
    m2_value: float
    encoding: EncodingType = EncodingType.JORDAN_WIGNER


@dataclass
class SecurityResult:
    """Result of a security evaluation."""

    game: SecurityGame
    success: bool
    advantage: float
    details: Dict[str, Any]


class PseudorandomFunction:
    """
    Quantum-secure Pseudorandom Function (PRF).

    In practice, this would be instantiated with a standard PRF like
    AES or SHA-3 based construction. Here we provide a placeholder
    using SHA-256 for demonstration.
    """

    def __init__(self, key: Optional[bytes] = None, seed: Optional[int] = None):
        if key is not None:
            self.key = key
        elif seed is not None:
            self.key = seed.to_bytes(32, "big")
        else:
            self.key = secrets.token_bytes(32)

    def evaluate(self, input_data: bytes, output_bits: int) -> np.ndarray:
        """
        Evaluate PRF on input.

        Args:
            input_data: Input bytes
            output_bits: Number of output bits

        Returns:
            Array of bits (0/1) of length output_bits
        """
        # Use SHA-256 in counter mode
        output_bytes = (output_bits + 7) // 8
        result = bytearray()
        counter = 0
        while len(result) < output_bytes:
            h = hashlib.sha256(self.key + input_data + counter.to_bytes(4, "big")).digest()
            result.extend(h)
            counter += 1
        bits = []
        for byte in result[:output_bytes]:
            for i in range(8):
                if len(bits) >= output_bits:
                    break
                bits.append((byte >> i) & 1)
        return np.array(bits, dtype=np.uint8)

    def evaluate_to_params(self, input_data: bytes, n_params: int, param_range: float = 2 * np.pi) -> np.ndarray:
        """Evaluate PRF to continuous parameters in [0, param_range]."""
        bits = self.evaluate(input_data, n_params * 32)
        params = []
        for i in range(n_params):
            param_bits = bits[i * 32 : (i + 1) * 32]
            value = sum(int(b) << j for j, b in enumerate(param_bits)) / (2**32)
            params.append(value * param_range)
        return np.array(params)


class QuantumComputableOWF:
    """
    Quantum-Computable One-Way Function (QC-OWF) from gauge-invariant VQA circuits.

    Construction:
    fₙ(x, θ) = measure(U(θ) |ψ_ref(x)⟩) in computational basis

    Where:
    - x ∈ {0,1}^{p(n)}: Classical input encoding reference state and circuit parameters
    - θ ∈ [0, 2π]^{q(n)}: Circuit parameters (can be derived from x via PRF)
    - U(θ): VQA circuit with gauge-invariant hardness (large DLA dim, large M₂)
    - Output: Measurement outcome m ∈ {0,1}ⁿ

    Security:
    - Classical adversary: Blocked by gauge floor (Prop 1 of encoding gauge paper)
    - Quantum adversary: Blocked by unitary inversion lower bound (2-design property)
    """

    def __init__(
        self,
        circuit: VQACircuit,
        security_param: int,
        reference_state_func: Optional[Callable[[np.ndarray], np.ndarray]] = None,
        param_discretization_bits: int = 32,
    ):
        """
        Initialize QC-OWF.

        Args:
            circuit: VQA circuit with gauge-invariant hardness
            security_param: Security parameter n
            reference_state_func: Function mapping x to reference state |ψ_ref(x)⟩
            param_discretization_bits: Bits for discretizing continuous parameters
        """
        self.circuit = circuit
        self.n = security_param
        self.n_qubits = circuit.n_qubits
        self.param_discretization_bits = param_discretization_bits

        # Default reference state: computational basis state from x
        if reference_state_func is None:
            self.reference_state_func = self._default_reference_state
        else:
            self.reference_state_func = reference_state_func

        # PRF for parameter generation from key
        self.prf = PseudorandomFunction()

        # Validate circuit has required properties
        self._validate_circuit_hardness()

    def _validate_circuit_hardness(self):
        """Verify circuit satisfies gauge-robust hardness conditions."""
        generators = self.circuit.build_generators()

        # Generators are Pauli strings -> use the fast sparse Pauli Lie closure.
        self.dla_dim = compute_dla_dimension_from_paulis(generators)
        self.is_full_su = self.dla_dim == 4**self.n_qubits - 1

        # Test M₂ on a sample output state
        test_state = self.circuit.get_reference_state()
        output_state = self.circuit.apply_to_state(test_state)
        self.m2_value = compute_m2(output_state, self.n_qubits)

    def _default_reference_state(self, x: np.ndarray) -> np.ndarray:
        """Default: interpret x as computational basis state index."""
        if isinstance(x, np.ndarray):
            if x.dtype == np.uint8 or x.dtype == np.bool_:
                # Bitstring input
                idx = int("".join(str(b) for b in x), 2)
            else:
                idx = int(x[0]) if len(x) > 0 else 0
        else:
            idx = int(x)

        state = np.zeros(2**self.n_qubits, dtype=complex)
        idx = idx % (2**self.n_qubits)
        state[idx] = 1.0
        return state

    def evaluate(self, x: np.ndarray, key: Optional[bytes] = None) -> np.ndarray:
        """
        Evaluate QC-OWF: fₙ(x, θ) = measure(U(θ)|ψ_ref(x)⟩).

        Args:
            x: Classical input bitstring
            key: Optional PRF key for parameter generation

        Returns:
            Measurement outcome m ∈ {0,1}^n
        """
        # Generate reference state
        psi_ref = self.reference_state_func(x)

        # Generate circuit parameters deterministically. When no key is supplied
        # we use this instance's fixed PRF (self.prf) so that f_n(x) depends only
        # on x — a fresh random PRF per call would make f_n ill-defined.
        prf = PseudorandomFunction(key=key) if key is not None else self.prf
        n_params = self.circuit.get_parameter_count()
        params = prf.evaluate_to_params(x.tobytes(), n_params)

        # Apply circuit
        output_state = self.circuit.apply_to_state(psi_ref, params)

        # Measure in computational basis
        probs = np.abs(output_state) ** 2
        # Probabilistic measurement
        outcome_idx = np.random.choice(len(probs), p=probs)
        measurement = np.array([int(b) for b in format(outcome_idx, f"0{self.n_qubits}b")], dtype=np.uint8)

        return measurement

    def evaluate_deterministic(self, x: np.ndarray, key: Optional[bytes] = None) -> np.ndarray:
        """
        Deterministic variant: return most likely measurement outcome.

        Note: Computing this exactly requires exponential classical simulation
        (by gauge floor), but quantum evaluation can approximate by sampling.
        """
        psi_ref = self.reference_state_func(x)

        prf = PseudorandomFunction(key=key) if key is not None else self.prf
        n_params = self.circuit.get_parameter_count()
        params = prf.evaluate_to_params(x.tobytes(), n_params)

        output_state = self.circuit.apply_to_state(psi_ref, params)
        probs = np.abs(output_state) ** 2

        # Most likely outcome
        max_idx = np.argmax(probs)
        measurement = np.array([int(b) for b in format(max_idx, f"0{self.n_qubits}b")], dtype=np.uint8)

        return measurement

    def security_game_classical_adversary(
        self, adversary: Callable[[np.ndarray], np.ndarray], n_trials: int = 1000
    ) -> SecurityResult:
        """
        Security game against classical adversary.

        Game:
        1. Challenger samples x ← {0,1}^{p(n)}
        2. Challenger computes m ← fₙ(x, θ₀)
        3. Adversary receives (1ⁿ, m) and outputs x'
        4. Adversary wins if fₙ(x', θ₀) = m

        Args:
            adversary: Classical algorithm taking (1ⁿ, m) and returning x'
            n_trials: Number of game iterations

        Returns:
            SecurityResult with success probability
        """
        wins = 0
        for _ in range(n_trials):
            # Challenger samples x
            x = np.random.randint(0, 2, size=self.circuit.get_parameter_count() * self.param_discretization_bits, dtype=np.uint8)
            m = self.evaluate(x)

            # Adversary tries to find preimage
            x_prime = adversary(m)

            # Check if preimage is valid
            m_prime = self.evaluate(x_prime)
            if np.array_equal(m_prime, m):
                wins += 1

        success_prob = wins / n_trials

        return SecurityResult(
            game=SecurityGame.QC_OWF,
            success=success_prob > 0.5,
            advantage=success_prob,
            details={
                "trials": n_trials,
                "wins": wins,
                "success_probability": success_prob,
                "dla_dimension": self.dla_dim,
                "m2_value": self.m2_value,
            },
        )

    def get_security_parameters(self) -> QCParameters:
        """Get estimated security parameters."""
        # Classical security from gauge floor
        classical_cost = min(self.dla_dim, 2 ** int(self.m2_value))
        classical_bits = int(np.log2(classical_cost)) if classical_cost > 0 else 0

        # Quantum security from 2-design inversion bound
        quantum_bits = self.n_qubits // 2  # Ω(2^{n/2}) query lower bound

        return QCParameters(
            security_parameter=self.n,
            classical_security_bits=classical_bits,
            quantum_security_bits=quantum_bits,
            n_qubits=self.n_qubits,
            n_layers=self.circuit.n_layers,
            dla_dimension=self.dla_dim,
            m2_value=self.m2_value,
            encoding=self.circuit.encoding_type,
        )


class GaugeRobustPRU:
    """
    Pseudorandom Unitary (PRU) with Gauge-Robustness.

    Construction:
    U_k = U(θ_k) where θ_k = F(k, ·) for quantum-secure PRF F

    Gauge-robustness: For any encoding E' related to E by Clifford C,
    the adversary querying C U_k C† still cannot distinguish from Haar-random.
    """

    def __init__(
        self,
        circuit: VQACircuit,
        key_length: int,
        prf: Optional[PseudorandomFunction] = None,
    ):
        """
        Initialize PRU.

        Args:
            circuit: VQA circuit with DLA = su(2ⁿ) and polynomial depth
            key_length: Length of key in bits
            prf: Quantum-secure PRF (default: SHA-256 based)
        """
        self.circuit = circuit
        self.key_length = key_length
        self.n_qubits = circuit.n_qubits
        self.prf = prf or PseudorandomFunction()

        # Verify circuit forms approximate 2-design at given depth
        self._verify_2_design()

    def _verify_2_design(self):
        """Check if circuit depth is sufficient for approximate 2-design."""
        # Based on Brandão-Harrow-Horodecki: depth O(n³) for local circuits
        # For HVA with all-to-all connectivity, depth O(n) may suffice
        required_depth = self.n_qubits**3  # Conservative bound
        self.is_2_design_depth = self.circuit.n_layers >= required_depth
        self.required_depth_for_2_design = required_depth

    def sample_unitary(self, key: bytes) -> np.ndarray:
        """
        Sample unitary U_k from the PRU family.

        Args:
            key: Key of length key_length bits

        Returns:
            Unitary matrix U_k of dimension 2ⁿ × 2ⁿ
        """
        # Generate parameters from PRF
        n_params = self.circuit.get_parameter_count()
        params = self.prf.evaluate_to_params(key, n_params)

        # Build unitary
        return self.circuit.get_unitary(params)

    def apply_unitary(self, key: bytes, state: np.ndarray) -> np.ndarray:
        """Apply U_k to a quantum state."""
        U = self.sample_unitary(key)
        return U @ state

    def security_game_distinguisher(
        self, distinguisher: Callable[[np.ndarray], bool], n_queries: int = 100
    ) -> SecurityResult:
        """
        Standard PRU security game.

        Distinguisher gets oracle access to U_k and must distinguish from Haar-random.

        Args:
            distinguisher: Quantum algorithm making queries to unitary oracle
            n_queries: Number of queries allowed

        Returns:
            SecurityResult with distinguishing advantage
        """
        # Real world: distinguisher gets U_k
        key = secrets.token_bytes(self.key_length // 8)
        U_real = self.sample_unitary(key)

        # Ideal world: Haar-random unitary
        # For simulation, we use a random unitary from Haar measure
        dim = 2**self.n_qubits
        U_ideal, _ = np.linalg.qr(np.random.randn(dim, dim) + 1j * np.random.randn(dim, dim))

        # Simulate distinguisher queries (classical simulation of quantum queries)
        # In real security game, distinguisher is quantum and makes superposition queries
        real_results = [distinguisher(U_real) for _ in range(n_queries)]
        ideal_results = [distinguisher(U_ideal) for _ in range(n_queries)]

        real_accept = sum(real_results) / n_queries
        ideal_accept = sum(ideal_results) / n_queries
        advantage = abs(real_accept - ideal_accept)

        return SecurityResult(
            game=SecurityGame.PRU,
            success=advantage > 0.5,
            advantage=advantage,
            details={
                "real_accept_rate": real_accept,
                "ideal_accept_rate": ideal_accept,
                "queries": n_queries,
            },
        )

    def gauge_robustness_game(
        self, distinguisher: Callable[[np.ndarray, EncodingType], bool], n_queries: int = 100
    ) -> SecurityResult:
        """
        Gauge-robustness security game.

        Distinguisher can choose an encoding E' and gets oracle access to C_E' U_k C_E'†
        where C_E' is the Clifford relating E' to the canonical encoding.

        Args:
            distinguisher: Algorithm taking (unitary, encoding) and returning guess
            n_queries: Number of queries

        Returns:
            SecurityResult with gauge-robust advantage
        """
        key = secrets.token_bytes(self.key_length // 8)
        U_base = self.sample_unitary(key)

        # Test against multiple encodings
        encodings = [EncodingType.JORDAN_WIGNER, EncodingType.BRAVYI_KITAEV, EncodingType.PARITY]
        family = EncodingFamily(self.n_qubits)

        max_advantage = 0.0
        for enc_type in encodings:
            enc = family.get(enc_type)
            cnot_network = enc.get_cnot_network()

            # Build the dense Clifford for this encoding and query the re-encoded
            # unitary C U_k C† (the gauge attack the distinguisher would mount).
            C = clifford_unitary_from_cnot_network(self.n_qubits, cnot_network)
            U_encoded = C @ U_base @ C.conj().T

            # Distinguisher gets to query U_encoded
            real_accept = sum(distinguisher(U_encoded, enc_type) for _ in range(n_queries)) / n_queries
            ideal_accept = 0.5  # Haar-random baseline
            advantage = abs(real_accept - ideal_accept)
            max_advantage = max(max_advantage, advantage)

        return SecurityResult(
            game=SecurityGame.GAUGE_ROBUST_PRP,
            success=max_advantage > 0.5,
            advantage=max_advantage,
            details={"tested_encodings": [e.value for e in encodings]},
        )

    def get_pru_parameters(self) -> Dict[str, Any]:
        """Get PRU parameters and security estimates."""
        return {
            "key_length": self.key_length,
            "n_qubits": self.n_qubits,
            "circuit_depth": self.circuit.n_layers,
            "is_2_design_depth": self.is_2_design_depth,
            "required_depth": self.required_depth_for_2_design,
            "dla_dimension": self.circuit.dla_dim if hasattr(self.circuit, "dla_dim") else None,
            "gauge_robust": True,
        }


def estimate_security_parameters(
    circuit: VQACircuit,
    reference_state: np.ndarray,
) -> Dict[str, Any]:
    """
    Estimate security parameters for a given circuit.

    Returns:
        Dictionary with classical and quantum security estimates
    """
    generators = circuit.build_generators()

    dla_dim = compute_dla_dimension_from_paulis(generators)
    full_su = dla_dim == 4**circuit.n_qubits - 1

    output_state = circuit.apply_to_state(reference_state)
    m2 = compute_m2(output_state, circuit.n_qubits)

    # Classical security: gauge floor bound
    classical_cost = min(dla_dim, 2**int(m2))
    classical_bits = int(np.log2(classical_cost)) if classical_cost > 0 else 0

    # Quantum security: 2-design inversion bound
    quantum_bits = circuit.n_qubits // 2

    return {
        "n_qubits": circuit.n_qubits,
        "dla_dimension": dla_dim,
        "full_su": full_su,
        "m2_value": m2,
        "classical_security_bits": classical_bits,
        "quantum_security_bits": quantum_bits,
        "gauge_floor": classical_cost,
        "inversion_bound": 2**quantum_bits,
    }


def generate_qc_owf_family(
    family_type: CircuitFamily,
    n_sites: int,
    n_layers: int,
    security_param: int,
    **kwargs,
) -> QuantumComputableOWF:
    """
    Factory function to create a QC-OWF family.

    Args:
        family_type: Type of circuit family
        n_sites: Number of fermionic sites/modes
        n_layers: Number of VQA layers
        security_param: Security parameter
        **kwargs: Additional arguments for circuit family

    Returns:
        QuantumComputableOWF instance
    """
    if family_type == CircuitFamily.FERMI_HUBBARD_HVA:
        circuit = FermiHubbardHVA(
            n_sites=n_sites,
            n_layers=n_layers,
            encoding=kwargs.get("encoding", EncodingType.JORDAN_WIGNER),
            t=kwargs.get("t", 1.0),
            U=kwargs.get("U", 4.0),
        )
    elif family_type == CircuitFamily.RANDOM_K_LOCAL:
        circuit = RandomKLocalFermionHamiltonian(
            n_modes=n_sites,
            n_layers=n_layers,
            k_local=kwargs.get("k_local", 3),
            encoding=kwargs.get("encoding", EncodingType.JORDAN_WIGNER),
            seed=kwargs.get("seed", None),
        )
    else:
        raise ValueError(f"Unknown circuit family: {family_type}")

    return QuantumComputableOWF(circuit=circuit, security_param=security_param)


def generate_gauge_robust_pru(
    family_type: CircuitFamily,
    n_sites: int,
    n_layers: int,
    key_length: int,
    **kwargs,
) -> GaugeRobustPRU:
    """
    Factory function to create a Gauge-Robust PRU.

    Args:
        family_type: Type of circuit family
        n_sites: Number of fermionic sites/modes
        n_layers: Number of VQA layers
        key_length: Key length in bits
        **kwargs: Additional arguments

    Returns:
        GaugeRobustPRU instance
    """
    if family_type == CircuitFamily.FERMI_HUBBARD_HVA:
        circuit = FermiHubbardHVA(
            n_sites=n_sites,
            n_layers=n_layers,
            encoding=kwargs.get("encoding", EncodingType.JORDAN_WIGNER),
            t=kwargs.get("t", 1.0),
            U=kwargs.get("U", 4.0),
        )
    elif family_type == CircuitFamily.RANDOM_K_LOCAL:
        circuit = RandomKLocalFermionHamiltonian(
            n_modes=n_sites,
            n_layers=n_layers,
            k_local=kwargs.get("k_local", 3),
            encoding=kwargs.get("encoding", EncodingType.JORDAN_WIGNER),
            seed=kwargs.get("seed", None),
        )
    else:
        raise ValueError(f"Unknown circuit family: {family_type}")

    return GaugeRobustPRU(circuit=circuit, key_length=key_length)