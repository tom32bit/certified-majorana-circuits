"""
Fast statevector kernels for Pauli strings and Pauli-rotation circuits.

Conventions match ``PauliString.to_matrix``: qubit ``q`` is bit ``n-1-q`` of
the computational-basis index (MSB-first), and a ``PauliString`` with bits
``(x, z)`` and phase ``p`` is the operator ``p * (tensor_q sigma(x_q, z_q))``
with ``sigma(1, 1) = Y = [[0, -i], [i, 0]]``.

For such a Pauli ``P = p * i^{n_Y} X^x Z^z`` one has
``P|b> = p * i^{n_Y} (-1)^{z.b} |b xor x>``, hence
``(P psi)[c] = p * i^{n_Y} (-1)^{z.(c xor x)} psi[c xor x]``.
Applying a Pauli therefore costs O(2^n) instead of the O(4^n) of a dense
matrix-vector product, and a rotation ``exp(-i phi P)`` (P Hermitian, P^2 = I)
is ``cos(phi) psi - i sin(phi) P psi``. This is what makes the cryptographic
sampling families (``crypto.puzzles``) and the certified-compilation checks
tractable well beyond the dense-unitary sizes used elsewhere in the package.
"""

from __future__ import annotations

from typing import Iterable, Optional, Sequence

import numpy as np

_BITWISE_COUNT = getattr(np, "bitwise_count", None)  # numpy >= 2.0


def popcount_parity(a: np.ndarray) -> np.ndarray:
    """Parity (0 or 1) of the population count of every entry of an integer array."""
    if _BITWISE_COUNT is not None:
        return (_BITWISE_COUNT(a) & 1).astype(np.int64)
    a = np.array(a, dtype=np.int64, copy=True)
    parity = np.zeros(a.shape, dtype=np.int64)
    while np.any(a):
        parity ^= a & 1
        a >>= 1
    return parity


class FastPauli:
    """A phased Pauli string prepared for O(2^n) action on statevectors.

    ``factor`` already includes the PauliString phase and the ``i^{n_Y}``
    factor, so ``apply`` is a gather, a sign flip and a scalar multiply.
    """

    __slots__ = ("n", "x", "z", "factor")

    def __init__(self, n: int, x: int, z: int, factor: complex):
        self.n = n
        self.x = int(x)
        self.z = int(z)
        self.factor = complex(factor)

    @classmethod
    def from_pauli_string(cls, pauli) -> "FastPauli":
        n = pauli.n_qubits
        x = z = 0
        n_y = 0
        for q in range(n):
            bit = 1 << (n - 1 - q)
            xq, zq = int(pauli.x[q]), int(pauli.z[q])
            if xq:
                x |= bit
            if zq:
                z |= bit
            if xq and zq:
                n_y += 1
        return cls(n, x, z, complex(pauli.phase) * (1j ** n_y))

    @property
    def is_hermitian(self) -> bool:
        """True iff the phased Pauli is Hermitian (overall factor is real up to i^{n_Y})."""
        n_y = bin(self.x & self.z).count("1")
        base = self.factor / (1j ** n_y)
        return abs(base.imag) < 1e-12

    def apply(self, psi: np.ndarray, idx: Optional[np.ndarray] = None) -> np.ndarray:
        """Return ``P psi`` (psi of length 2^n, any leading axes not supported)."""
        if idx is None:
            idx = np.arange(psi.shape[0], dtype=np.int64)
        src = idx ^ self.x
        sign = 1 - 2 * popcount_parity(src & self.z)
        return self.factor * sign * psi[src]


def apply_rotation(
    psi: np.ndarray, pauli: FastPauli, phi: float, idx: Optional[np.ndarray] = None
) -> np.ndarray:
    """Return ``exp(-i phi P) psi`` for a Hermitian Pauli ``P``."""
    if phi == 0.0:
        return psi
    return np.cos(phi) * psi - 1j * np.sin(phi) * pauli.apply(psi, idx)


def apply_rotation_sequence(
    psi: np.ndarray,
    paulis: Sequence[FastPauli],
    angles: Iterable[float],
    idx: Optional[np.ndarray] = None,
) -> np.ndarray:
    """Apply ``exp(-i angles[j] paulis[j])`` for j = 0, 1, ... in order (first
    element acts first). Zero angles are skipped (exact identity)."""
    if idx is None:
        idx = np.arange(psi.shape[0], dtype=np.int64)
    for pauli, phi in zip(paulis, angles):
        if phi != 0.0:
            psi = np.cos(phi) * psi - 1j * np.sin(phi) * pauli.apply(psi, idx)
    return psi


def apply_gate_sequence(
    psi: np.ndarray,
    paulis: Sequence[FastPauli],
    sequence: Iterable[tuple],
    idx: Optional[np.ndarray] = None,
) -> np.ndarray:
    """Apply a list of ``(generator_index, angle)`` rotations in order."""
    if idx is None:
        idx = np.arange(psi.shape[0], dtype=np.int64)
    for g, phi in sequence:
        if phi != 0.0:
            psi = np.cos(phi) * psi - 1j * np.sin(phi) * paulis[g].apply(psi, idx)
    return psi
