"""
Fermion-to-Qubit Encodings and the Encoding Gauge.

This module implements the standard family of fermion-to-qubit encodings
and their Clifford equivalence relations as described in the encoding gauge paper.
"""

from __future__ import annotations

import numpy as np
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Sequence, Tuple, Union
from functools import lru_cache


class EncodingType(Enum):
    """Standard fermion-to-qubit encoding types."""

    JORDAN_WIGNER = "jordan_wigner"
    BRAVYI_KITAEV = "bravyi_kitaev"
    BRAVYI_KITAEV_TREE = "bravyi_kitaev_tree"
    PARITY = "parity"
    TERNARY_TREE = "ternary_tree"


@dataclass(frozen=True)
class EncodingConfig:
    """Configuration for a fermion-to-qubit encoding."""

    encoding_type: EncodingType
    n_modes: int
    n_qubits: Optional[int] = None

    def __post_init__(self):
        if self.n_qubits is None:
            object.__setattr__(self, "n_qubits", self.n_modes)


class PauliString:
    """
    Efficient representation of Pauli strings using symplectic representation.

    Uses 2n bits: first n for X components, second n for Z components.
    """

    def __init__(
        self,
        x_bits: Optional[np.ndarray] = None,
        z_bits: Optional[np.ndarray] = None,
        n_qubits: Optional[int] = None,
        phase: complex = 1.0,
    ):
        if x_bits is not None and z_bits is not None:
            self.x = x_bits.astype(np.uint8)
            self.z = z_bits.astype(np.uint8)
            self.n_qubits = len(self.x)
        elif n_qubits is not None:
            self.x = np.zeros(n_qubits, dtype=np.uint8)
            self.z = np.zeros(n_qubits, dtype=np.uint8)
            self.n_qubits = n_qubits
        else:
            raise ValueError("Must provide either (x_bits, z_bits) or n_qubits")
        self.phase = phase

    @classmethod
    def from_string(cls, pauli_str: str) -> "PauliString":
        """Create from string like 'XIIZY'."""
        n = len(pauli_str)
        x = np.zeros(n, dtype=np.uint8)
        z = np.zeros(n, dtype=np.uint8)
        for i, p in enumerate(pauli_str):
            if p == "X":
                x[i] = 1
            elif p == "Y":
                x[i] = 1
                z[i] = 1
            elif p == "Z":
                z[i] = 1
        return cls(x, z)

    @classmethod
    def identity(cls, n_qubits: int) -> "PauliString":
        return cls(n_qubits=n_qubits)

    PAULI_MATS = {
        (0, 0): np.eye(2, dtype=complex),
        (1, 0): np.array([[0, 1], [1, 0]], dtype=complex),
        (0, 1): np.array([[1, 0], [0, -1]], dtype=complex),
        (1, 1): np.array([[0, -1j], [1j, 0]], dtype=complex),
    }

    def to_matrix(self) -> np.ndarray:
        """Convert to dense matrix representation."""
        mats = [self.PAULI_MATS[(int(self.x[i]), int(self.z[i]))] for i in range(self.n_qubits)]
        result = mats[0]
        for m in mats[1:]:
            result = np.kron(result, m)
        return self.phase * result

    def to_string(self) -> str:
        """Convert to string representation like 'XIYZ'."""
        chars = []
        for i in range(self.n_qubits):
            if self.x[i] == 0 and self.z[i] == 0:
                chars.append("I")
            elif self.x[i] == 1 and self.z[i] == 0:
                chars.append("X")
            elif self.x[i] == 0 and self.z[i] == 1:
                chars.append("Z")
            else:
                chars.append("Y")
        return "".join(chars)

    def to_symplectic(self) -> np.ndarray:
        """Get symplectic vector representation (2n,)."""
        return np.concatenate([self.x, self.z])

    def weight(self) -> int:
        """Pauli weight (number of non-identity factors)."""
        return int(np.sum((self.x + self.z) > 0))

    def commutes_with(self, other: "PauliString") -> bool:
        """Check if two Pauli strings commute."""
        return int(np.sum(self.x * other.z + self.z * other.x) % 2) == 0

    # Phase accrued when multiplying two single-qubit Paulis P_self * P_other,
    # where the result's (x, z) bits are (x_self ^ x_other, z_self ^ z_other) and
    # the stored basis element is the true Pauli matrix (Y = [[0, -i], [i, 0]]).
    # Key = (x_self, z_self, x_other, z_other). Verified against dense matrices.
    _LOCAL_PHASE = {
        (0, 0, 0, 0): 1.0,    # I * I = I
        (0, 0, 0, 1): 1.0,    # I * Z = Z
        (0, 0, 1, 0): 1.0,    # I * X = X
        (0, 0, 1, 1): 1.0,    # I * Y = Y
        (0, 1, 0, 0): 1.0,    # Z * I = Z
        (0, 1, 0, 1): 1.0,    # Z * Z = I
        (0, 1, 1, 0): 1j,     # Z * X = +iY
        (0, 1, 1, 1): -1j,    # Z * Y = -iX
        (1, 0, 0, 0): 1.0,    # X * I = X
        (1, 0, 0, 1): -1j,    # X * Z = -iY
        (1, 0, 1, 0): 1.0,    # X * X = I
        (1, 0, 1, 1): 1j,     # X * Y = +iZ
        (1, 1, 0, 0): 1.0,    # Y * I = Y
        (1, 1, 0, 1): 1j,     # Y * Z = +iX
        (1, 1, 1, 0): -1j,    # Y * X = -iZ
        (1, 1, 1, 1): 1.0,    # Y * Y = I
    }

    def __mul__(self, other: Union["PauliString", complex, float, int]) -> "PauliString":
        if isinstance(other, (complex, float, int)):
            return PauliString(self.x.copy(), self.z.copy(), phase=self.phase * other)
        elif isinstance(other, PauliString):
            x_new = (self.x + other.x) % 2
            z_new = (self.z + other.z) % 2
            phase = self.phase * other.phase
            for i in range(self.n_qubits):
                key = (int(self.x[i]), int(self.z[i]), int(other.x[i]), int(other.z[i]))
                phase *= self._LOCAL_PHASE[key]
            return PauliString(x_bits=x_new, z_bits=z_new, phase=phase)
        return NotImplemented

    def __rmul__(self, other: Union[complex, float, int]) -> "PauliString":
        """Right multiplication by scalar."""
        return self.__mul__(other)

    def __add__(self, other: "PauliString") -> "PauliString":
        """Add two Pauli strings - not mathematically valid for Pauli group, 
        but needed for linear combinations in some contexts."""
        # This returns a "sum" representation - in practice we'd use 
        # a different representation for linear combinations
        raise NotImplementedError("Use PauliSum for linear combinations")

    def __sub__(self, other: "PauliString") -> "PauliString":
        """Subtract two Pauli strings."""
        return self.__add__(-1 * other)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, PauliString):
            return False
        return (
            np.array_equal(self.x, other.x)
            and np.array_equal(self.z, other.z)
            and np.isclose(self.phase, other.phase)
        )

    def __hash__(self) -> int:
        return hash((tuple(self.x), tuple(self.z), self.phase))

    def __repr__(self) -> str:
        s = self.to_string()
        if not np.isclose(self.phase, 1.0):
            s += f" * {self.phase:.2f}"
        return s


