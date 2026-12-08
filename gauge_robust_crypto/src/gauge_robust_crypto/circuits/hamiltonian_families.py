"""
Circuit families for Certified Majorana Circuits.

This module implements two explicit circuit families with structurally
different DLA behavior:

1. Fermi-Hubbard Hamiltonian Variational Ansatz (HVA; paper, Appendix D) -- physically motivated,
   but its hopping/interaction generators conserve spin-up and spin-down
   particle number separately (proved: ``verify_charge_conservation``), so the
   DLA is confined to a symmetry sector and provably CANNOT reach su(2^n)
   (bound: ``symmetry_dla_upper_bound``). It remains a candidate source of
   *classical* simulation hardness (the bound is still exponential in n), but
   not of a full-space unitary 2-design.

2. Random k-local (SYK-type) Fermion Hamiltonians (Family B) -- with MIXED
   Majorana monomial degree (default), they generate the full su(2^n): exact
   closures at n=5,6,7,8, and a per-instance certificate (``certify_full_dla``)
   at every n. This family underlies the certified sampling family and the
   one-way puzzles (paper, Sections 4-7).

See each class's docstring for the precise claims and how they were verified.
"""

from __future__ import annotations

import numpy as np
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional, Tuple, Dict, Union, Callable, Sequence
from enum import Enum
from math import comb
import itertools
from functools import lru_cache

