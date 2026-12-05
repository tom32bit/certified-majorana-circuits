"""
Uniformly random n-qubit stabilizer states.

Every stabilizer state can be written (Dehaene & De Moor 2003; Van den Nest
2010) as

    |psi> = 2^{-k/2} sum_{c in F_2^k} i^{l.c} (-1)^{q(c)} |h + B c>,

with an affine support ``h + span(B)`` of dimension ``k``, a linear form ``l``
and a quadratic form ``q`` over F_2. For a fixed support of dimension k there
are exactly 2^k * 2^{k(k+1)/2} such states, so sampling k with probability
proportional to the number of states of support dimension k, then a uniform
support, then uniform (l, q), gives the UNIFORM distribution over all
``2^n prod_{j=1..n} (2^j + 1)`` stabilizer states.

Why the crypto layer needs this: uniformly random stabilizer states form an
exact complex-projective 3-design (Kueng & Gross 2015; Webb 2016; Zhu 2017).
Feeding a random stabilizer state into ANY fixed circuit therefore gives an
output ensemble whose second and third moments are exactly Haar, which makes
anticoncentration (Khurana-Tomer Definition 5.1(1)) and the correctness of
the XHOG puzzle provable rather than conjectural (see ``crypto.puzzles``).

Basis-state integers use the package convention: qubit q is bit n-1-q.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple

import numpy as np

from .pauli_fast import popcount_parity


def gaussian_binomial(n: int, k: int, q: int = 2) -> int:
    """Number of k-dimensional subspaces of F_q^n."""
    if k < 0 or k > n:
        return 0
    num = 1
    den = 1
    for i in range(k):
        num *= q ** (n - i) - 1
        den *= q ** (i + 1) - 1
    return num // den


def num_stabilizer_states(n: int) -> int:
    """Total number of n-qubit pure stabilizer states: 2^n prod_{j=1}^n (2^j + 1)."""
    total = 2 ** n
    for j in range(1, n + 1):
        total *= 2 ** j + 1
    return total


def support_dimension_counts(n: int) -> List[int]:
    """Number of stabilizer states whose computational-basis support is an affine
    subspace of dimension k, for k = 0..n (sums to ``num_stabilizer_states(n)``)."""
    counts = []
    for k in range(n + 1):
        n_affine = 2 ** (n - k) * gaussian_binomial(n, k)
        counts.append(n_affine * 2 ** k * 2 ** (k * (k + 1) // 2))
    return counts


@dataclass(frozen=True)
class StabilizerStateDescription:
    """Classical description of a stabilizer state (see module docstring).

    ``basis`` holds k linearly independent n-bit integers spanning the support
    direction, ``shift`` the affine offset, ``linear`` the k-bit mask of the
    linear form l, and ``quadratic`` a tuple of k k-bit masks: row i of the
    upper-triangular matrix Q (bit j set for j >= i), q(c) = sum_{i<=j} Q_ij c_i c_j.
    """

    n: int
    shift: int
    basis: Tuple[int, ...]
    linear: int
    quadratic: Tuple[int, ...]

    @property
    def support_dimension(self) -> int:
        return len(self.basis)


def _is_independent_and_add(basis_reduced: List[int], v: int) -> bool:
    """XOR-basis insertion; returns True (and stores the reduced vector) iff v is
    independent of the vectors already inserted."""
    cur = v
    for b in basis_reduced:
        cur = min(cur, cur ^ b)
    if cur == 0:
        return False
    basis_reduced.append(cur)
    basis_reduced.sort(reverse=True)
    return True


def random_stabilizer_description(
    n: int, rng: Optional[np.random.Generator] = None
) -> StabilizerStateDescription:
    """Sample a uniformly random n-qubit stabilizer state (classical description)."""
    rng = np.random.default_rng() if rng is None else rng
    counts = support_dimension_counts(n)
    total = sum(counts)
    probs = np.array([c / total for c in counts], dtype=float)
    probs /= probs.sum()
    k = int(rng.choice(n + 1, p=probs))

    # Uniform ordered basis of a uniformly random k-dim subspace (rejection).
    while True:
        vecs = [int(v) for v in rng.integers(0, 2 ** n, size=k)] if k > 0 else []
        reduced: List[int] = []
        if all(_is_independent_and_add(reduced, v) for v in vecs):
            break
    shift = int(rng.integers(0, 2 ** n))
    linear = int(rng.integers(0, 2 ** k)) if k > 0 else 0
    quadratic = []
    for i in range(k):
        row = int(rng.integers(0, 2 ** (k - i))) << i if k - i > 0 else 0
        quadratic.append(row)
    return StabilizerStateDescription(n, shift, tuple(vecs), linear, tuple(quadratic))


def stabilizer_statevector(desc: StabilizerStateDescription) -> np.ndarray:
    """Dense statevector of a described stabilizer state (O(2^n) memory)."""
    n, k = desc.n, len(desc.basis)
    psi = np.zeros(2 ** n, dtype=complex)
    c = np.arange(2 ** k, dtype=np.int64)
    x = np.full(c.shape, desc.shift, dtype=np.int64)
    for i, b in enumerate(desc.basis):
        x ^= ((c >> i) & 1) * b
    lin = popcount_parity(c & desc.linear)
    quad = np.zeros(c.shape, dtype=np.int64)
    for i, row in enumerate(desc.quadratic):
        ci = (c >> i) & 1
        quad ^= ci & popcount_parity(c & row)
    phase = (1j ** lin) * (1 - 2 * quad)
    psi[x] = phase / np.sqrt(2.0 ** k)
    return psi


def random_stabilizer_state(n: int, rng: Optional[np.random.Generator] = None) -> np.ndarray:
    """Statevector of a uniformly random n-qubit stabilizer state."""
    return stabilizer_statevector(random_stabilizer_description(n, rng))


# ---------------------------------------------------------------------------
# Clifford+T gate lists. A gate is a tuple: ("h"|"s"|"sdg"|"t"|"tdg"|"x"|"z", q)
# or ("cz", a, b) or ("cx", control, target); qubit q is bit n-1-q of a basis
# index (the package convention). Used by the worst-to-average-case reduction
# (crypto/worst_to_average.py) to embed worst-case circuits into C_B.
# ---------------------------------------------------------------------------

_SINGLE_QUBIT_GATES = {
    "h": np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2.0),
    "s": np.diag([1.0, 1j]),
    "sdg": np.diag([1.0, -1j]),
    "t": np.diag([1.0, np.exp(1j * np.pi / 4)]),
    "tdg": np.diag([1.0, np.exp(-1j * np.pi / 4)]),
    "x": np.array([[0, 1], [1, 0]], dtype=complex),
    "z": np.diag([1.0, -1.0]).astype(complex),
}
_GATE_INVERSE = {"h": "h", "s": "sdg", "sdg": "s", "t": "tdg", "tdg": "t", "x": "x", "z": "z",
                 "cz": "cz", "cx": "cx"}


def apply_gates(psi: np.ndarray, gates: List[tuple], n: int) -> np.ndarray:
    """Apply a Clifford+T gate list (first gate acts first) to a statevector.
    Direct tensor implementation, independent of any Pauli-rotation
    decomposition (so it can be used to verify compilations)."""
    psi = np.array(psi, dtype=complex).reshape((2,) * n)
    for g in gates:
        name = g[0]
        if name in _SINGLE_QUBIT_GATES:
            q = g[1]
            psi = np.moveaxis(np.tensordot(_SINGLE_QUBIT_GATES[name], psi, axes=([1], [q])), 0, q)
        elif name == "cz":
            idx = [slice(None)] * n
            idx[g[1]], idx[g[2]] = 1, 1
            psi = psi.copy()
            psi[tuple(idx)] *= -1
        elif name == "cx":
            c, t = g[1], g[2]
            idx = [slice(None)] * n
            idx[c] = 1
            psi = psi.copy()
            sub = psi[tuple(idx)]
            psi[tuple(idx)] = np.flip(sub, axis=t if t < c else t - 1)
        else:
            raise ValueError(f"unknown gate {g}")
    return psi.reshape(-1)


def invert_gates(gates: List[tuple]) -> List[tuple]:
    """Gate list of the inverse circuit."""
    return [(_GATE_INVERSE[g[0]],) + tuple(g[1:]) for g in reversed(gates)]


def clifford_t_pauli_rotations(gate: tuple, n: int) -> List[tuple]:
    """Pauli-rotation form of one Clifford+T gate:
    ``gate = e^{i phi} prod_k exp(-i alpha_k P_k)`` (first element acts first),
    returned as ``[(PauliString P_k, alpha_k), ...]`` with every alpha_k in
    {k pi/8}. Identities used (all up to a global phase):
    Z = e^{-i(pi/2)Z}, S = e^{-i(pi/4)Z}, T = e^{-i(pi/8)Z};
    H = e^{-i(pi/4)Z} e^{-i(pi/4)X} e^{-i(pi/4)Z};
    CZ = e^{-i(pi/4)Z_a} e^{-i(pi/4)Z_b} e^{+i(pi/4)Z_a Z_b}; CX(c,t) = H_t CZ H_t.
    Feeding these to the certified compiler gives Proposition 4.6's exact
    compilation (``RandomKLocalFermionHamiltonian.compile_gates``)."""
    from .encodings import PauliString

    def pauli(xs=(), zs=()):
        x = np.zeros(n, dtype=np.uint8)
        z = np.zeros(n, dtype=np.uint8)
        x[list(xs)] = 1
        z[list(zs)] = 1
        return PauliString(x, z)

    name = gate[0]
    z_angles = {"z": np.pi / 2, "s": np.pi / 4, "sdg": -np.pi / 4, "t": np.pi / 8, "tdg": -np.pi / 8}
    if name in z_angles:
        return [(pauli(zs=[gate[1]]), z_angles[name])]
    if name == "x":
        return [(pauli(xs=[gate[1]]), np.pi / 2)]
    if name == "h":
        q = gate[1]
        return [(pauli(zs=[q]), np.pi / 4), (pauli(xs=[q]), np.pi / 4), (pauli(zs=[q]), np.pi / 4)]
    if name == "cz":
        a, b = gate[1], gate[2]
        return [(pauli(zs=[a]), np.pi / 4), (pauli(zs=[b]), np.pi / 4), (pauli(zs=[a, b]), -np.pi / 4)]
    if name == "cx":
        h = clifford_t_pauli_rotations(("h", gate[2]), n)
        return h + clifford_t_pauli_rotations(("cz", gate[1], gate[2]), n) + h
    raise ValueError(f"unknown gate {gate}")


def ccz_gates(a: int, b: int, c: int) -> List[tuple]:
    """Exact CCZ (no global phase) from CNOT and T gates, via
    4abc = a + b + c - (a^b) - (a^c) - (b^c) + (a^b^c)."""
    return [("t", a), ("t", b), ("t", c),
            ("cx", a, b), ("tdg", b),          # b <- a^b
            ("cx", a, c), ("tdg", c),          # c <- a^c
            ("cx", b, c), ("tdg", c),          # c <- b^c
            ("cx", a, c), ("t", c),            # c <- a^b^c
            ("cx", b, c), ("cx", a, b)]        # restore c, b


def cubic_phase_circuit(k: int, cubic=(), quadratic=(), linear=()) -> List[tuple]:
    """Worst-case circuit V = H^{(x)k} D_f H^{(x)k} on qubits 0..k-1, where
    D_f = diag((-1)^{f(x)}) for the F_2 polynomial
    f = sum_{(a,b,c) in cubic} x_a x_b x_c + sum_{(a,b) in quadratic} x_a x_b + sum_{a in linear} x_a.
    Then <0|V|0> = gap(f) / 2^k with gap(f) = sum_x (-1)^{f(x)}, and computing
    gap(f) for degree-3 f is #P-hard (Ehrenfeucht-Karpinski 1990; Montanaro 2017,
    Prop. 6). Clifford+T, no ancillas."""
    gates: List[tuple] = [("h", q) for q in range(k)]
    for a, b, c in cubic:
        gates += ccz_gates(a, b, c)
    gates += [("cz", a, b) for a, b in quadratic]
    gates += [("z", a) for a in linear]
    gates += [("h", q) for q in range(k)]
    return gates


def cubic_gap(k: int, cubic=(), quadratic=(), linear=()) -> int:
    """gap(f) = sum_{x in F_2^k} (-1)^{f(x)} by brute force (variable x_q = bit q)."""
    total = 0
    for v in range(2 ** k):
        bit = [(v >> q) & 1 for q in range(k)]
        f = sum(bit[a] & bit[b] & bit[c] for a, b, c in cubic)
        f += sum(bit[a] & bit[b] for a, b in quadratic) + sum(bit[a] for a in linear)
        total += 1 - 2 * (f & 1)
    return total


def stabilizer_preparation_circuit(desc: StabilizerStateDescription) -> List[tuple]:
    """Clifford gate list (H, S, Z, CZ, CX, X) preparing ``stabilizer_statevector(desc)``
    EXACTLY (including global phase) from |0...0>.

    Construction: row-reduce the support basis to reduced echelon form with
    pivot qubits p_i (tracking the change of parameters c = G^T c'); put |+> on
    the pivots; apply the phase function in the new coordinates (S gates for
    the linear form plus CZ corrections, because i^{sum c_i} differs from
    i^{(sum c_i) mod 2} by (-1)^{e_2(c)}; Z/CZ for the quadratic form); fan the
    pivots out to the other support columns with CNOTs; finally X on the shift.
    """
    n, k = desc.n, len(desc.basis)
    rows = [[(b >> (n - 1 - q)) & 1 for q in range(n)] for b in desc.basis]
    G = [[1 if i == j else 0 for j in range(k)] for i in range(k)]
    pivots: List[int] = []
    r = 0
    for col in range(n):
        if r == k:
            break
        piv = next((i for i in range(r, k) if rows[i][col]), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        G[r], G[piv] = G[piv], G[r]
        for i in range(k):
            if i != r and rows[i][col]:
                rows[i] = [a ^ b for a, b in zip(rows[i], rows[r])]
                G[i] = [a ^ b for a, b in zip(G[i], G[r])]
        pivots.append(col)
        r += 1
    if r != k:
        raise ValueError("support basis is not linearly independent")

    def orig_lin(c: List[int]) -> int:
        return sum(c[i] * ((desc.linear >> i) & 1) for i in range(k)) & 1

    def orig_quad(c: List[int]) -> int:
        tot = 0
        for i in range(k):
            if c[i]:
                tot += sum(((desc.quadratic[i] >> j) & 1) * c[j] for j in range(k))
        return tot & 1

    def to_c(cprime: List[int]) -> List[int]:  # c = G^T c'
        return [sum(G[i][j] * cprime[i] for i in range(k)) & 1 for j in range(k)]

    def unit(i: int, j: Optional[int] = None) -> List[int]:
        v = [0] * k
        v[i] = 1
        if j is not None:
            v[j] ^= 1
        return v

    lin = [orig_lin(to_c(unit(i))) for i in range(k)]
    qdiag = [orig_quad(to_c(unit(i))) for i in range(k)]
    gates: List[tuple] = [("h", pivots[i]) for i in range(k)]
    in_l = [i for i in range(k) if lin[i]]
    gates += [("s", pivots[i]) for i in in_l]
    gates += [("z", pivots[i]) for i in range(k) if qdiag[i]]
    for i in range(k):
        for j in range(i + 1, k):
            off = orig_quad(to_c(unit(i, j))) ^ qdiag[i] ^ qdiag[j]
            corr = 1 if (lin[i] and lin[j]) else 0
            if off ^ corr:
                gates.append(("cz", pivots[i], pivots[j]))
    for i in range(k):
        for col in range(n):
            if col != pivots[i] and rows[i][col]:
                gates.append(("cx", pivots[i], col))
    gates += [("x", q) for q in range(n) if (desc.shift >> (n - 1 - q)) & 1]
    return gates


def _span(vecs: Tuple[int, ...]) -> frozenset:
    pts = {0}
    for v in vecs:
        pts |= {p ^ v for p in pts}
    return frozenset(pts)


def enumerate_stabilizer_descriptions(n: int) -> List[StabilizerStateDescription]:
    """Exactly one description per n-qubit stabilizer state: one ordered basis per
    distinct subspace, one shift per coset, and all (l, q). Exponential in n --
    intended for exact verification at n <= 3 only. The length of the result
    equals ``num_stabilizer_states(n)`` iff the parametrization is a bijection,
    which the test suite checks by deduplicating the resulting statevectors."""
    if n > 3:
        raise ValueError("enumeration is only intended for n <= 3")
    import itertools

    out: List[StabilizerStateDescription] = []
    for k in range(n + 1):
        subspaces = {}
        for vecs in itertools.combinations(range(1, 2 ** n), k):
            reduced: List[int] = []
            if all(_is_independent_and_add(reduced, v) for v in vecs):
                subspaces.setdefault(_span(vecs), vecs)
        for span, vecs in subspaces.items():
            cosets = {}
            for shift in range(2 ** n):
                cosets.setdefault(frozenset(shift ^ p for p in span), shift)
            for shift in cosets.values():
                for linear in range(2 ** k):
                    for qbits in range(2 ** (k * (k + 1) // 2)):
                        quadratic = []
                        pos = 0
                        for i in range(k):
                            width = k - i
                            quadratic.append(((qbits >> pos) & ((1 << width) - 1)) << i)
                            pos += width
                        out.append(
                            StabilizerStateDescription(n, shift, tuple(vecs), linear, tuple(quadratic))
                        )
    return out
