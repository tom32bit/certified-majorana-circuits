"""
Anticoncentration diagnostics for the NATIVE unit-phase ensemble
(input |0...0>, angles uniform, no stabilizer twirl) of a Pauli-rotation
circuit family such as Family B.

Collision identity (research document Sec. 7.3, Theorem D1'; proved there):
for U = prod_j exp(-i phi_j h_j) with i.i.d. uniform phases (continuous, or
any grid {2 pi k/N} with N not dividing 2 or 4),

    E_phi[ 2^n sum_x p(x)^2 ]  =  E_b[ 2^{ dim( Lambda  cap  W_b Lambda ) } ],

where Lambda is the Z-type Lagrangian subspace of F_2^{2n} (the stabilizer
group of |0...0>), b is a uniformly random coin vector and
W_b = prod_j T_{g_j}^{b_j} is the product of the symplectic transvections
T_g(v) = v + <v, g> g of the generators g_j (in circuit order). Equivalently,
the diagonal Pauli-mixing Markov chain of Theorem D1 is the action of this
random transvection product on nonzero vectors. Since
dim(Lambda cap W Lambda) = n - rank(X-block of W restricted to Lambda),
the average collision probability of the uniform-phase ensemble can be
estimated CLASSICALLY in poly(n) time per sample -- far beyond statevector
sizes. This module provides:

* ``collision_exact_chain``      -- exact value via the Markov chain (n <= 8)
* ``collision_coin_enumeration`` -- exact value by enumerating all coin
                                    patterns (tiny instances; checks the identity)
* ``collision_transvection_mc``  -- Monte-Carlo estimate (any n <= 64)
* ``pauli_mixing_spectrum``      -- one-layer chain diagnostics (n <= 6):
                                    |lambda_2|, singular-value gap, averaged
                                    gap and the Lemma-P bound
"""

from __future__ import annotations

import itertools
import math
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from ..core.encodings import _pack_pauli
from ..core.pauli_fast import popcount_parity

_BITWISE_COUNT = getattr(np, "bitwise_count", None)


def symplectic_generators(circuit) -> List[Tuple[int, int]]:
    """(x, z) bit-packed symplectic vectors (qubit i = bit i) of the circuit's
    single-Pauli generators, in circuit order."""
    return [_pack_pauli(p) for p in circuit.build_generators()]


def _anticommute_mask(xs: np.ndarray, zs: np.ndarray, gx: int, gz: int) -> np.ndarray:
    return popcount_parity((xs & gz) ^ (zs & gx)).astype(bool)


def collision_exact_chain(circuit, n_layers: int = 1) -> float:
    """Exact E[2^n sum_x p(x)^2] for the native unit-phase ensemble, via the
    diagonal Pauli-mixing Markov chain on the 4^n - 1 nonidentity Paulis
    (memory ~ 4^n * 2^n floats; n <= 8)."""
    n = circuit.n_qubits
    if n > 8:
        raise ValueError("exact chain is limited to n <= 8; use collision_transvection_mc")
    gens = symplectic_generators(circuit)
    size = 4 ** n
    s = np.arange(size, dtype=np.int64)
    xs, zs = s >> n, s & ((1 << n) - 1)
    starts = np.arange(1, 2 ** n, dtype=np.int64)  # nonzero Z-type vectors (x = 0)
    prob = np.zeros((size, len(starts)))
    prob[starts, np.arange(len(starts))] = 1.0
    for _ in range(n_layers):
        for gx, gz in gens:
            g = (gx << n) | gz
            anti = _anticommute_mask(xs, zs, gx, gz)
            partner = s ^ g
            new = prob.copy()
            new[anti] = 0.5 * (prob[anti] + prob[partner[anti]])
            prob = new
    z_rows = np.arange(1, 2 ** n, dtype=np.int64)  # x-part zero <=> index < 2^n
    return float(1.0 + prob[z_rows].sum())


def _lagrangian_intersection_dim(xs_cols: Sequence[int], n: int) -> int:
    """n - rank of the X-parts of the images of the Z-basis vectors."""
    basis: List[int] = []
    for v in xs_cols:
        cur = int(v)
        for b in basis:
            cur = min(cur, cur ^ b)
        if cur:
            basis.append(cur)
            basis.sort(reverse=True)
    return n - len(basis)


def _apply_transvections(
    X: np.ndarray, Z: np.ndarray, gens: Sequence[Tuple[int, int]], coins: np.ndarray
) -> None:
    """In place: apply T_g (for coin = 1) to the column vectors (X[i], Z[i])."""
    for (gx, gz), c in zip(gens, coins):
        if c:
            if _BITWISE_COUNT is not None:
                s = (_BITWISE_COUNT((X & np.uint64(gz)) ^ (Z & np.uint64(gx))) & 1).astype(bool)
            else:
                s = popcount_parity(((X & np.uint64(gz)) ^ (Z & np.uint64(gx))).astype(np.int64)).astype(bool)
            if s.any():
                X[s] ^= np.uint64(gx)
                Z[s] ^= np.uint64(gz)