from ..core import (
    FermionToQubitEncoding,
    EncodingType,
    PauliString,
    PauliSum,
    EncodingFamily,
    JordanWignerEncoding,
    BravyiKitaevEncoding,
    ParityEncoding,
    TernaryTreeEncoding,
    CliffordUnitary,
    clifford_unitary_from_cnot_network,
    compute_dla_dimension,
    compute_dla_dimension_from_paulis,
    compute_dla_dimension_from_pauli_sums,
    compute_dla_basis,
    is_su_algebra,
    compute_m2,
)
from ..core.encodings import _unpack_pauli, _pack_pauli, pauli_sum_to_dense
from ..core.pauli_fast import FastPauli, apply_rotation_sequence
from math import pi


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
    # Random k-local specific: Majorana monomial degree(s). Mixed odd+even
    # degrees (the default) are required to generate the full su(2^n); a
    # single degree confines the DLA to one fermion-parity sector (~half).
    k_local: Union[int, Tuple[int, ...]] = (3, 4)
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
        elif encoding_type in (EncodingType.BRAVYI_KITAEV, EncodingType.BRAVYI_KITAEV_TREE):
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

    def build_grouped_generators(self) -> List[PauliSum]:
        """Build the circuit's *grouped* generators: one PauliSum per
        independent circuit parameter, as actually applied by
        ``_compute_unitary`` (``exp(-i*theta_k*H_k)`` per parameter).

        The DLA of the ansatz is generated by these grouped ``H_k``, not by
        their individual Pauli terms (which is what ``build_generators()``
        returns, decomposed for other purposes such as Hamiltonian assembly).
        For circuits where every generator already IS a single Pauli term with
        its own independent parameter (e.g. the random k-local family), the two
        coincide and this default wraps ``build_generators()`` as singleton
        PauliSums. ``FermiHubbardHVA`` overrides this, since several Pauli
        terms there share one parameter per hopping bond / interaction site.
        """
        from ..core.encodings import _pack_pauli

        return [{_pack_pauli(g): 1.0} for g in self.build_generators()]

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
        """Compute the DLA dimension of this circuit's *grouped* generators
        (the physically correct quantity -- see ``build_grouped_generators``).

        Dispatches to the fast single-Pauli closure when every generator is a
        singleton (the common case: each Pauli term has its own parameter),
        and to the general PauliSum closure otherwise (multi-term generators
        sharing one parameter, e.g. Fermi-Hubbard HVA).
        """
        grouped = self.build_grouped_generators()
        if grouped and all(len(g) <= 1 for g in grouped):
            paulis = [
                _unpack_pauli(x, z, self.n_qubits)
                for g in grouped
                for (x, z) in g.keys()
            ]
            return compute_dla_dimension_from_paulis(paulis)
        return compute_dla_dimension_from_pauli_sums(grouped, self.n_qubits)

    def compute_m2_output(self, reference_state: np.ndarray) -> float:
        """Compute M₂ of the output state."""
        output = self.apply_to_state(reference_state)
        return compute_m2(output, self.n_qubits)

    def _rebuild_with_encoding(self, encoding: EncodingType) -> "VQACircuit":
        """Return the SAME fermionic circuit (same generators, same parameter
        layout) built natively in another fermion-to-qubit encoding."""
        raise NotImplementedError(
            f"{type(self).__name__} has no fermionic description to re-encode"
        )

    def occupations_of(self, state: np.ndarray, tol: float = 1e-8) -> List[int]:
        """Occupation numbers of a fermionic occupation-number eigenstate
        (expressed in this circuit's encoding). Raises if ``state`` is not an
        occupation eigenstate."""
        idx = np.arange(state.shape[0], dtype=np.int64)
        occ = []
        for mode in range(self.encoding.n_modes):
            val = 0.0 + 0.0j
            for coeff, pauli in self.encoding.number_operator_pauli_terms(mode):
                val += coeff * np.vdot(state, FastPauli.from_pauli_string(pauli).apply(state, idx))
            r = int(round(val.real))
            if abs(val.real - r) > tol or r not in (0, 1) or abs(val.imag) > tol:
                raise ValueError(
                    "reference state is not a fermionic occupation-number eigenstate "
                    f"(<n_{mode}> = {val})"
                )
            occ.append(r)
        return occ

    def verify_gauge_invariance(
        self,
        reference_state: np.ndarray,
        encodings: Optional[List[EncodingType]] = None,
        parameters: Optional[np.ndarray] = None,
    ) -> Dict[EncodingType, Dict[str, float]]:
        """
        Verify encoding invariance of dim(g) and M2 (paper, Appendix E) GENUINELY.

        For every encoding E the circuit is rebuilt from scratch with E's own
        Majorana operators (``_rebuild_with_encoding``), the reference state is
        re-prepared as the same fermionic occupation state in E
        (``FermionToQubitEncoding.occupation_state``), and the same circuit
        parameters are applied. Equal dim(g) and M2 across encodings is then a
        nontrivial check that the encodings are valid and Clifford-equivalent,
        unlike conjugating one fixed generator set by an arbitrary Clifford
        (which is invariant by construction and checks nothing about the
        encodings). Pauli weights, which are gauge-COVARIANT, are reported too.

        Returns dict mapping encoding -> {"dla_dim", "m2", "max_weight"}.
        """
        if encodings is None:
            encodings = [EncodingType.JORDAN_WIGNER, EncodingType.BRAVYI_KITAEV, EncodingType.PARITY]
        occupations = self.occupations_of(reference_state)
        if parameters is None:
            parameters = np.random.uniform(0, 2 * np.pi, size=self.get_parameter_count())

        results = {}
        for enc_type in encodings:
            circ = self._rebuild_with_encoding(enc_type)
            ref = circ.encoding.occupation_state(occupations)
            out = circ.apply_to_state(ref, parameters)
            grouped = circ.build_grouped_generators()
            max_weight = max(
                (bin(x | z).count("1") for g in grouped for (x, z) in g.keys()), default=0
            )
            results[enc_type] = {
                "dla_dim": circ.compute_dla_dimension(),
                "m2": compute_m2(out, circ.n_qubits),
                "max_weight": max_weight,
            }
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
        """Decompose each hopping/interaction term into its constituent Pauli
        strings. Used for Hamiltonian assembly and diagnostics -- NOT the
        correct input for the DLA, since several terms returned here share one
        circuit parameter (see ``build_grouped_generators`` for that)."""
        generators = []

        for layer in range(self.n_layers):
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

            if hop_up_terms:
                generators.extend(hop_up_terms)
                generators.extend(hop_down_terms)

            # Interaction terms: n_{i,↑} n_{i,↓}
            for i in range(self.n_sites):
                terms = self.encoding.interaction_term_pauli(i)
                generators.extend(terms)

        return generators

    def build_grouped_generators(self) -> List[PauliSum]:
        """The true HVA generators: one Hermitian PauliSum per hopping bond
        and per on-site interaction -- exactly what shares one parameter in
        ``_compute_unitary``. This (not ``build_generators()``) is the correct
        input for the DLA. Layers are not repeated here: the DLA is generated
        by the *set* of distinct generators, and repeating identical physical
        operators across layers cannot enlarge it.
        """
        generators = []
        for i in range(self.n_sites - 1):
            for off in (0, self.n_sites):
                generators.append(self.encoding.hopping_term_sparse(i + off, i + 1 + off))

        if self.boundary_condition == "periodic":
            generators.append(self.encoding.hopping_term_sparse(self.n_sites - 1, 0))
            generators.append(
                self.encoding.hopping_term_sparse(2 * self.n_sites - 1, self.n_sites)
            )

        for i in range(self.n_sites):
            generators.append(self.encoding.interaction_term_sparse(i))

        return generators

    def _rebuild_with_encoding(self, encoding: EncodingType) -> "FermiHubbardHVA":
        return FermiHubbardHVA(
            n_sites=self.n_sites,
            n_layers=self.n_layers,
            t=self.t,
            U=self.U,
            encoding=encoding,
            boundary_condition=self.boundary_condition,
        )

    def conserved_charge_operators(self) -> Tuple[np.ndarray, np.ndarray]:
        """Dense total spin-up / spin-down particle-number operators N_up,
        N_down. Every HVA generator commutes with both by construction
        (hopping conserves each spin species separately; interaction is
        diagonal in the number basis) -- see ``verify_charge_conservation``
        and the symmetry bound this implies (``symmetry_dla_upper_bound``)."""
        dim = 2 ** self.n_qubits
        n_up = np.zeros((dim, dim), dtype=complex)
        n_down = np.zeros((dim, dim), dtype=complex)
        for mode in range(2 * self.n_sites):
            n_mode = sum(c * mat for c, mat in self.encoding.number_operator_mat(mode))
            if mode < self.n_sites:
                n_up += n_mode
            else:
                n_down += n_mode
        return n_up, n_down

    def verify_charge_conservation(self, tol: float = 1e-9) -> bool:
        """Numerically verify (small n) that every grouped generator commutes
        with N_up and N_down -- the hypothesis behind
        ``symmetry_dla_upper_bound``, checked as a runtime consistency test
        rather than assumed."""
        n_up, n_down = self.conserved_charge_operators()
        for g in self.build_grouped_generators():
            M = pauli_sum_to_dense(g, self.n_qubits)
            if np.max(np.abs(M @ n_up - n_up @ M)) > tol:
                return False
            if np.max(np.abs(M @ n_down - n_down @ M)) > tol:
                return False
        return True

    @staticmethod
    def symmetry_dla_upper_bound(n_sites: int) -> int:
        """Closed-form upper bound on dim(g) from U(1)xU(1) charge
        conservation (spin-up and spin-down particle number are each
        separately conserved). Since every generator commutes with both
        charges, the DLA lies in their joint commutant, which is
        block-diagonal over the C(2*n_sites, n_sites)^2 joint (N_up, N_down)
        sectors; the largest such block has dimension C(2*n_sites, n_sites)
        (the maximal single-charge sector, e.g. N_up = n_sites), so the
        traceless algebra acting within it has dimension at most
        C(2*n_sites, n_sites)^2 - 1. NOTE: this bound is proved (charge
        conservation is checked by ``verify_charge_conservation``); whether it
        is saturated is open -- exact small-n data (n=4: 24/35, n=6: 343/399)
        shows it is not tight, and the true asymptotic scaling of dim(g) is
        not established here.
        """
        return comb(2 * n_sites, n_sites) ** 2 - 1

    def compute_dla_dimension_charge_sector(
        self,
        tol: float = 1e-8,
        batch: int = 256,
        max_dim: Optional[int] = None,
        verbose: bool = False,
    ) -> int:
        """Exact grouped-generator DLA dimension via charge-sector decomposition.

        Because every grouped generator commutes with N_up and N_down (proved;
        ``verify_charge_conservation``), each generator is block-diagonal over
        the joint (N_up, N_down) charge sectors. An operator in the DLA is
        therefore fully described by its list of blocks -- a vector of length
        sum_i d_i^2 = C(2L, L)^2 (e.g. 4,900 at L=4 instead of the dense 4^n =
        65,536), and all Lie brackets can be computed blockwise on small dense
        matrices. Combined with batched Gram-Schmidt against an orthonormal
        basis, this makes the exact n=8 computation tractable (the sparse
        grouped closure of the core package is exact only up to n=6).

        Correctness note: the closure brackets new elements against the
        GENERATORS only; this suffices because the smallest subspace containing
        the generators and closed under ad_g for every generator g is already
        the generated Lie algebra (standard: by Jacobi, ad_[x,y] = [ad_x, ad_y],
        so closure under generator-adjoints implies closure under all brackets).

        Returns the exact DLA dimension (or ``max_dim`` if capped).
        """
        n_up, n_down = self.conserved_charge_operators()
        for N in (n_up, n_down):
            if np.max(np.abs(N - np.diag(np.diag(N)))) > 1e-9:
                raise ValueError(
                    "the charge-sector method needs number operators that are diagonal "
                    "in the computational basis (Jordan-Wigner, parity, Bravyi-Kitaev); "
                    f"{self.encoding_type.value} is not -- dim(g) is encoding-invariant, "
                    "so compute it in Jordan-Wigner instead"
                )
        up_diag = np.rint(np.real(np.diag(n_up))).astype(int)
        dn_diag = np.rint(np.real(np.diag(n_down))).astype(int)
        sector_key = up_diag * (self.n_sites + 1) + dn_diag
        order = np.argsort(sector_key, kind="stable")
        sorted_keys = sector_key[order]
        # contiguous slices per sector
        boundaries = [0] + list(np.nonzero(np.diff(sorted_keys))[0] + 1) + [len(sorted_keys)]
        slices = [
            (boundaries[i], boundaries[i + 1]) for i in range(len(boundaries) - 1)
        ]
        vec_len = sum((b - a) ** 2 for a, b in slices)

        def to_blocks(M: np.ndarray) -> List[np.ndarray]:
            P = M[np.ix_(order, order)]
            blocks = []
            off_block_max = 0.0
            for a, b in slices:
                blocks.append(np.ascontiguousarray(P[a:b, a:b]))
                off_block_max = max(off_block_max, float(np.max(np.abs(P[a:b, b:]))) if b < P.shape[0] else 0.0)
            if off_block_max > 1e-9:
                raise ValueError(
                    f"generator not block-diagonal over charge sectors "
                    f"(off-block magnitude {off_block_max:.2e}) -- charge "
                    f"conservation violated?"
                )
            return blocks

        def vec(blocks: List[np.ndarray]) -> np.ndarray:
            return np.concatenate([blk.reshape(-1) for blk in blocks])

        def unvec(v: np.ndarray) -> List[np.ndarray]:
            blocks = []
            pos = 0
            for a, b in slices:
                d = b - a
                blocks.append(v[pos : pos + d * d].reshape(d, d))
                pos += d * d
            return blocks

        def bracket(A: List[np.ndarray], B: List[np.ndarray]) -> List[np.ndarray]:
            return [a @ b - b @ a for a, b in zip(A, B)]

        gen_blocks = [
            to_blocks(1j * pauli_sum_to_dense(g, self.n_qubits))
            for g in self.build_grouped_generators()
        ]

        # Orthonormal basis rows (complex; the DLA consists of anti-Hermitian
        # operators, a real form, so complex span dimension = real dimension).
        Q = np.zeros((0, vec_len), dtype=complex)

        def add_batch(vecs: List[np.ndarray]) -> List[List[np.ndarray]]:
            """Project a candidate batch against Q (batched matmuls),
            orthonormalize survivors within the batch, extend Q. New basis
            vectors are unvec'd back to block-operators for the frontier
            (any vector in the span is a valid algebra element)."""
            nonlocal Q
            if not vecs:
                return []
            V = np.stack(vecs)
            for _ in range(2):  # two passes for numerical stability
                if Q.shape[0]:
                    V = V - (V @ Q.conj().T) @ Q
            new_rows: List[np.ndarray] = []
            for i in range(V.shape[0]):
                v = V[i]
                for w in new_rows:
                    v = v - (w.conj() @ v) * w
                nv = np.linalg.norm(v)
                if nv > tol:
                    new_rows.append(v / nv)
            if new_rows:
                Q = np.vstack([Q] + new_rows)
            return [unvec(r) for r in new_rows]

        frontier = add_batch([vec(g) for g in gen_blocks])
        while frontier:
            new_frontier: List[List[np.ndarray]] = []
            cands: List[np.ndarray] = []
            for A in frontier:
                for G in gen_blocks:
                    cands.append(vec(bracket(A, G)))
                    if len(cands) >= batch:
                        new_frontier.extend(add_batch(cands))
                        cands = []
                        if max_dim and Q.shape[0] >= max_dim:
                            return Q.shape[0]
            new_frontier.extend(add_batch(cands))
            if verbose:
                print(f"  basis size {Q.shape[0]} (+{len(new_frontier)} new)")
            if max_dim and Q.shape[0] >= max_dim:
                return Q.shape[0]
            frontier = new_frontier
        return Q.shape[0]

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
    Random k-local Fermion Hamiltonian circuit family (SYK-type).

    The Hamiltonian is a sum over degree-k Majorana monomials:
    H = Σ_{k in majorana_degrees} Σ_{S ⊆ [n], |S|=k} J_S O_S(S)

    where J_S ~ N(0, 1/√C(n,k)) and O_S is a random degree-k Majorana monomial
    on modes S (each mode contributing γ_{2j} or γ_{2j+1} at random).

    The generators are applied in a uniformly random order, drawn with the
    flavours and public.

    Fermion parity Π = Z^{⊗n} anticommutes with every individual Majorana
    operator, so a degree-k monomial commutes with Π iff k is even. Consequently:
    - Only even degrees: the DLA is confined to su(2^{n-1}) ⊕ su(2^{n-1}), of
      dimension 2*4^{n-1} - 2 (paper, Proposition 3.2); n=6, k=4 attains 2046.
    - A single odd degree k is confined to the monomials whose size is 2 or 3
      (k = 3 mod 4) or 1 or 2 (k = 1 mod 4) modulo 4, about half of su(2^n);
      n=6, k=3 attains 2080.
    - The default degrees {3, 4} generate the full su(2^n) for all but a few
      flavour draws (paper, Theorem 3.4); ``certify_full_dla`` checks an instance.
    """

    def __init__(
        self,
        n_modes: int,
        k_local: Union[int, Sequence[int]] = (3, 4),
        n_layers: int = 1,
        encoding: EncodingType = EncodingType.JORDAN_WIGNER,
        seed: Optional[int] = None,
        coupling_scale: float = 1.0,
        _draws: Optional[List[Tuple[Tuple[int, ...], Tuple[int, ...], float]]] = None,
    ):
        """
        Initialize random k-local Hamiltonian circuit.

        Args:
            n_modes: Number of fermionic modes (qubits)
            k_local: Majorana monomial degree(s). A single int confines the
                DLA to one fermion-parity sector (~half of su(2^n)); the
                default mixed (odd, even) pair generates the full su(2^n).
            n_layers: Number of circuit layers
            encoding: Fermion-to-qubit encoding
            seed: Random seed for reproducibility
            coupling_scale: Scale of random couplings
        """
        self.n_modes = n_modes
        self.k_local = k_local  # preserved exactly as given (introspection)
        self.majorana_degrees: Tuple[int, ...] = (
            (k_local,) if isinstance(k_local, int) else tuple(k_local)
        )
        self.coupling_scale = coupling_scale
        self.seed = seed
        self.rng = np.random.default_rng(seed)

        super().__init__(n_modes, n_layers, encoding)

        # Generate random Hamiltonian (or rebuild it from recorded draws when the
        # same fermionic instance is re-expressed in another encoding)
        self._fast = None
        self._recipes_cache = None
        self.hamiltonian_terms = self._generate_hamiltonian(_draws)
        self.generators = self.build_generators()

    @property
    def preserves_fermion_parity(self) -> bool:
        """True iff every included Majorana degree is even, i.e. the DLA is
        confined to a fixed-parity sector rather than spanning the full
        su(2^n) (see class docstring)."""
        return all(k % 2 == 0 for k in self.majorana_degrees)

    def _generate_hamiltonian(
        self, draws: Optional[List[Tuple[Tuple[int, ...], Tuple[int, ...], float]]] = None
    ) -> List[Tuple[float, PauliString]]:
        """Generate random k-local Hamiltonian terms across all configured
        Majorana degrees.

        Each term is a random Majorana monomial γ_{a_1}…γ_{a_k} on a k-subset of
        modes, where for every selected mode a random Majorana type (γ_{2j} or
        γ_{2j+1}) is drawn, with a real Gaussian coupling. The Hermitian
        generator is h_S = γ_{a_1}…γ_{a_k} (k = 0, 1 mod 4) or i γ_{a_1}…γ_{a_k}
        (k = 2, 3 mod 4), i.e. a Pauli string WITH its sign. Keeping the sign
        makes h_S in any
        encoding exactly ``C h_S^JW C^dagger``, which the genuine gauge check
        (``verify_gauge_invariance``) needs; DLA dimensions and every
        distributional statement are unchanged (a sign flip of h_S is the angle
        flip phi -> -phi, which preserves the uniform and Gaussian ensembles).

        ``draws`` (recorded on first generation as ``self._draws``) rebuilds the
        same fermionic instance in another encoding.
        """
        terms = []
        n = self.n_modes
        # Majorana-index bookkeeping for the DLA certificate (certify_full_dla):
        # each monomial is recorded as (mode_subset, mask) where mask has bit
        # (2*mode + majorana_type) set for every Majorana factor. The mask is
        # encoding-independent (it lives at the Majorana level, before any
        # fermion-to-qubit mapping), so the certificate is gauge-invariant.
        self._majorana_meta: List[Tuple[Tuple[int, ...], int]] = []
        if draws is None:
            draws = []
            for k in self.majorana_degrees:
                subsets = list(itertools.combinations(range(n), k))
                n_terms = len(subsets)
                std = 1.0 / np.sqrt(n_terms) if n_terms > 0 else 1.0
                for subset in subsets:
                    coeff = self.rng.normal(0, std) * self.coupling_scale
                    types = tuple(int(self.rng.integers(0, 2)) for _ in subset)
                    draws.append((tuple(subset), types, float(coeff)))
            # Public random order of application. In a lexicographic order the last
            # rotations share conserved occupation parities, so a classical simulator
            # could fix output bits early (crypto.attacks.early_fixing_saving_bits).
            draws = [draws[i] for i in self.rng.permutation(len(draws))]
        self._draws = list(draws)
        for subset, types, coeff in self._draws:
            monomial = PauliString.identity(n)
            mask = 0
            for mode, majorana_type in zip(subset, types):
                mask |= 1 << (2 * mode + majorana_type)
                monomial = monomial * self.encoding.majorana_to_pauli(mode, majorana_type)
            self._majorana_meta.append((subset, mask))
            ph = complex(monomial.phase)
            if abs(ph.imag) > 0.5:  # anti-Hermitian monomial (k = 2, 3 mod 4)
                ph *= 1j
            sign = 1.0 if ph.real > 0 else -1.0
            hermitian_term = PauliString(monomial.x.copy(), monomial.z.copy(), phase=sign)
            terms.append((coeff, hermitian_term))
        return terms

    def _sorted_meta(self) -> List[Tuple[int, Tuple[int, ...], int]]:
        """(generator_index, mode_subset, mask), sorted by degree and modes. The
        certificate and the compiler read the generators in this order, so their
        output does not depend on the order in which the circuit applies them."""
        return sorted(
            ((g, s, m) for g, (s, m) in enumerate(self._majorana_meta)),
            key=lambda r: (len(r[1]), r[1]),
        )

    def _rebuild_with_encoding(self, encoding: EncodingType) -> "RandomKLocalFermionHamiltonian":
        return RandomKLocalFermionHamiltonian(
            n_modes=self.n_modes,
            k_local=self.k_local,
            n_layers=self.n_layers,
            encoding=encoding,
            seed=self.seed,
            coupling_scale=self.coupling_scale,
            _draws=self._draws,
        )

    # ------------------------------------------------------------------
    # Unit-phase circuits: exp(-i phi_j h_j) with NO coupling factor. This is
    # the ensemble of the collision identity (paper, Theorem 5.4) and the one used by the cryptographic sampling
    # families in ``crypto.puzzles``; ``_compute_unitary`` keeps the
    # Gaussian-coupling (Trotterized-SYK) convention for physics studies.
    # ------------------------------------------------------------------
    def fast_generators(self) -> List[FastPauli]:
        """Signed Hermitian generators prepared for O(2^n) statevector action."""
        if self._fast is None:
            self._fast = [FastPauli.from_pauli_string(p) for p in self.build_generators()]
        return self._fast

    def apply_unit_phase_layers(self, state: np.ndarray, angles: np.ndarray) -> np.ndarray:
        """Apply prod_layers prod_j exp(-i angles[l, j] h_j) to a statevector
        (generators in their fixed order within each layer)."""
        m = len(self.hamiltonian_terms)
        angles = np.asarray(angles, dtype=float).reshape(-1, m)
        idx = np.arange(2 ** self.n_qubits, dtype=np.int64)
        psi = np.asarray(state, dtype=complex)
        for layer in angles:
            psi = apply_rotation_sequence(psi, self.fast_generators(), layer, idx)
        return psi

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

    def certify_full_dla(self, max_rounds: int = 50) -> Tuple[bool, Dict[str, int]]:
        """Poly-time per-instance certificate that dim(g) = 4^n - 1 (full su(2^n)).

        Basis of the certificate (paper, Section 4):

        Closure criterion (paper, Lemma 4.1; deterministic): if the Lie closure of a set of
        Majorana monomials contains all 2n single Majorana operators plus at
        least one degree-3 monomial, it equals su(2^n) exactly. So instead of
        running the (exponential-output) full Lie closure, it suffices to
        HARVEST the 2n singles via explicit short bracket chains:

          1. First singles: a degree-3 generator whose three Majorana factors
             all appear in a degree-4 generator brackets with it to a single.
          2. Spreading: (a) pairs of degree-3 generators sharing exactly two
             Majorana indices bracket directly to degree-2 "edges" (the
             spreading lemma shows these cover every vertex pair w.h.p.);
             (b) single x + quad containing x -> degree-3 set D; D + triple
             generator sharing exactly 2 Majorana indices -> further edges;
             edges compose transitively; a single spreads across any edge
             containing it.

        Every harvested element is produced by a genuine Lie bracket, so the
        certificate is SOUND: if it accepts, dim(g) = 4^n - 1, unconditionally.
        If the fast harvest stalls (possible at small n, where few quads
        exist), a degree-truncated closure fallback (equally sound, wider
        search, still polynomial for fixed degree cap) is attempted before
        rejecting. If the certificate still does not accept (possible for
        unlucky flavor draws; the all-same-flavor assignment is a genuine
        counterexample where the DLA is exponentially confined), resample via
        ``generate_certified``.

        Requires both degree 3 and degree 4 in ``majorana_degrees`` (the
        default (3, 4) construction). Single-degree families are parity-
        confined and correctly never certify.

        Returns:
            (certified, info) where info reports harvest statistics.
        """
        n = self.n_modes
        target = 2 * n
        info = {"n_singles": 0, "n_edges": 0, "rounds": 0, "first_singles": 0}
        degrees = set(self.majorana_degrees)
        if not {3, 4} <= degrees:
            return False, info

        triples = {s: m for _, s, m in self._sorted_meta() if len(s) == 3}
        quads = {s: m for _, s, m in self._sorted_meta() if len(s) == 4}

        def popcount(x: int) -> int:
            return bin(x).count("1")

        # Step 1: first singles via triple-contained-in-quad flavor matches.
        # Bracket check: degrees 3*4 - overlap 3 = 9, odd -> anticommute; the
        # symmetric difference is the quad's fourth Majorana index (a single).
        singles = set()
        for s4, m4 in quads.items():
            for s3 in itertools.combinations(s4, 3):
                m3 = triples.get(s3)
                if m3 is not None and (m3 & m4) == m3:
                    singles.add(m4 ^ m3)
        info["first_singles"] = len(singles)
        if not singles:
            return False, info

        # Step 2: spread singles until all 2n Majorana indices are covered.
        # 2a: state-independent generator-generator edges. Two degree-3
        # generators sharing exactly 2 Majorana indices (same mode-pair,
        # matching flavors on both) anticommute (3*3-2=7 odd) and bracket to
        # the degree-2 monomial on their two exclusive indices. The spreading
        # lemma (paper, Lemma 4.4) shows each vertex pair on
        # distinct modes gets such an edge with prob 1-(15/16)^C(n-2,2), so
        # the edge graph is complete w.h.p. Bucketing by shared-index pair
        # keeps this near-linear in the number of triples.
        edges: set = set()
        buckets: Dict[int, List[int]] = {}
        for m3 in triples.values():
            bits = []
            mm = m3
            while mm:
                b = mm & -mm
                bits.append(b)
                mm ^= b
            for k in range(3):
                shared = m3 ^ bits[k]
                buckets.setdefault(shared, []).append(bits[k])
        for thirds in buckets.values():
            for i in range(len(thirds)):
                for j in range(i + 1, len(thirds)):
                    edges.add(thirds[i] | thirds[j])
        for rnd in range(1, max_rounds + 1):
            info["rounds"] = rnd
            changed = False
            # single x in quad Q: 1*4 - 1 = 3 odd -> bracket gives Q\{x} (deg 3)
            d_sets = set()
            for x in singles:
                for m4 in quads.values():
                    if m4 & x:
                        d_sets.add(m4 ^ x)
            # D (deg 3) + triple generator sharing exactly 2 indices:
            # 3*3 - 2 = 7 odd -> bracket gives their 2-index symmetric
            # difference (an edge)
            for D in d_sets:
                for m3 in triples.values():
                    if popcount(D & m3) == 2:
                        e = D ^ m3
                        if e not in edges:
                            edges.add(e)
                            changed = True
            # edge transitivity: {a,b},{b,c}: 2*2 - 1 = 3 odd -> {a,c}
            for e1 in list(edges):
                for e2 in list(edges):
                    if e1 != e2 and popcount(e1 & e2) == 1:
                        e3 = e1 ^ e2
                        if e3 not in edges:
                            edges.add(e3)
                            changed = True
            # single x + edge {x,y}: 1*2 - 1 = 1 odd -> single y
            for x in list(singles):
                for e in edges:
                    if e & x:
                        y = e ^ x
                        if y not in singles:
                            singles.add(y)
                            changed = True
            info["n_singles"] = len(singles)
            info["n_edges"] = len(edges)
            if len(singles) >= target or not changed:
                break

        certified = len(singles) == target
        if certified:
            return True, info

        # Fallback: degree-truncated closure. Keep only bracket results of
        # Majorana degree <= cap; every kept element is still produced by a
        # genuine bracket chain, so soundness is preserved, and the search is
        # polynomial for fixed cap (the reachable low-degree set count is
        # O((2n)^cap)). The fast harvest above usually suffices at n >= 6;
        # small sizes (few quads) sometimes need the wider search.
        gen_masks = [m for _, _, m in self._sorted_meta()]
        for cap in (4, 6):
            T = set(gen_masks) | set(singles)
            frontier = list(T)
            while frontier:
                a = frontier.pop()
                pa = popcount(a)
                for b in list(T):
                    m = popcount(a & b)
                    if (pa * popcount(b) - m) % 2 == 1:
                        c = a ^ b
                        if c and popcount(c) <= cap and c not in T:
                            T.add(c)
                            frontier.append(c)
            singles = {t for t in T if popcount(t) == 1}
            info["n_singles"] = len(singles)
            info["truncation_cap"] = cap
            if len(singles) == target:
                return True, info
        return False, info

    def certify_mixing_preconditions(self) -> Tuple[bool, Dict[str, int]]:
        """Poly-time check of the DETOURABILITY hypothesis of the canonical-path
        bound on the Pauli-mixing chain (a diagnostic; this bound is not used
        in the paper): for every generator g, the set
        H_g = {generators h : <g,h>_symplectic = 1} spans F_2^{2n}.

        If this holds, then for EVERY Pauli state Q and every generator g
        there exists a helper generator h anticommuting with both Q and g
        (a state Q with no helper would lie in span(H_g)^perp = {0}), so the
        canonical paths in the Pauli-mixing chain analysis always admit
        single-detour reroutes -- the hypothesis of the canonical-path lower
        bound on the one-layer spectral gap (product-of-projections lemma plus
        comparison with the Haah-Liu-Tan uniform-Pauli-rotation walk).

        Note: this is an asymptotic property -- it requires |H_g| >= 2n and
        genuinely holds only once the generator count ~n^4/2 comfortably
        exceeds 2n (empirically: all generators pass at n >= 8; at n <= 6
        there are too few generators and the check fails, but there the
        one-layer gap can simply be computed exactly instead). Soundness:
        passing implies no bad states exist, unconditionally.

        Returns:
            (all_pass, info) with info = {"min_rank": ..., "n_generators": ...}.
        """
        n = self.n_modes
        width = 2 * n

        def pack_xz(ps: PauliString) -> Tuple[int, int]:
            x = 0
            z = 0
            for i, (xi, zi) in enumerate(zip(ps.x, ps.z)):
                if xi:
                    x |= 1 << i
                if zi:
                    z |= 1 << i
            return x, z

        def parity(v: int) -> int:
            return bin(v).count("1") & 1

        gens = [pack_xz(g) for g in self.build_generators()]
        vecs = [(x << n) | z for x, z in gens]
        min_rank = width
        for gx, gz in gens:
            basis: List[int] = []
            rank = 0
            for (hx, hz), hv in zip(gens, vecs):
                if parity(gx & hz) ^ parity(gz & hx):  # anticommutes with g
                    cur = hv
                    for b in basis:
                        cur = min(cur, cur ^ b)
                    if cur:
                        basis.append(cur)
                        rank += 1
                        if rank == width:
                            break
            min_rank = min(min_rank, rank)
        return min_rank == width, {"min_rank": min_rank, "n_generators": len(gens)}

    # ------------------------------------------------------------------
    # Certified universality: the DLA certificate made CONSTRUCTIVE.
    #
    # Every element harvested by the certificate is a nested commutator of the
    # generators. For anticommuting Hermitian Paulis A, B one has
    #     exp(-i pi/4 A) B exp(+i pi/4 A) = i B A = s R,   s = +/-1,
    # where R is the Hermitian Pauli of the Majorana monomial A xor B. Hence
    #     exp(-i alpha R) = exp(-i pi/4 A) exp(-i alpha s B) exp(+i pi/4 A),
    # so a rotation about any harvested element is an EXACT product of
    # generator rotations, with cost(R) = 2 cost(A) + cost(B). Recording the
    # bracket "recipes" during the harvest turns the certificate into a
    # compiler; the constructive proof of the closure criterion (paper,
    # Lemma 4.1) then extends it to every Majorana monomial. Consequence
    # (paper, Proposition 4.6): every certified
    # instance is universal at polynomial depth, with angles in {k pi/8}.
    # ------------------------------------------------------------------
    @staticmethod
    def _parity_anticommute(a: int, b: int) -> bool:
        pa, pb, pab = bin(a).count("1"), bin(b).count("1"), bin(a & b).count("1")
        return (pa * pb - pab) % 2 == 1

    def _build_recipes(self, max_rounds: int = 50) -> Tuple[Dict[int, Tuple], Dict[int, int]]:
        """Run the certificate's harvest while recording, for every element, the
        pair it was bracketed from. Returns (recipes, cost) where
        recipes[mask] = ("gen", generator_index) or ("br", conj_mask, other_mask)."""
        recipes: Dict[int, Tuple] = {}
        cost: Dict[int, int] = {}
        for g_idx, _, m in self._sorted_meta():
            if m not in recipes:
                recipes[m] = ("gen", g_idx)
                cost[m] = 1

        def add(r: int, a: int, b: int) -> bool:
            if r in recipes:
                return False
            if not self._parity_anticommute(a, b) or (a ^ b) != r:
                raise AssertionError("recipe is not a genuine anticommuting bracket")
            conj, other = (a, b) if cost[a] <= cost[b] else (b, a)
            recipes[r] = ("br", conj, other)
            cost[r] = 2 * cost[conj] + cost[other]
            return True

        n = self.n_modes
        target = 2 * n
        if not {3, 4} <= set(self.majorana_degrees):
            return recipes, cost
        triples = {s: m for _, s, m in self._sorted_meta() if len(s) == 3}
        quads = {s: m for _, s, m in self._sorted_meta() if len(s) == 4}

        def popcount(v: int) -> int:
            return bin(v).count("1")

        singles = set()
        for s4, m4 in quads.items():
            for s3 in itertools.combinations(s4, 3):
                m3 = triples.get(s3)
                if m3 is not None and (m3 & m4) == m3:
                    add(m4 ^ m3, m3, m4)
                    singles.add(m4 ^ m3)
        if not singles:
            return recipes, cost

        edges: set = set()
        buckets: Dict[int, List[Tuple[int, int]]] = {}
        for m3 in triples.values():
            bits = [1 << i for i in range(2 * n) if m3 >> i & 1]
            for b in bits:
                buckets.setdefault(m3 ^ b, []).append((b, m3))
        for lst in buckets.values():
            for i in range(len(lst)):
                for j in range(i + 1, len(lst)):
                    e = lst[i][0] | lst[j][0]
                    add(e, lst[i][1], lst[j][1])
                    edges.add(e)

        for _ in range(max_rounds):
            changed = False
            d_sets = []
            for x in list(singles):
                for m4 in quads.values():
                    if m4 & x:
                        add(m4 ^ x, x, m4)
                        d_sets.append(m4 ^ x)
            for D in d_sets:
                for m3 in triples.values():
                    if popcount(D & m3) == 2:
                        e = D ^ m3
                        if e not in edges:
                            add(e, D, m3)
                            edges.add(e)
                            changed = True
            for e1 in list(edges):
                for e2 in list(edges):
                    if e1 != e2 and popcount(e1 & e2) == 1:
                        e3 = e1 ^ e2
                        if e3 not in edges:
                            add(e3, e1, e2)
                            edges.add(e3)
                            changed = True
            for x in list(singles):
                for e in list(edges):
                    if e & x:
                        y = e ^ x
                        if y not in singles:
                            add(y, x, e)
                            singles.add(y)
                            changed = True
            if len(singles) >= target or not changed:
                break

        if len(singles) < target:  # degree-truncated closure fallback (sound)
            for cap in (4, 6):
                T = list(recipes.keys())
                Tset = set(T)
                frontier = list(T)
                while frontier:
                    a = frontier.pop()
                    for b in list(Tset):
                        if self._parity_anticommute(a, b):
                            c = a ^ b
                            if c and popcount(c) <= cap and c not in Tset:
                                add(c, a, b)
                                Tset.add(c)
                                frontier.append(c)
                singles = {t for t in Tset if popcount(t) == 1}
                if len(singles) == target:
                    break
        return recipes, cost

    def _get_recipes(self) -> Tuple[Dict[int, Tuple], Dict[int, int]]:
        if self._recipes_cache is None:
            self._recipes_cache = self._build_recipes()
        return self._recipes_cache

    def _derive(self, target: int, recipes: Dict[int, Tuple], cost: Dict[int, int]) -> None:
        """Give ``target`` (any nonzero Majorana mask) a recipe, following the
        constructive proof of the closure criterion (paper, Lemma 4.1). Requires all 2n singles to have recipes."""
        if target in recipes:
            return
        n2 = 2 * self.n_modes
        bits = [1 << i for i in range(n2) if target >> i & 1]
        d = len(bits)

        def add(r: int, a: int, b: int) -> None:
            if r in recipes:
                return
            if not self._parity_anticommute(a, b) or (a ^ b) != r:
                raise AssertionError("derivation step is not an anticommuting bracket")
            conj, other = (a, b) if cost[a] <= cost[b] else (b, a)
            recipes[r] = ("br", conj, other)
            cost[r] = 2 * cost[conj] + cost[other]

        if d == 0:
            raise ValueError("the identity is not in su(2^n)")
        if d == 1:
            raise ValueError("single Majorana not harvested -- instance not certified")
        if d == 2:
            add(target, bits[0], bits[1])  # 1*1 - 0 = 1, odd
            return
        if d == 3:
            t0 = next(m for _, s, m in self._sorted_meta() if len(s) == 3)
            cur = t0
            out_bits = [1 << i for i in range(n2) if (cur >> i & 1) and not (target >> i & 1)]
            in_bits = [b for b in bits if not cur & b]
            for u, v in zip(out_bits, in_bits):
                mid = cur | v          # M1: odd-degree set + outside single
                add(mid, v, cur)
                new = mid ^ u          # M2: even-degree set minus inside single
                add(new, u, mid)
                cur = new
            if cur != target:
                raise AssertionError("replacement walk failed")
            return
        if d % 2 == 0:
            x = bits[0]
            self._derive(target ^ x, recipes, cost)
            add(target, x, target ^ x)  # (d-1)*1 - 0 odd (M1)
            return
        # odd d >= 5 (closure criterion, last step): C = D xor B with D = (C minus {p,q}) + t, B = {p,q,t}
        t = next(1 << i for i in range(n2) if not target >> i & 1)
        p, q = bits[0], bits[1]
        D = (target ^ p ^ q) | t
        B = p | q | t
        self._derive(D, recipes, cost)
        self._derive(B, recipes, cost)
        add(target, B, D)

    def _majorana_paulis(self) -> List[PauliString]:
        return [self.encoding.majorana_to_pauli(m, t) for m in range(self.n_modes) for t in (0, 1)]

    def _canonical_pauli(self, mask: int) -> PauliString:
        """Hermitian Pauli used for the rotation about ``mask``: the signed
        generator if ``mask`` is a generator, otherwise the bare (phase +1)
        Pauli string supporting the Majorana monomial."""
        if not hasattr(self, "_gen_by_mask"):
            self._gen_by_mask = {}
            for g_idx, (_, m) in enumerate(self._majorana_meta):
                self._gen_by_mask.setdefault(m, g_idx)
        if mask in self._gen_by_mask:
            return self.build_generators()[self._gen_by_mask[mask]]
        p = PauliString.identity(self.n_qubits)
        gammas = self._majorana_paulis()
        for i in range(2 * self.n_modes):
            if mask >> i & 1:
                p = p * gammas[i]
        return PauliString(p.x.copy(), p.z.copy(), phase=1.0)

    def _bracket_sign(self, conj: int, other: int, r: int) -> float:
        A, B, R = self._canonical_pauli(conj), self._canonical_pauli(other), self._canonical_pauli(r)
        prod = B * A
        if not (np.array_equal(prod.x, R.x) and np.array_equal(prod.z, R.z)):
            raise AssertionError("bracket support mismatch")
        val = 1j * complex(prod.phase) / complex(R.phase)
        if abs(val.imag) > 1e-9 or abs(abs(val.real) - 1) > 1e-9:
            raise AssertionError(f"non-Hermitian bracket ({val})")
        return 1.0 if val.real > 0 else -1.0

    def _compile(self, r: int, alpha: float, recipes: Dict[int, Tuple]) -> List[Tuple[int, float]]:
        rec = recipes[r]
        if rec[0] == "gen":
            return [(rec[1], float(alpha))]
        _, conj, other = rec
        s = self._bracket_sign(conj, other, r)
        return (
            self._compile(conj, -pi / 4, recipes)
            + self._compile(other, alpha * s, recipes)
            + self._compile(conj, pi / 4, recipes)
        )

    def compile_majorana_rotation(self, mask: int, alpha: float) -> List[Tuple[int, float]]:
        """Exact gate sequence [(generator_index, angle), ...] (first element acts
        first) implementing exp(-i alpha P_mask), where P_mask is
        ``_canonical_pauli(mask)``. Raises if the instance is not certified."""
        recipes, cost = self._get_recipes()
        self._derive(mask, recipes, cost)
        return self._compile(mask, alpha, recipes)

    def pauli_to_majorana_mask(self, pauli: PauliString) -> int:
        """The unique Majorana mask whose monomial has the support of ``pauli``
        (the 2n Majoranas of a valid encoding form a basis of F_2^{2n})."""
        n = self.n_qubits
        table: Dict[int, Tuple[int, int]] = {}

        def pack(p: PauliString) -> int:
            v = 0
            for i in range(n):
                v |= int(p.x[i]) << (n + i)
                v |= int(p.z[i]) << i
            return v

        for a, g in enumerate(self._majorana_paulis()):
            v, combo = pack(g), 1 << a
            while v:
                lead = v.bit_length() - 1
                if lead not in table:
                    table[lead] = (v, combo)
                    break
                tv, tc = table[lead]
                v ^= tv
                combo ^= tc
        t, combo = pack(pauli), 0
        while t:
            lead = t.bit_length() - 1
            if lead not in table:
                raise ValueError("Majoranas do not span the Pauli space (invalid encoding)")
            tv, tc = table[lead]
            t ^= tv
            combo ^= tc
        return combo

    def compile_pauli_rotation(self, pauli: PauliString, alpha: float) -> List[Tuple[int, float]]:
        """Exact gate sequence implementing exp(-i alpha pauli) for any Hermitian
        Pauli string ``pauli`` (real phase), using only this instance's
        generator rotations."""
        if abs(complex(pauli.phase).imag) > 1e-12:
            raise ValueError("pauli must be Hermitian (real phase)")
        mask = self.pauli_to_majorana_mask(pauli)
        if mask == 0:
            raise ValueError("identity rotation is a global phase")
        recipes, cost = self._get_recipes()
        self._derive(mask, recipes, cost)
        R = self._canonical_pauli(mask)
        s0 = complex(pauli.phase).real / complex(R.phase).real
        return self._compile(mask, alpha * s0, recipes)

    def compile_gates(self, gates: Sequence[tuple]) -> List[Tuple[int, float]]:
        """Exact generator-rotation sequence [(generator_index, angle), ...]
        implementing a Clifford+T gate list (format of
        ``core.stabilizer.apply_gates``; first gate acts first) up to a global
        phase; every angle is in {k pi/8} (paper, Proposition 4.6). Adjacent rotations
        about the same generator are merged, and merged angles that are
        multiples of pi (= +-identity) are dropped."""
        from ..core.stabilizer import clifford_t_pauli_rotations

        seq: List[Tuple[int, float]] = []
        for g in gates:
            for pauli, alpha in clifford_t_pauli_rotations(g, self.n_qubits):
                for gen, phi in self.compile_pauli_rotation(pauli, alpha):
                    if seq and seq[-1][0] == gen:
                        phi += seq.pop()[1]
                    if abs(phi / pi - round(phi / pi)) > 1e-12:
                        seq.append((gen, phi))
        return seq

    def layered_angles(self, sequence: Sequence[Tuple[int, float]]) -> np.ndarray:
        """Pack a gate sequence into circuit layers: within a layer generators
        act in increasing index order, so a new layer starts whenever the next
        gate's index does not exceed the previous one. Returns shape (L, m)."""
        m = len(self.hamiltonian_terms)
        layers: List[np.ndarray] = []
        cur = np.zeros(m)
        last = -1
        for g, phi in sequence:
            if g <= last:
                layers.append(cur)
                cur = np.zeros(m)
            cur[g] = phi
            last = g
        layers.append(cur)
        return np.array(layers)

    def certify_universality(self) -> Tuple[bool, Dict[str, float]]:
        """Constructive certificate: True iff the DLA harvest reaches all 2n
        single Majoranas, in which case EVERY Majorana monomial (hence every
        Pauli rotation) is an exact, explicit product of generator rotations.
        Reports the compilation cost (number of generator rotations) of a
        universal gate set -- in the Jordan-Wigner reading: X_0 = gamma_0,
        Z_j ~ {2j, 2j+1}, X_jX_{j+1} ~ {2j+1, 2j+2}, Y_jY_{j+1} ~ {2j, 2j+3},
        Z_jZ_{j+1} ~ {2j, 2j+1, 2j+2, 2j+3}; with angles in {k pi/8} these give
        Clifford+T exactly (paper, Proposition 4.6)."""
        recipes, cost = self._get_recipes()
        n = self.n_modes
        singles = [1 << a for a in range(2 * n)]
        if not all(s in recipes for s in singles):
            return False, {"n_singles": float(sum(s in recipes for s in singles))}
        gates = {"X0": 1}
        for j in range(n):
            gates[f"Z{j}"] = (1 << (2 * j)) | (1 << (2 * j + 1))
        for j in range(n - 1):
            gates[f"XX{j}"] = (1 << (2 * j + 1)) | (1 << (2 * j + 2))
            gates[f"YY{j}"] = (1 << (2 * j)) | (1 << (2 * j + 3))
            gates[f"ZZ{j}"] = sum(1 << (2 * j + i) for i in range(4))
        for m in gates.values():
            self._derive(m, recipes, cost)
        costs = [cost[m] for m in gates.values()]
        return True, {
            "max_gate_cost": float(max(costs)),
            "mean_gate_cost": float(np.mean(costs)),
            "max_single_cost": float(max(cost[s] for s in singles)),
            "n_gates": float(len(gates)),
        }

    # ------------------------------------------------------------------
    # Cost-bounded certification (paper, Definition 4.5). The full-DLA certificate proves that
    # a compilation EXISTS; its cost recursion cost(r) = 2 cost(conj) +
    # cost(other) can grow like 3^(derivation depth), and nothing bounds the
    # depth of an accepted harvest. Measured (seeds 0-39): at n = 5, 4 of the
    # 34 certified instances need 2e4-1.8e6 rotations for a single Pauli; at
    # n = 6, 7, 8 the worst cost is at most 1125, 707, 481. Instance generation
    # therefore also bounds the exact compile cost of every Pauli rotation the
    # Clifford+T compiler uses (Z_q, X_q, Z_a Z_b), which makes the depth bound
    # of Proposition 4.6 and Lemma 6.2 of the paper a theorem for every
    # accepted instance.
    # ------------------------------------------------------------------
    @staticmethod
    def default_cost_bound(n: int) -> int:
        """B(n) = 8 n^4 generator rotations per compiled Pauli rotation."""
        return 8 * n ** 4

    def compilation_cost_profile(self) -> Dict[str, float]:
        """Exact compile costs (number of generator rotations) of the Pauli
        rotations used by ``compile_gates``: Z_q and X_q for every qubit and
        Z_a Z_b for every pair. Raises if the instance is not certified."""
        n = self.n_qubits
        recipes, cost = self._get_recipes()

        def pauli(xs=(), zs=()):
            x = np.zeros(n, dtype=np.uint8)
            z = np.zeros(n, dtype=np.uint8)
            x[list(xs)] = 1
            z[list(zs)] = 1
            return PauliString(x, z)

        groups = {
            "Z": [pauli(zs=[q]) for q in range(n)],
            "X": [pauli(xs=[q]) for q in range(n)],
            "ZZ": [pauli(zs=[a, b]) for a in range(n) for b in range(a + 1, n)],
        }
        out: Dict[str, float] = {}
        for name, ps in groups.items():
            worst = 0
            for P in ps:
                m = self.pauli_to_majorana_mask(P)
                self._derive(m, recipes, cost)
                worst = max(worst, cost[m])
            out[f"max_cost_{name}"] = float(worst)
        out["max_cost"] = max(out.values())
        out["max_single_cost"] = float(max(cost[1 << a] for a in range(2 * self.n_modes)))
        return out

    def certify_compilation_cost(self, bound: Optional[float] = None) -> Tuple[bool, Dict[str, float]]:
        """Cost-bounded certificate: full su(2^n) (``certify_full_dla``) AND every
        compiler Pauli rotation costs at most ``bound`` generator rotations
        (default ``default_cost_bound(n)``). Accepted instances compile any
        Clifford+T gate into at most 9 * bound generator rotations."""
        ok, info = self.certify_full_dla()
        info = dict(info)
        if not ok:
            return False, info
        try:
            prof = self.compilation_cost_profile()
        except ValueError:  # a single Majorana has no recipe: no explicit compilation
            return False, info
        b = self.default_cost_bound(self.n_qubits) if bound is None else bound
        info.update(prof)
        info["cost_bound"] = float(b)
        return prof["max_cost"] <= b, info

    @classmethod
    def generate_certified(
        cls,
        n_modes: int,
        k_local: Union[int, Sequence[int]] = (3, 4),
        n_layers: int = 1,
        encoding: EncodingType = EncodingType.JORDAN_WIGNER,
        seed: Optional[int] = None,
        coupling_scale: float = 1.0,
        max_attempts: int = 16,
        cost_bound: Union[None, float, str] = "default",
    ) -> "RandomKLocalFermionHamiltonian":
        """Certified instance generation: try seeds seed, seed+1, ... until an instance
        passes the certificate, so every returned circuit PROVABLY has
        dim(g) = su(2^n). With ``cost_bound`` ("default": 8 n^4; a number; or
        None to skip) the certificate is cost-bounded: every compiler
        Pauli rotation must also compile with at most that many generator
        rotations, so the compiled depth of any Clifford+T circuit is provably
        polynomial (paper, Definition 4.5 and Proposition 4.6).

        Measured acceptance (seeds 0-39): full DLA 34/40 at n = 5 and 40/40 at
        n = 6, 7, 8; with the default cost bound 30/40 at n = 5 and 40/40 at
        n = 6, 7, 8. Given a seed, the procedure is deterministic.
        """
        for attempt in range(max_attempts):
            attempt_seed = None if seed is None else seed + attempt
            circuit = cls(
                n_modes=n_modes,
                k_local=k_local,
                n_layers=n_layers,
                encoding=encoding,
                seed=attempt_seed,
                coupling_scale=coupling_scale,
            )
            if cost_bound is None:
                certified, _ = circuit.certify_full_dla()
            else:
                certified, _ = circuit.certify_compilation_cost(
                    None if cost_bound == "default" else float(cost_bound))
            if certified:
                return circuit
        if cost_bound == "default" and set(circuit.majorana_degrees) == {3, 4} and n_modes >= 17:
            return cls.generate_deterministic(n_modes, n_layers=n_layers, encoding=encoding)
        raise RuntimeError(
            f"certified generation failed after {max_attempts} attempts "
            f"(n_modes={n_modes}, k_local={k_local}); this has probability "
            f"exp(-Omega(n * max_attempts)) for the mixed-degree construction"
        )

    @classmethod
    def generate_deterministic(
        cls,
        n_modes: int,
        n_layers: int = 1,
        encoding: EncodingType = EncodingType.JORDAN_WIGNER,
    ) -> "RandomKLocalFermionHamiltonian":
        """Instance with degrees (3, 4) built without random flavours by the method of
        conditional expectations (paper, Corollary 4.8). For n >= 17 it provably
        passes the cost-bounded certificate.

        The potential is the expected number of pairs of Majorana operators (p, fu),
        (q, fv) on distinct modes that no helper pair {a, b} joins by a direct edge,
        given the flavours fixed so far. A helper pair whose two degree-3 generators
        are both open joins the pair with probability 1/16; if one of them is fixed
        and matches, with probability 1/8; otherwise the outcome is decided.
        """
        n = n_modes
        degree3 = list(itertools.combinations(range(n), 3))
        fixed: Dict[Tuple[int, ...], Dict[int, int]] = {}
        # miss[p, q, fu, fv]: conditional probability that the edge is missing (p, q ordered)
        miss = np.full((n, n, 2, 2), (15 / 16) ** comb(n - 2, 2))

        def updates(T: Tuple[int, ...], f: Dict[int, int]):
            """New values of the entries of ``miss`` that fixing T to f changes."""
            out = []
            for p in T:
                a, b = (x for x in T if x != p)
                for q in range(n):
                    if q in T:
                        continue
                    g = fixed.get(tuple(sorted((q, a, b))))
                    for fu in (0, 1):
                        for fv in (0, 1):
                            here = f[p] == fu
                            if g is None:
                                old, new = 15 / 16, (7 / 8 if here else 1.0)
                            else:
                                old = 7 / 8 if g[q] == fv else 1.0
                                joined = here and g[q] == fv and g[a] == f[a] and g[b] == f[b]
                                new = 0.0 if joined else 1.0
                            out.append((p, q, fu, fv, miss[p, q, fu, fv] / old * new))
            return out

        for T in degree3:
            options = [(0, 0, 0)] if T == (0, 1, 2) else itertools.product((0, 1), repeat=3)
            best = None
            for types in options:
                ups = updates(T, dict(zip(T, types)))
                change = sum(v - miss[p, q, fu, fv] for p, q, fu, fv, v in ups)
                if best is None or change < best[0]:
                    best = (change, types, ups)
            fixed[T] = dict(zip(T, best[1]))
            for p, q, fu, fv, v in best[2]:
                miss[p, q, fu, fv] = miss[q, p, fv, fu] = v

        draws = [(T, tuple(fixed[T][x] for x in T), 1.0) for T in degree3]
        draws += [(Q, (0, 0, 0, 0), 1.0) for Q in itertools.combinations(range(n), 4)]
        order = np.random.default_rng(n).permutation(len(draws))
        return cls(n_modes=n, n_layers=n_layers, encoding=encoding, seed=0,
                   _draws=[draws[i] for i in order])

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
    check_gauge_invariance: bool = True,
) -> Dict:
    """
    Comprehensive analysis of a circuit family.

    Args:
        check_gauge_invariance: If True (default), also re-verifies gauge
            invariance via ``circuit.verify_gauge_invariance()``. For grouped
            generators (Fermi-Hubbard HVA) this uses exact dense Clifford
            conjugation, whose cost grows quickly with dim(g) -- e.g. several
            minutes at n=6 (dim(g)=343) in testing. Callers that already
            verified gauge invariance once (e.g. a scan over many sizes) and
            just want DLA/M2 at each size should pass False.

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

    # DLA analysis: dispatches to the correct closure (grouped or singleton
    # generators) via circuit.compute_dla_dimension() -- the single source of
    # truth for this quantity.
    dla_dim = circuit.compute_dla_dimension()
    full_su_dim = 4**circuit.n_qubits - 1
    results["dla_dimension"] = dla_dim
    results["is_full_su"] = dla_dim == full_su_dim
    results["full_su_dimension"] = full_su_dim
    if isinstance(circuit, FermiHubbardHVA):
        results["symmetry_dla_upper_bound"] = FermiHubbardHVA.symmetry_dla_upper_bound(circuit.n_sites)

    # M₂ analysis
    output_state = circuit.apply_to_state(reference_state)
    m2 = compute_m2(output_state, circuit.n_qubits)
    results["m2_output"] = m2
    results["max_m2"] = circuit.n_qubits  # Maximum possible M₂

    if not check_gauge_invariance:
        results["gauge_invariance"] = {}
        results["gauge_invariant_dla"] = None
        results["gauge_invariant_m2"] = None
        return results

    # Gauge invariance
    if encodings is None:
        encodings = [EncodingType.JORDAN_WIGNER, EncodingType.BRAVYI_KITAEV, EncodingType.PARITY]

    gauge_results = circuit.verify_gauge_invariance(reference_state, encodings)
    results["gauge_invariance"] = {
        enc.value: {"dla_dim": v["dla_dim"], "m2": v["m2"]} for enc, v in gauge_results.items()
    }

    # Check invariance (circuits are rebuilt natively per encoding, so M2 agrees
    # to floating-point precision, not bit-for-bit)
    dla_dims = [v["dla_dim"] for v in gauge_results.values()]
    m2_vals = [v["m2"] for v in gauge_results.values()]
    results["gauge_invariant_dla"] = len(set(dla_dims)) == 1
    results["gauge_invariant_m2"] = (max(m2_vals) - min(m2_vals)) < 1e-8

    return results