"""
Legacy quantum cryptographic primitives (kept for API stability).

The constructions with actual security statements live in
``crypto.puzzles`` (research document Version 5.0, Sections 4 and 7.2):

* ``XHOGPuzzle`` -- classically-secure one-way puzzle / inefficient-verifier
  proof of quantumness with PROVEN correctness and classical security
  reducing to XQUATH;
* the Khurana-Tomer (arXiv:2409.15248) route: one-way puzzles secure against
  quantum adversaries under one average-case hardness conjecture (AH), via the
  derived distribution of KT Theorem 5.1 (``kt_theorem51_sample``);
  ``NextBitPuzzle`` is the simpler native variant (security from Conjecture NAH).

The two classes below predate that repair and should NOT be read as secure
constructions:

1. ``QuantumComputableOWF`` measures one output of a VQA circuit. Its
   original "gauge-floor" security argument was invalid: Proposition 1 of the
   encoding-gauge paper is an UPPER bound on the cost of the known classical
   simulators (Lie-algebraic, stabilizer-rank), i.e. large dim(g) and M2 are
   necessary for hardness, not sufficient. ``get_security_parameters``
   therefore reports that quantity as a *simulation barrier* diagnostic and
   no security bits.
2. ``GaugeRobustPRU`` keys a Family-B circuit with PRF-derived angles. An
   approximate 2-design is NOT a PRU (the Clifford group is a 3-design yet
   efficiently distinguishable from Haar), so PRU security is a conjecture
   (research document Sec. 7.3, Conjecture PRU). "Gauge-robustness" -- security
   when the distinguisher queries C U_k C^dag for an efficient Clifford C -- is
   implied by ordinary PRU security for every PRU, since the distinguisher can
   apply C itself; it is not an additional property of this construction.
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
    """Diagnostics for the legacy ``QuantumComputableOWF`` (NOT security levels).

    * ``simulation_barrier_bits`` = floor(log2 min(dim g, 2^floor(M2))): the log
      of the cost scale of the two KNOWN classical simulators (Lie-algebraic,
      stabilizer-rank). By Proposition 1 this is an upper bound on what those
      simulators need, i.e. a necessary-condition filter ("not killed by the
      known methods, in any encoding"), never a lower bound on all attacks.
    * ``classical_security_bits`` / ``quantum_security_bits`` are always None:
      no unconditional bit-security estimate exists for this construction.
      Conditional security statements are in ``crypto.puzzles``.
    * ``quantum_security_applicable`` (kept for API stability) only records
      that the full-DLA / universality precondition holds; it does not
      establish security.
    """

    security_parameter: int  # n
    simulation_barrier_bits: int
    n_qubits: int
    n_layers: int
    dla_dimension: int
    m2_value: float
    quantum_security_applicable: bool = False
    encoding: EncodingType = EncodingType.JORDAN_WIGNER
    classical_security_bits: Optional[int] = None
    quantum_security_bits: Optional[int] = None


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

    def evaluate_to_params(
        self,
        input_data: bytes,
        n_params: int,
        param_range: float = 2 * np.pi,
        angle_bits: int = 32,
    ) -> np.ndarray:
        """Evaluate the PRF to angles on the grid {param_range * k / 2^angle_bits}.

        ``angle_bits`` <= 3 is rejected for rotation angles (param_range = 2 pi):
        the grid {k pi/4} contains only Clifford rotations exp(-i phi P), so the
        keyed circuits would be classically simulable (research document
        Sec. 7.2, corrected Lemma D3).
        """
        if angle_bits <= 3 and np.isclose(param_range, 2 * np.pi):
            raise ValueError("angle grids with <= 3 bits contain only Clifford rotations")
        bits = self.evaluate(input_data, n_params * angle_bits)
        params = []
        for i in range(n_params):
            param_bits = bits[i * angle_bits : (i + 1) * angle_bits]
            value = sum(int(b) << j for j, b in enumerate(param_bits)) / (2 ** angle_bits)
            params.append(value * param_range)
        return np.array(params)


class QuantumComputableOWF:
    """
    LEGACY single-output measurement function (kept for API stability; see the
    module docstring and ``crypto.puzzles`` for the repaired constructions).

    Construction:
    fₙ(x, θ) = measure(U(θ) |ψ_ref(x)⟩) in computational basis, θ = PRF(x)

    Known problems with reading this as a one-way puzzle (research document
    Sec. 7.2): (a) with a single recorded sample, re-running the honest key
    reproduces it only with probability sum_x p(x)^2 ~ 2/2^n, so correctness
    fails; (b) if θ is not tied to x, the identity key (θ = 0) with
    |ψ_ref⟩ = |m⟩ trivially verifies; (c) the original classical-security
    argument used the gauge floor (an upper bound on known simulators) as a
    lower bound on all attacks. ``XHOGPuzzle`` and ``NextBitPuzzle`` fix (a)-(c).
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
        # Delegate to the circuit's own compute_dla_dimension(), which dispatches
        # to the correct closure (grouped generators for Fermi-Hubbard HVA,
        # single-Pauli for the random k-local family) -- this is the single
        # source of truth for "what is dim(g) for this circuit".
        self.dla_dim = self.circuit.compute_dla_dimension()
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
        """Diagnostics (not security levels): see ``QCParameters``.

        ``simulation_barrier_bits`` is the log of min(dim g, 2^floor(M2)) -- the
        cost scale of the two known simulators -- and both security-bit fields
        are None, because no unconditional estimate exists (the former
        "2-design inversion bound" n/2 had no derivation for an adversary that
        knows the circuit family).
        """
        barrier = min(self.dla_dim, 2 ** int(self.m2_value))
        barrier_bits = int(np.log2(barrier)) if barrier > 0 else 0

        return QCParameters(
            security_parameter=self.n,
            simulation_barrier_bits=barrier_bits,
            n_qubits=self.n_qubits,
            n_layers=self.circuit.n_layers,
            dla_dimension=self.dla_dim,
            m2_value=self.m2_value,
            quantum_security_applicable=self.is_full_su,
            encoding=self.circuit.encoding_type,
        )


class GaugeRobustPRU:
    """
    CANDIDATE pseudorandom unitary (security is conjectural).

    Construction:
    U_k = U(θ_k) where θ_k = F(k, ·) for a quantum-secure PRF F

    Status (research document Sec. 7.3): full DLA plus sufficient depth make the
    ensemble an approximate 2-design (diagonal-sector theory, D1-D4'), but a
    2-design is not a PRU; PRU security of this family is Conjecture PRU. PRUs
    are known to exist from quantum-secure OWFs (Ma & Huang, arXiv:2410.10116),
    which the PRF already assumes, so this class is a structured candidate, not
    a new existence result. Re-encoding robustness (querying C U_k C^dag for an
    efficient Clifford C) follows from PRU security by a trivial reduction for
    any PRU and is not an extra property.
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
        """Check whether the circuit can plausibly form an approximate 2-design
        on the FULL 2^n-dimensional space.

        This requires BOTH: (a) the generating Lie algebra is the full
        su(2^n) -- a symmetry-restricted DLA (e.g. Fermi-Hubbard HVA) can only
        ever approximate a design *within its sector*, never on the full
        space, regardless of depth; and (b) sufficient depth (Brandão-Harrow-
        Horodecki: O(n^3) for local circuits; the bound used here is a
        conservative placeholder, not derived for this specific ansatz).
        """
        self.dla_dim = self.circuit.compute_dla_dimension()
        self.dla_is_full_su = self.dla_dim == 4 ** self.n_qubits - 1

        required_depth = self.n_qubits**3  # Conservative bound
        self.has_sufficient_depth = self.circuit.n_layers >= required_depth
        self.is_2_design_depth = self.dla_is_full_su and self.has_sufficient_depth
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

        # Ideal world: Haar-random unitary (QR with the R-diagonal phase fix;
        # a bare QR of a Ginibre matrix is NOT Haar-distributed)
        from ..utils.helpers import haar_random_unitary

        U_ideal = haar_random_unitary(self.n_qubits)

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
        Re-encoding game: the distinguisher chooses an encoding E' and queries
        C_E' U_k C_E'^dag (C_E' = the CNOT-network Clifford relating E' to JW);
        the ideal world is C_E' H C_E'^dag for a Haar-random H (itself Haar).

        This game is implied by the standard PRU game for ANY PRU: a reduction
        given oracle U simulates C U C^dag by applying the efficient Clifford
        C^dag before and C after each query. It is kept as an executable
        illustration, not as evidence of an extra security property.

        Returns:
            SecurityResult with the largest empirical advantage over encodings
        """
        from ..utils.helpers import haar_random_unitary

        key = secrets.token_bytes(self.key_length // 8)
        U_base = self.sample_unitary(key)

        encodings = [EncodingType.JORDAN_WIGNER, EncodingType.BRAVYI_KITAEV, EncodingType.PARITY]
        family = EncodingFamily(self.n_qubits)

        max_advantage = 0.0
        for enc_type in encodings:
            C = clifford_unitary_from_cnot_network(
                self.n_qubits, family.get(enc_type).get_cnot_network()
            )
            U_real = C @ U_base @ C.conj().T
            H = haar_random_unitary(self.n_qubits)
            U_ideal = C @ H @ C.conj().T
            real_accept = sum(distinguisher(U_real, enc_type) for _ in range(n_queries)) / n_queries
            ideal_accept = sum(distinguisher(U_ideal, enc_type) for _ in range(n_queries)) / n_queries
            max_advantage = max(max_advantage, abs(real_accept - ideal_accept))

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
            "dla_dimension": self.dla_dim,
            "dla_is_full_su": self.dla_is_full_su,
            "has_sufficient_depth": self.has_sufficient_depth,
            "is_2_design_depth": self.is_2_design_depth,
            "required_depth": self.required_depth_for_2_design,
            "security": "conjectural (research document Sec. 7.3, Conjecture PRU)",
            "reencoding_robustness": "implied by PRU security for every PRU (trivial reduction)",
        }


def estimate_security_parameters(
    circuit: VQACircuit,
    reference_state: np.ndarray,
) -> Dict[str, Any]:
    """
    Necessary-condition diagnostics for a circuit (NOT security estimates).

    ``simulation_barrier_bits`` = log2 min(dim g, 2^floor(M2)) is the log of the
    cost scale of the two KNOWN classical simulators. Proposition 1 makes this
    an upper bound on what those simulators need -- large values are necessary
    for hardness ("not killed by the known methods, in any encoding"), not
    sufficient. ``full_su`` records the universality precondition used by the
    worst-case hardness argument (research document Sec. 7.7). The security-bit
    fields are None: conditional security statements live in
    ``crypto.puzzles``.
    """
    dla_dim = circuit.compute_dla_dimension()
    full_su = dla_dim == 4**circuit.n_qubits - 1

    output_state = circuit.apply_to_state(reference_state)
    m2 = compute_m2(output_state, circuit.n_qubits)

    barrier = min(dla_dim, 2**int(m2))
    barrier_bits = int(np.log2(barrier)) if barrier > 0 else 0

    return {
        "n_qubits": circuit.n_qubits,
        "dla_dimension": dla_dim,
        "full_su": full_su,
        "m2_value": m2,
        "simulation_barrier_bits": barrier_bits,
        "simulation_barrier": barrier,
        "classical_security_bits": None,
        "quantum_security_applicable": full_su,
        "quantum_security_bits": None,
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
            # Default matches RandomKLocalFermionHamiltonian's own default:
            # mixed odd+even Majorana degree, required to reach the full
            # su(2^n) (a single degree is confined by parity superselection).
            k_local=kwargs.get("k_local", (3, 4)),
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
            # Default matches RandomKLocalFermionHamiltonian's own default:
            # mixed odd+even Majorana degree, required to reach the full
            # su(2^n) (a single degree is confined by parity superselection).
            k_local=kwargs.get("k_local", (3, 4)),
            encoding=kwargs.get("encoding", EncodingType.JORDAN_WIGNER),
            seed=kwargs.get("seed", None),
        )
    else:
        raise ValueError(f"Unknown circuit family: {family_type}")

    return GaugeRobustPRU(circuit=circuit, key_length=key_length)