def collision_coin_enumeration(circuit, n_layers: int = 1, max_patterns: int = 2 ** 16) -> float:
    """Exact E_b[2^{dim(Lambda cap W_b Lambda)}] by enumerating every coin
    pattern (only for tiny m * n_layers). Must equal ``collision_exact_chain``."""
    n = circuit.n_qubits
    gens = symplectic_generators(circuit) * n_layers
    if 2 ** len(gens) > max_patterns:
        raise ValueError("too many coin patterns; use collision_transvection_mc")
    total = 0.0
    for coins in itertools.product((0, 1), repeat=len(gens)):
        X = np.zeros(n, dtype=np.uint64)
        Z = np.array([1 << i for i in range(n)], dtype=np.uint64)
        _apply_transvections(X, Z, gens, np.array(coins))
        total += 2.0 ** _lagrangian_intersection_dim(X.tolist(), n)
    return total / 2 ** len(gens)


def collision_transvection_mc(
    circuit=None,
    n_layers: int = 1,
    samples: int = 100,
    rng: Optional[np.random.Generator] = None,
    generators: Optional[Sequence[Tuple[int, int]]] = None,
    n: Optional[int] = None,
) -> Dict[str, float]:
    """Monte-Carlo estimate of E[2^n sum_x p(x)^2] for the native unit-phase
    ensemble via the collision identity (classical, poly(n) per sample).

    Pass either a circuit or (generators, n). Returns mean, standard error and
    the empirical distribution of k = dim(Lambda cap W Lambda) (the collision
    weight is 2^k, so the tail of k is what controls anticoncentration)."""
    rng = np.random.default_rng() if rng is None else rng
    if generators is None:
        generators = symplectic_generators(circuit)
        n = circuit.n_qubits
    if n is None or n > 64:
        raise ValueError("need n <= 64")
    gens = list(generators) * n_layers
    vals, ks = [], []
    for _ in range(samples):
        X = np.zeros(n, dtype=np.uint64)
        Z = np.array([1 << i for i in range(n)], dtype=np.uint64)
        _apply_transvections(X, Z, gens, rng.integers(0, 2, size=len(gens)))
        k = _lagrangian_intersection_dim(X.tolist(), n)
        ks.append(k)
        vals.append(2.0 ** k)
    vals = np.array(vals)
    counts = np.bincount(ks)
    return {
        "mean": float(vals.mean()),
        "stderr": float(vals.std(ddof=1) / math.sqrt(samples)) if samples > 1 else float("nan"),
        "haar": 2.0 * 2 ** n / (2 ** n + 1),
        "k_distribution": {int(k): float(c / samples) for k, c in enumerate(counts) if c},
        "samples": float(samples),
    }


def pauli_mixing_spectrum(circuit) -> Dict[str, float]:
    """One-layer diagonal Pauli-mixing chain M = T_{g_1} ... T_{g_m} on the
    4^n - 1 nonidentity Paulis (n <= 6): second-largest eigenvalue modulus,
    the SINGULAR-VALUE gap 1 - ||M restricted to 1-perp|| (the quantity that
    controls finite-depth convergence for this non-normal M), the spectral
    gap of the averaged chain A = (1/m) sum_j T_{g_j}, and the Lemma-P lower
    bound gamma_avg / (8m) on the singular-value gap."""
    n = circuit.n_qubits
    if n > 6:
        raise ValueError("dense spectrum limited to n <= 6")
    gens = symplectic_generators(circuit)
    size = 4 ** n - 1
    s = np.arange(1, 4 ** n, dtype=np.int64)
    xs, zs = s >> n, s & ((1 << n) - 1)
    M = np.eye(size)
    A = np.zeros((size, size))
    for gx, gz in gens:
        g = (gx << n) | gz
        T = np.eye(size)
        anti = np.flatnonzero(_anticommute_mask(xs, zs, gx, gz))
        partner = (s[anti] ^ g) - 1
        T[anti, anti] = 0.5
        T[anti, partner] = 0.5
        M = M @ T
        A += T
    A /= len(gens)
    ev = np.sort(np.abs(np.linalg.eigvals(M)))[::-1]
    J = np.full((size, size), 1.0 / size)
    sigma = float(np.linalg.norm(M - J, 2))
    eva = np.sort(np.linalg.eigvalsh((A + A.T) / 2))[::-1]
    gamma_avg = float(1.0 - eva[1])
    return {
        "n_generators": float(len(gens)),
        "lambda2_modulus": float(ev[1]),
        "eigenvalue_gap": float(1.0 - ev[1]),
        "singular_value_gap": float(1.0 - sigma),
        "averaged_gap": gamma_avg,
        "lemma_p_bound": gamma_avg / (8.0 * len(gens)),
    }