class FermionToQubitEncoding(ABC):
    """
    Abstract base class for fermion-to-qubit encodings.

    Each encoding is a faithful *-isomorphism of the fermionic operator
    algebra onto n-qubit Pauli operators, realized by a CNOT network
    (Clifford unitary) acting on the Jordan-Wigner encoding.
    """

    def __init__(self, n_modes: int):
        self.n_modes = n_modes
        self.n_qubits = n_modes
        self._cnot_network: Optional[List[Tuple[int, int]]] = None
        self._encoding_matrix: Optional[np.ndarray] = None

    @abstractmethod
    def majorana_to_pauli(self, mode: int, majorana_type: int) -> PauliString:
        """
        Map a Majorana operator to a Pauli string.

        Args:
            mode: Fermionic mode index (0-indexed)
            majorana_type: 0 for γ_{2j} (real), 1 for γ_{2j+1} (imaginary)

        Returns:
            PauliString representing the Majorana operator
        """
        pass

    @abstractmethod
    def get_cnot_network(self) -> Optional[List[Tuple[int, int]]]:
        """
        Get the CNOT network realizing this encoding from JW, if the encoding is
        a computational-basis relabeling of JW (JW, parity, Bravyi-Kitaev).

        Returns:
            List of (control, target) qubit pairs, or ``None`` for encodings
            that are related to JW by a Clifford that is not a CNOT network
            (e.g. ternary-tree encodings, whose vacuum is not |0...0>).
        """
        pass

    def encoding_matrix(self) -> np.ndarray:
        """GF(2) matrix whose row ``a`` is the symplectic vector ``[x | z]`` of
        the Majorana operator gamma_a (a = 2*mode + type) in this encoding.

        Two valid encodings E, E' are related by the symplectic map S with
        ``S v_a(E) = v_a(E')`` for every Majorana a; see
        ``EncodingFamily.verify_gauge_equivalence``.
        """
        rows = []
        for mode in range(self.n_modes):
            for t in (0, 1):
                rows.append(self.majorana_to_pauli(mode, t).to_symplectic())
        return np.array(rows, dtype=np.uint8)

    def majoranas(self) -> List[PauliString]:
        """All 2n Majorana operators gamma_0, ..., gamma_{2n-1} (with signs)."""
        return [self.majorana_to_pauli(m, t) for m in range(self.n_modes) for t in (0, 1)]

    def check_canonical_anticommutation(self) -> bool:
        """Verify the Majorana CAR: every gamma_a is a Hermitian Pauli (real
        phase) and distinct gamma_a, gamma_b anticommute. A fermion-to-qubit
        encoding is valid iff this holds."""
        gammas = self.majoranas()
        for g in gammas:
            if abs(complex(g.phase).imag) > 1e-12:
                return False
        for a in range(len(gammas)):
            for b in range(a + 1, len(gammas)):
                if gammas[a].commutes_with(gammas[b]):
                    return False
        return True

    def number_operator_pauli_terms(self, mode: int) -> List[Tuple[complex, PauliString]]:
        """n_mode = (I - i gamma_{2j} gamma_{2j+1}) / 2 as [(coeff, PauliString)]."""
        g0 = self.majorana_to_pauli(mode, 0)
        g1 = self.majorana_to_pauli(mode, 1)
        return [(0.5, PauliString.identity(self.n_qubits)), (-0.5j, g0 * g1)]

    def occupation_state(self, occupations: Sequence[int]) -> np.ndarray:
        """Statevector (in THIS encoding) of the fermionic occupation-number
        basis state with the given occupations, i.e. the joint eigenstate of the
        number operators n_j = (I - i g_{2j} g_{2j+1})/2 with eigenvalues
        ``occupations[j]``. Built by projection, so it is correct for every valid
        encoding -- including ternary-tree encodings, whose occupation states
        are not computational-basis states. Global phase is arbitrary.
        """
        from .pauli_fast import FastPauli

        n = self.n_qubits
        if len(occupations) != self.n_modes:
            raise ValueError("need one occupation per mode")
        dim = 2 ** n
        idx = np.arange(dim, dtype=np.int64)
        for start in range(dim):
            psi = np.zeros(dim, dtype=complex)
            psi[start] = 1.0
            for mode, occ in enumerate(occupations):
                g0 = self.majorana_to_pauli(mode, 0)
                g1 = self.majorana_to_pauli(mode, 1)
                fp = FastPauli.from_pauli_string(g0 * g1)
                # n = (psi - i * g0g1 psi)/2 ; (I - n) = (psi + i * g0g1 psi)/2
                gpsi = fp.apply(psi, idx)
                psi = 0.5 * (psi - 1j * gpsi) if occ else 0.5 * (psi + 1j * gpsi)
            norm = np.linalg.norm(psi)
            if norm > 1e-9:
                return psi / norm
        raise RuntimeError("occupation state not found (invalid encoding?)")

    def fermion_creation_annihilation(
        self, mode: int
    ) -> Tuple[PauliString, PauliString]:
        """
        Get Pauli strings for fermionic creation/annihilation operators.

        Returns:
            Tuple (c_dagger, c) as PauliStrings
        """
        gamma_a = self.majorana_to_pauli(mode, 0)
        gamma_b = self.majorana_to_pauli(mode, 1)
        # c† = (γ_{2j} + iγ_{2j+1})/2
        # c = (γ_{2j} - iγ_{2j+1})/2
        # We return the Majorana pair directly; factors of 1/2 and i handled externally
        return gamma_a, gamma_b

    def hopping_term_mat(self, i: int, j: int) -> List[Tuple[complex, np.ndarray]]:
        """
        Get matrix decomposition of Hermitian hopping term c†_i c_j + c†_j c_i.

        Returns:
            List of (coefficient, matrix) terms
        """
        gamma_i0 = self.majorana_to_pauli(i, 0)
        gamma_i1 = self.majorana_to_pauli(i, 1)
        gamma_j0 = self.majorana_to_pauli(j, 0)
        gamma_j1 = self.majorana_to_pauli(j, 1)

        # c†_i c_j = (γ_i0 + iγ_i1)(γ_j0 - iγ_j1) / 4
        # = (γ_i0 γ_j0 + γ_i1 γ_j1 + i(γ_i1 γ_j0 - γ_i0 γ_j1)) / 4
        # c†_j c_i = (γ_j0 + iγ_j1)(γ_i0 - iγ_i1) / 4
        # = (γ_j0 γ_i0 + γ_j1 γ_i1 + i(γ_j1 γ_i0 - γ_j0 γ_i1)) / 4
        # Hermitian hopping = c†_i c_j + c†_j c_i
        prod_00 = gamma_i0 * gamma_j0
        prod_11 = gamma_i1 * gamma_j1
        prod_10 = gamma_i1 * gamma_j0
        prod_01 = gamma_i0 * gamma_j1

        prod_00_r = gamma_j0 * gamma_i0
        prod_11_r = gamma_j1 * gamma_i1
        prod_10_r = gamma_j1 * gamma_i0
        prod_01_r = gamma_j0 * gamma_i1

        terms = []
        # From c†_i c_j
        terms.append((0.25, prod_00.to_matrix()))
        terms.append((0.25, prod_11.to_matrix()))
        terms.append((0.25j, prod_10.to_matrix()))
        terms.append((-0.25j, prod_01.to_matrix()))
        # From c†_j c_i
        terms.append((0.25, prod_00_r.to_matrix()))
        terms.append((0.25, prod_11_r.to_matrix()))
        terms.append((0.25j, prod_10_r.to_matrix()))
        terms.append((-0.25j, prod_01_r.to_matrix()))

        return terms

    def number_operator_mat(self, mode: int) -> List[Tuple[complex, np.ndarray]]:
        """Number operator n = c†c = (I - iγ_{2j}γ_{2j+1})/2."""
        gamma0 = self.majorana_to_pauli(mode, 0)
        gamma1 = self.majorana_to_pauli(mode, 1)
        identity = np.eye(2**self.n_qubits, dtype=complex)
        gamma01_mat = (gamma0 * gamma1).to_matrix()
        return [(0.5, identity), (-0.5j, gamma01_mat)]

    def hopping_term(self, i: int, j: int) -> List[PauliString]:
        """Pauli strings for hopping term c†_i c_j + h.c. (for DLA computation)."""
        return self.hopping_term_pauli(i, j)

    def number_operator(self, mode: int) -> List[PauliString]:
        """Pauli strings for number operator (for DLA computation)."""
        return self.number_operator_pauli(mode)

    def hopping_term_pauli(self, i: int, j: int) -> List[PauliString]:
        """Pauli strings for hopping term c†_i c_j + h.c."""
        gamma_i0 = self.majorana_to_pauli(i, 0)
        gamma_i1 = self.majorana_to_pauli(i, 1)
        gamma_j0 = self.majorana_to_pauli(j, 0)
        gamma_j1 = self.majorana_to_pauli(j, 1)
        return [
            gamma_i0 * gamma_j0,
            gamma_i1 * gamma_j1,
            gamma_i1 * gamma_j0,
            gamma_i0 * gamma_j1,
        ]

    def interaction_term_pauli(self, i: int) -> List[PauliString]:
        """Pauli strings for interaction term n_i↑ n_i↓."""
        n_up_terms = self.number_operator_pauli(i)
        n_down_terms = self.number_operator_pauli(i + self.n_modes // 2)
        terms = []
        for p1 in n_up_terms:
            for p2 in n_down_terms:
                terms.append(p1 * p2)
        return terms

    def number_operator_pauli(self, mode: int) -> List[PauliString]:
        """Number operator n = c†c Pauli strings."""
        gamma0 = self.majorana_to_pauli(mode, 0)
        gamma1 = self.majorana_to_pauli(mode, 1)
        identity = PauliString.identity(self.n_qubits)
        gamma01 = gamma0 * gamma1
        return [identity, gamma01]

    def interaction_term_mat(self, i: int) -> List[Tuple[complex, np.ndarray]]:
        """Matrix decomposition of interaction term n_i↑ n_i↓."""
        n_up_terms = self.number_operator_mat(i)
        n_down_terms = self.number_operator_mat(i + self.n_modes // 2)
        terms = []
        for c1, m1 in n_up_terms:
            for c2, m2 in n_down_terms:
                terms.append((c1 * c2, m1 @ m2))
        return terms

    def hopping_term_sparse(self, i: int, j: int) -> Dict[Tuple[int, int], float]:
        """Sparse (packed-Pauli -> real coefficient) decomposition of the
        Hermitian hopping term c†_i c_j + c†_j c_i, equivalent to
        ``hopping_term_mat`` but without materialising dense matrices. This is
        the *grouped generator* actually applied under one shared circuit
        parameter (see ``FermiHubbardHVA``), and is the correct input to the
        Lie closure that computes the ansatz's true DLA.
        """
        gamma_i0 = self.majorana_to_pauli(i, 0)
        gamma_i1 = self.majorana_to_pauli(i, 1)
        gamma_j0 = self.majorana_to_pauli(j, 0)
        gamma_j1 = self.majorana_to_pauli(j, 1)
        terms = [
            (0.25, gamma_i0 * gamma_j0), (0.25, gamma_i1 * gamma_j1),
            (0.25j, gamma_i1 * gamma_j0), (-0.25j, gamma_i0 * gamma_j1),
            (0.25, gamma_j0 * gamma_i0), (0.25, gamma_j1 * gamma_i1),
            (0.25j, gamma_j1 * gamma_i0), (-0.25j, gamma_j0 * gamma_i1),
        ]
        return pauli_sum_from_terms(terms)

    def interaction_term_sparse(self, i: int) -> Dict[Tuple[int, int], float]:
        """Sparse decomposition of the interaction term n_i↑ n_i↓ (see
        ``hopping_term_sparse``)."""
        gamma0a, gamma1a = self.majorana_to_pauli(i, 0), self.majorana_to_pauli(i, 1)
        j = i + self.n_modes // 2
        gamma0b, gamma1b = self.majorana_to_pauli(j, 0), self.majorana_to_pauli(j, 1)
        identity = PauliString.identity(self.n_qubits)
        n_up = [(0.5, identity), (-0.5j, gamma0a * gamma1a)]
        n_down = [(0.5, identity), (-0.5j, gamma0b * gamma1b)]
        terms = [(c1 * c2, p1 * p2) for c1, p1 in n_up for c2, p2 in n_down]
        return pauli_sum_from_terms(terms)

    def apply_clifford_conjugation(self, pauli: PauliString, clifford: "CliffordUnitary") -> PauliString:
        """Apply Clifford conjugation C P C† to a Pauli string."""
        return clifford.conjugate_pauli(pauli)


class JordanWignerEncoding(FermionToQubitEncoding):
    """Jordan-Wigner encoding: Majoranas map to Pauli strings of weight O(n)."""

    def majorana_to_pauli(self, mode: int, majorana_type: int) -> PauliString:
        n = self.n_modes
        x = np.zeros(n, dtype=np.uint8)
        z = np.zeros(n, dtype=np.uint8)

        if majorana_type == 0:
            # γ_{2j} = (⊗_{k<j} Z_k) ⊗ X_j
            z[:mode] = 1
            x[mode] = 1
        else:
            # γ_{2j+1} = (⊗_{k<j} Z_k) ⊗ Y_j
            z[:mode] = 1
            x[mode] = 1
            z[mode] = 1

        return PauliString(x, z)

    def get_cnot_network(self) -> List[Tuple[int, int]]:
        # JW is the reference encoding; no CNOTs from JW
        return []


def conjugate_pauli_by_cnot_network(
    pauli: PauliString, network: List[Tuple[int, int]]
) -> PauliString:
    """Exact conjugation ``C P C^dagger`` by a CNOT network ``C`` (gates applied
    in list order), INCLUDING the sign.

    Write ``P = p * i^{n_Y} X^x Z^z``. CNOT conjugation maps X-type strings to
    X-type strings and Z-type strings to Z-type strings without signs
    (X_c -> X_c X_t, Z_t -> Z_c Z_t), so ``C P C^dagger = p * i^{n_Y} X^{x'} Z^{z'}``
    with (x', z') the symplectic image; converting back to the canonical
    Y-containing form gives the phase factor ``i^{n_Y - n'_Y}``.
    """
    x = pauli.x.astype(np.uint8).copy()
    z = pauli.z.astype(np.uint8).copy()
    n_y = int(np.sum(x & z))
    for ctrl, tgt in network:
        x[tgt] ^= x[ctrl]
        z[ctrl] ^= z[tgt]
    n_y_new = int(np.sum(x & z))
    phase = complex(pauli.phase) * (1j ** ((n_y - n_y_new) % 4))
    phase = complex(round(phase.real), round(phase.imag))
    return PauliString(x, z, phase=phase)


class _CNOTNetworkEncoding(FermionToQubitEncoding):
    """An encoding defined as a computational-basis relabeling of Jordan-Wigner:
    qubit register b = A n (mod 2) for an invertible GF(2) matrix A realized by a
    CNOT network C. Its Majoranas are DEFINED as ``C gamma_a^JW C^dagger``
    (computed exactly, with signs), so the encoding is valid (satisfies the CAR)
    by construction and the Clifford relating it to JW is the network itself.
    """

    def __init__(self, n_modes: int):
        super().__init__(n_modes)
        self._jw = JordanWignerEncoding(n_modes)
        self._majorana_cache: Dict[Tuple[int, int], PauliString] = {}

    def majorana_to_pauli(self, mode: int, majorana_type: int) -> PauliString:
        key = (mode, majorana_type)
        if key not in self._majorana_cache:
            self._majorana_cache[key] = conjugate_pauli_by_cnot_network(
                self._jw.majorana_to_pauli(mode, majorana_type), self.get_cnot_network()
            )
        p = self._majorana_cache[key]
        return PauliString(p.x.copy(), p.z.copy(), phase=p.phase)


class BravyiKitaevEncoding(_CNOTNetworkEncoding):
    """Bravyi-Kitaev encoding (Fenwick-tree form, valid for every n): qubit i
    stores the parity of the occupations of the Fenwick range
    (i+1 - lowbit(i+1), i+1] (1-indexed), so Majoranas have weight O(log n)
    (Bravyi & Kitaev 2002; Seeley, Richard & Love 2012; Havlicek et al. 2017).
    """

    def get_cnot_network(self) -> List[Tuple[int, int]]:
        """CNOT(child -> parent) for every Fenwick-tree edge, parents in
        increasing order (children are final when their parent is processed)."""
        network = []
        for i in range(1, self.n_modes + 1):
            low = i & (-i)
            step = 1
            while step < low:
                network.append((i - step - 1, i - 1))
                step <<= 1
        return network


class ParityEncoding(_CNOTNetworkEncoding):
    """Parity encoding: qubit j stores the parity of modes 0..j, so
    gamma_{2j} = Z_{j-1} X_j X_{j+1}...X_{n-1} and
    gamma_{2j+1} = Y_j X_{j+1}...X_{n-1} (weight O(n))."""

    def get_cnot_network(self) -> List[Tuple[int, int]]:
        return [(i, i + 1) for i in range(self.n_modes - 1)]


class TernaryTreeEncoding(FermionToQubitEncoding):
    """Ternary-tree encoding (Jiang, Kalev, Mruczkiewicz & Neven 2020): qubits are
    the nodes of a complete ternary tree (node i has X/Y/Z children 3i+1, 3i+2,
    3i+3). Each of the 2n+1 root-to-leg paths defines a Pauli string (the edge
    labels along the path); distinct path strings anticommute. Dropping the
    all-Z path leaves 2n Majoranas of weight ceil(log_3(2n+1)), paired in path
    order. This is a valid encoding (checked by ``check_canonical_anticommutation``)
    related to JW by a Clifford that is NOT a CNOT network -- its occupation
    states are not computational-basis states (see ``occupation_state``).
    """

    _LABELS = ((1, 0), (1, 1), (0, 1))  # X, Y, Z as (x, z) bits

    def __init__(self, n_modes: int):
        super().__init__(n_modes)
        self._paths = self._build_paths()

    def _build_paths(self) -> List[PauliString]:
        n = self.n_modes
        legs = []
        for node in range(n):
            for label in range(3):
                child = 3 * node + 1 + label
                if child >= n:
                    legs.append((node, label))
        paths = []
        for node, label in legs:
            x = np.zeros(n, dtype=np.uint8)
            z = np.zeros(n, dtype=np.uint8)
            x[node], z[node] = self._LABELS[label]
            cur = node
            while cur > 0:
                parent = (cur - 1) // 3
                edge_label = (cur - 1) % 3
                x[parent], z[parent] = self._LABELS[edge_label]
                cur = parent
            paths.append(PauliString(x, z))
        # drop the all-Z path (root -> Z -> Z -> ... -> Z leg)
        all_z = [i for i, p in enumerate(paths) if not np.any(p.x)]
        if len(all_z) != 1:
            raise RuntimeError("ternary tree construction error")
        del paths[all_z[0]]
        return paths

    def majorana_to_pauli(self, mode: int, majorana_type: int) -> PauliString:
        p = self._paths[2 * mode + majorana_type]
        return PauliString(p.x.copy(), p.z.copy(), phase=p.phase)

    def get_cnot_network(self) -> Optional[List[Tuple[int, int]]]:
        return None


class BravyiKitaevTreeEncoding(BravyiKitaevEncoding):
    """Bravyi-Kitaev tree encoding (identical to the Fenwick-tree BK here)."""
    pass


class EncodingFamily:
    """
    Collection of all standard fermion-to-qubit encodings.

    Represents the encoding gauge: the Clifford equivalence class of all
    standard encodings. Any two encodings in this family are related by
    a Clifford unitary C such that E'(·) = C E(·) C†.
    """

    _ENCODINGS = {
        EncodingType.JORDAN_WIGNER: JordanWignerEncoding,
        EncodingType.BRAVYI_KITAEV: BravyiKitaevEncoding,
        EncodingType.BRAVYI_KITAEV_TREE: BravyiKitaevTreeEncoding,
        EncodingType.PARITY: ParityEncoding,
        EncodingType.TERNARY_TREE: TernaryTreeEncoding,
    }

    def __init__(self, n_modes: int):
        self.n_modes = n_modes
        self._encodings: Dict[EncodingType, FermionToQubitEncoding] = {}
        for enc_type, enc_class in self._ENCODINGS.items():
            self._encodings[enc_type] = enc_class(n_modes)

    def get(self, encoding_type: Union[EncodingType, str]) -> FermionToQubitEncoding:
        if isinstance(encoding_type, str):
            encoding_type = EncodingType(encoding_type)
        return self._encodings[encoding_type]

    def all_encodings(self) -> List[FermionToQubitEncoding]:
        return list(self._encodings.values())

    def verify_gauge_equivalence(
        self, enc1: EncodingType, enc2: EncodingType
    ) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Verify that two encodings are Clifford-equivalent, and return the
        symplectic matrix of the Clifford relating them.

        Both encodings must satisfy the Majorana CAR. The GF(2) matrix ``S``
        (acting on column symplectic vectors [x | z]) is the unique linear map
        with ``S v_a(enc1) = v_a(enc2)`` for every Majorana a; it is checked to
        be symplectic (S^T Omega S = Omega), which certifies that a Clifford C
        with ``C gamma_a(enc1) C^dag = +/- gamma_a(enc2)`` exists.

        Returns:
            Tuple (is_equivalent, S) -- S is None when the check fails.
        """
        e1 = self.get(enc1)
        e2 = self.get(enc2)
        if not (e1.check_canonical_anticommutation() and e2.check_canonical_anticommutation()):
            return False, None
        m1 = e1.encoding_matrix().T.astype(np.uint8)  # columns = Majorana vectors
        m2 = e2.encoding_matrix().T.astype(np.uint8)
        m1_inv = _gf2_inverse(m1)
        if m1_inv is None:
            return False, None
        S = (m2.astype(np.int64) @ m1_inv.astype(np.int64)) % 2
        n = self.n_modes
        omega = np.zeros((2 * n, 2 * n), dtype=np.int64)
        omega[:n, n:] = np.eye(n, dtype=np.int64)
        omega[n:, :n] = np.eye(n, dtype=np.int64)
        symplectic = np.array_equal((S.T @ omega @ S) % 2, omega)
        return bool(symplectic), (S.astype(np.uint8) if symplectic else None)


def get_encoding(encoding_type: Union[EncodingType, str], n_modes: int) -> FermionToQubitEncoding:
    """Get a specific encoding instance."""
    if isinstance(encoding_type, str):
        encoding_type = EncodingType(encoding_type)
    return EncodingFamily(n_modes).get(encoding_type)


def list_encodings() -> List[str]:
    """List all available encoding types."""
    return [e.value for e in EncodingType]


class CliffordUnitary:
    """
    Representation of a Clifford unitary as a symplectic matrix over GF(2).

    The Clifford group on n qubits (modulo phases) is isomorphic to
    Sp(2n, F₂), the symplectic group over GF(2).
    """

    def __init__(self, n_qubits: int):
        self.n_qubits = n_qubits
        self.symplectic_matrix = np.eye(2 * n_qubits, dtype=np.uint8)
        self.phase_vector = np.zeros(2 * n_qubits, dtype=np.uint8)

    @classmethod
    def from_cnot_network(
        cls, n_qubits: int, cnot_network: List[Tuple[int, int]]
    ) -> "CliffordUnitary":
        """Create Clifford from a CNOT network."""
        clifford = cls(n_qubits)
        for ctrl, tgt in cnot_network:
            clifford.apply_cnot(ctrl, tgt)
        return clifford

    def apply_cnot(self, ctrl: int, tgt: int):
        """Compose CNOT(ctrl, tgt) into the running symplectic tableau.

        On the symplectic vector ``[x_0..x_{n-1}, z_0..z_{n-1}]`` a CNOT(c, t)
        acts by ``x_t += x_c`` and ``z_c += z_t``. Composing this Clifford on the
        left of the current tableau is the pair of GF(2) row operations below
        (toggling individual entries — the previous behaviour — does not compose
        and breaks the symplectic property for multi-gate networks).
        """
        n = self.n_qubits
        self.symplectic_matrix[tgt, :] ^= self.symplectic_matrix[ctrl, :]
        self.symplectic_matrix[n + ctrl, :] ^= self.symplectic_matrix[n + tgt, :]

    def apply_hadamard(self, qubit: int):
        """Apply H gate: swaps X and Z."""
        n = self.n_qubits
        # Swap rows n+qubit and qubit
        self.symplectic_matrix[[qubit, n + qubit]] = self.symplectic_matrix[
            [n + qubit, qubit]
        ]
        self.phase_vector[[qubit, n + qubit]] = self.phase_vector[
            [n + qubit, qubit]
        ]

    def apply_phase(self, qubit: int):
        """Compose S gate: X → Y = XZ, Z → Z (i.e. z_qubit += x_qubit)."""
        n = self.n_qubits
        self.symplectic_matrix[n + qubit, :] ^= self.symplectic_matrix[qubit, :]
        self.phase_vector[qubit] ^= 1

    def conjugate_pauli(self, pauli: PauliString) -> PauliString:
        """Compute C P C† for a Pauli string.

        Note: this tracks the Pauli *support* exactly but not any sign that a
        full Clifford conjugation could introduce (the phase is carried over
        unchanged). That is sufficient for every use of this method in this
        module: they all pass a *single* Pauli generator into a closure that is
        deliberately phase-agnostic (``pauli_lie_closure`` dedups on support
        only), and the dimension of the span of a lone vector does not depend
        on its sign. Do NOT use this method to conjugate one term of a
        multi-term grouped generator (PauliSum): the *relative* sign between
        terms is physically meaningful there, and this method does not track
        it. Verify grouped generators via the exact dense Clifford unitary
        (``clifford_unitary_from_cnot_network``) instead -- see
        ``VQACircuit.verify_gauge_invariance``.
        """
        vec = pauli.to_symplectic()
        new_vec = (self.symplectic_matrix @ vec) % 2
        new_x = new_vec[: self.n_qubits]
        new_z = new_vec[self.n_qubits :]
        # Phase update (simplified)
        return PauliString(new_x, new_z, pauli.phase)

    def __mul__(self, other: "CliffordUnitary") -> "CliffordUnitary":
        """Compose two Cliffords."""
        result = CliffordUnitary(self.n_qubits)
        result.symplectic_matrix = (other.symplectic_matrix @ self.symplectic_matrix) % 2
        # Phase composition is more complex; omitted for brevity
        return result


def _cnot_dense(n_qubits: int, ctrl: int, tgt: int) -> np.ndarray:
    """Dense 2^n x 2^n permutation matrix for CNOT(ctrl, tgt).

    Uses the same MSB-first qubit ordering as ``PauliString.to_matrix`` (qubit q
    occupies bit ``n_qubits - 1 - q`` of the computational-basis index).
    """
    dim = 2 ** n_qubits
    M = np.zeros((dim, dim), dtype=complex)
    for idx in range(dim):
        ctrl_bit = (idx >> (n_qubits - 1 - ctrl)) & 1
        new = idx
        if ctrl_bit:
            new = idx ^ (1 << (n_qubits - 1 - tgt))
        M[new, idx] = 1.0
    return M


def clifford_unitary_from_cnot_network(
    n_qubits: int, cnot_network: List[Tuple[int, int]]
) -> np.ndarray:
    """Build the dense unitary of a CNOT network (a Clifford circuit).

    The returned matrix is the product of the individual CNOT gates and is used
    to verify Clifford-invariance of magic (Lemma 1(ii)): M_2(C|psi>) = M_2(|psi>).
    """
    dim = 2 ** n_qubits
    U = np.eye(dim, dtype=complex)
    for ctrl, tgt in cnot_network:
        U = _cnot_dense(n_qubits, ctrl, tgt) @ U
    return U


def _gf2_inverse(M: np.ndarray) -> Optional[np.ndarray]:
    """Inverse of a square GF(2) matrix (None if singular)."""
    n = M.shape[0]
    A = np.concatenate([M.astype(np.uint8) % 2, np.eye(n, dtype=np.uint8)], axis=1)
    row = 0
    for col in range(n):
        pivot = next((r for r in range(row, n) if A[r, col]), None)
        if pivot is None:
            return None
        if pivot != row:
            A[[row, pivot]] = A[[pivot, row]]
        for r in range(n):
            if r != row and A[r, col]:
                A[r] ^= A[row]
        row += 1
    return A[:, n:]


def verify_lemma1_invariance(
    encoding_family: EncodingFamily,
    dla_generators: List[PauliString],
    state: Optional[np.ndarray] = None,
) -> Dict[str, Optional[bool]]:
    """
    DLA half of Lemma 1, checked with the EXACT symplectic maps relating
    Jordan-Wigner (the encoding of ``dla_generators``) to every other standard
    encoding (``EncodingFamily.verify_gauge_equivalence``).

    The M2 half is not checkable from Pauli generators alone (it needs the
    state); use ``VQACircuit.verify_gauge_invariance``, which rebuilds the
    circuit natively in each encoding and compares both dim(g) and M2.
    ``m2_invariant`` is therefore reported as ``None`` here.
    """
    results: Dict[str, Optional[bool]] = {"dla_dim_invariant": True, "m2_invariant": None}
    base_dla_dim = compute_dla_dimension_from_paulis(dla_generators)
    n = encoding_family.n_modes
    for enc_type in EncodingType:
        if enc_type == EncodingType.JORDAN_WIGNER:
            continue
        ok, S = encoding_family.verify_gauge_equivalence(EncodingType.JORDAN_WIGNER, enc_type)
        if not ok:
            results["dla_dim_invariant"] = False
            break
        transformed = []
        for g in dla_generators:
            v = (S.astype(np.int64) @ g.to_symplectic().astype(np.int64)) % 2
            transformed.append(PauliString(v[:n].astype(np.uint8), v[n:].astype(np.uint8)))
        if compute_dla_dimension_from_paulis(transformed) != base_dla_dim:
            results["dla_dim_invariant"] = False
            break
    return results


def _pack_pauli(pauli: PauliString) -> Tuple[int, int]:
    """Pack a Pauli string into two integers (x bits, z bits)."""
    x_int = 0
    z_int = 0
    for i in range(pauli.n_qubits):
        if pauli.x[i]:
            x_int |= 1 << i
        if pauli.z[i]:
            z_int |= 1 << i
    return x_int, z_int


def _unpack_pauli(x_int: int, z_int: int, n_qubits: int) -> PauliString:
    """Reconstruct a PauliString from packed (x, z) integers."""
    x = np.array([(x_int >> i) & 1 for i in range(n_qubits)], dtype=np.uint8)
    z = np.array([(z_int >> i) & 1 for i in range(n_qubits)], dtype=np.uint8)
    return PauliString(x, z)


def pauli_lie_closure(
    generators: List[PauliString], max_dim: Optional[int] = None
) -> Tuple[List[Tuple[int, int]], int]:
    """Sparse Lie closure over Pauli strings using bit-packed integers.

    The DLA generated by Pauli-string generators has a Pauli basis: whenever two
    basis elements anticommute, their product (another Pauli) is added. Working
    on packed integers (commutation via popcount parity, product via XOR) avoids
    per-pair numpy/object overhead and is dramatically faster than the dense
    real Lie closure for large algebras.

    Returns ``(basis, dim)`` where ``basis`` is the list of packed (x, z) pairs.
    """
    if not generators:
        return [], 0

    n_qubits = generators[0].n_qubits
    cap = max_dim if max_dim is not None else (4 ** n_qubits - 1)

    seen = set()
    basis: List[Tuple[int, int]] = []
    for g in generators:
        key = _pack_pauli(g)
        if key != (0, 0) and key not in seen:
            seen.add(key)
            basis.append(key)

    # Frontier sweep: combine each element with all earlier ones. Newly produced
    # Paulis are appended and processed when the outer index reaches them, so
    # every unordered pair is visited exactly once. This uses O(D) memory (just
    # the basis list and the `seen` set) instead of an O(D^2) queue of pairs.
    i = 0
    while i < len(basis) and len(seen) < cap:
        ax, az = basis[i]
        for j in range(i):
            bx, bz = basis[j]
            # Anticommute iff <a, b> = popcount(ax & bz) + popcount(az & bx) is odd.
            if ((ax & bz).bit_count() + (az & bx).bit_count()) & 1:
                key = (ax ^ bx, az ^ bz)
                if key != (0, 0) and key not in seen:
                    seen.add(key)
                    basis.append(key)
                    if len(seen) >= cap:
                        break
        i += 1

    return basis, len(seen)


def compute_dla_dimension_from_paulis(generators: List[PauliString]) -> int:
    """Compute DLA dimension from Pauli-string generators (sparse Lie closure)."""
    _, dim = pauli_lie_closure(generators)
    return dim


# ---------------------------------------------------------------------------
# PauliSum (grouped-generator) Lie closure.
#
# Some ansatze (e.g. the Fermi-Hubbard HVA) evolve exp(-i*theta*H) where H is a
# *sum* of several Pauli terms sharing ONE parameter (a hopping bond or an
# on-site interaction), not a single Pauli string. The DLA is generated by
# these summed Hermitian operators as single (indivisible) elements, which is a
# genuinely different -- generally smaller -- algebra than the one generated by
# treating each individual Pauli term as its own independent generator. A
# PauliSum is represented as ``{(x_int, z_int): real_coefficient}``.
# ---------------------------------------------------------------------------

PauliSum = Dict[Tuple[int, int], float]


def pauli_sum_from_terms(terms: List[Tuple[complex, "PauliString"]]) -> PauliSum:
    """Build a PauliSum from ``[(scalar, PauliString), ...]``, combining like
    supports. Raises if the result is not Hermitian (nonzero residual
    imaginary part) -- this is a real consistency check on the physics, not a
    formality: it catches sign/phase errors in the Majorana decomposition.
    """
    acc: Dict[Tuple[int, int], complex] = {}
    for scalar, p in terms:
        key = _pack_pauli(p)
        acc[key] = acc.get(key, 0j) + scalar * p.phase
    out: PauliSum = {}
    for key, v in acc.items():
        if abs(v.imag) > 1e-8:
            raise ValueError(
                f"pauli_sum_from_terms: non-Hermitian residual {v} at Pauli {key} "
                "(the input terms do not sum to a Hermitian operator)"
            )
        if abs(v.real) > 1e-12:
            out[key] = v.real
    return out


def _pauli_sum_dot(u: PauliSum, v: PauliSum) -> float:
    """Inner product of two PauliSums under the (orthogonal) Pauli basis."""
    if len(u) > len(v):
        u, v = v, u
    return sum(val * v.get(k, 0.0) for k, val in u.items())


def _pauli_product_bracket_coeff(kA: Tuple[int, int], kB: Tuple[int, int], n_qubits: int) -> float:
    """For anticommuting packed Paulis A, B, return the real c such that
    ``{A,B} := i(AB-BA) = c * R`` where R is the Hermitian Pauli with support
    ``A xor B``. (A,B anticommuting Hermitian Paulis => AB is anti-Hermitian,
    so i*(AB-BA) = 2i*AB is Hermitian and c = 2i*phase(AB) is guaranteed real.)
    """
    PA = _unpack_pauli(kA[0], kA[1], n_qubits)
    PB = _unpack_pauli(kB[0], kB[1], n_qubits)
    c = 2j * (PA * PB).phase
    if abs(c.imag) > 1e-8:
        raise ValueError(f"expected real bracket coefficient, got {c}")
    return c.real


def pauli_sum_bracket(A: PauliSum, B: PauliSum, n_qubits: int) -> PauliSum:
    """Compute ``{A,B} = i(AB-BA)`` for two Hermitian PauliSums; the result is
    again a Hermitian PauliSum (real coefficients)."""
    out: Dict[Tuple[int, int], float] = {}
    for (xA, zA), aA in A.items():
        for (xB, zB), aB in B.items():
            if ((xA & zB).bit_count() + (zA & xB).bit_count()) & 1:  # anticommute
                key = (xA ^ xB, zA ^ zB)
                c = _pauli_product_bracket_coeff((xA, zA), (xB, zB), n_qubits)
                out[key] = out.get(key, 0.0) + aA * aB * c
    return {k: v for k, v in out.items() if abs(v) > 1e-10}


def _pauli_sum_add_if_independent(basis: List[PauliSum], vec: PauliSum) -> bool:
    """Gram-Schmidt: project ``vec`` off the (orthonormal) ``basis``; if a
    nonzero residual remains, normalize and append it. Returns whether a new
    basis element was added."""
    resid = dict(vec)
    for b in basis:
        c = _pauli_sum_dot(resid, b)
        if c != 0.0:
            for k, val in b.items():
                resid[k] = resid.get(k, 0.0) - c * val
    resid = {k: v for k, v in resid.items() if abs(v) > 1e-10}
    norm2 = _pauli_sum_dot(resid, resid)
    if norm2 > 1e-16:
        norm = norm2 ** 0.5
        basis.append({k: v / norm for k, v in resid.items()})
        return True
    return False


def pauli_sum_lie_closure(
    generators: List[PauliSum], n_qubits: int, max_dim: Optional[int] = None
) -> Tuple[List[PauliSum], int]:
    """Sparse Lie closure over PauliSum (grouped, multi-term) generators.

    Generalizes ``pauli_lie_closure`` from single Pauli strings to arbitrary
    real linear combinations of Pauli strings, via Gram-Schmidt orthogonali-
    zation in the (orthogonal) Pauli basis instead of set-membership on a
    single packed key. This is required whenever several Pauli terms share one
    circuit parameter (e.g. Fermi-Hubbard HVA hopping/interaction generators);
    for singleton PauliSums it reduces to the same closure as
    ``pauli_lie_closure`` (just slower, since it re-derives independence via
    inner products rather than a direct set lookup) -- prefer
    ``pauli_lie_closure`` when every generator is a single Pauli term.
    """
    cap = max_dim if max_dim is not None else (4 ** n_qubits - 1)
    basis: List[PauliSum] = []
    for g in generators:
        if len(basis) >= cap:
            break
        _pauli_sum_add_if_independent(basis, g)

    i = 0
    while i < len(basis) and len(basis) < cap:
        for j in range(i):
            br = pauli_sum_bracket(basis[i], basis[j], n_qubits)
            if br:
                _pauli_sum_add_if_independent(basis, br)
                if len(basis) >= cap:
                    break
        i += 1
    return basis, len(basis)


def compute_dla_dimension_from_pauli_sums(generators: List[PauliSum], n_qubits: int) -> int:
    """Compute DLA dimension for grouped (PauliSum) generators."""
    if not generators:
        return 0
    _, dim = pauli_sum_lie_closure(generators, n_qubits)
    return dim


def pauli_sum_to_dense(pauli_sum: PauliSum, n_qubits: int) -> np.ndarray:
    """Materialize a PauliSum as a dense 2^n x 2^n Hermitian matrix (small n
    only -- used for exact verification, e.g. of gauge invariance under
    Clifford conjugation, not for the scaling computation itself)."""
    dim = 2 ** n_qubits
    M = np.zeros((dim, dim), dtype=complex)
    for (x_int, z_int), coeff in pauli_sum.items():
        M += coeff * _unpack_pauli(x_int, z_int, n_qubits).to_matrix()
    return M