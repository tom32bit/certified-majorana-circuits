"""
Worst-to-average-case reduction for the output probabilities of the certified
sampling family C_B (research document Version 5.1, Section 7.2: Theorem W2A
and Corollary W2A-R).

The reduction is Movassagh's Cayley path (Nature Physics 2023) specialised to
one-parameter Pauli rotations. For a Hermitian Pauli h (h^2 = 1) and
u = tan(theta / 2),

    exp(-i theta h) = (1 - i u h)(1 + i u h)^{-1} = (1 - i u h)^2 / (1 + u^2),

and theta ~ Uniform[0, 2 pi) is the same as u ~ standard Cauchy. Steps (each
is executable here at small sizes, and the test suite checks every one):

1. Hiding.        p_{s,theta,a}(x) = p_{s,theta,a xor x}(0^n), so an oracle for
                  p_C(0^n) on random C is as good as one for p_C(x) on random (C, x).
2. Embedding.     For uniformly random (s, a) and a worst-case Clifford+T
                  circuit V, the certified compiler gives angles theta* with
                  X^a U(theta*) |s> = e^{i phi} V |0^n>  (``embed_worst_case``
                  compiles X^a V C_s^dagger, C_s the Clifford preparing |s>).
3. Rational path. u_j(t) = (1 - t) u*_j + t u^r_j with u^r i.i.d. standard
                  Cauchy: p(t) = Q(t) / D(t)^2 with D(t) = prod_j (1 + u_j(t)^2)
                  known to the reduction and Q a real polynomial of degree
                  <= 4M, where M is the number of rotations (``RotationPath``,
                  ``ExactRotationPath``).
4. Closeness.     u_j(t) ~ Cauchy((1 - t) u*_j, t); the closed-form Cauchy KL
                  divergence (Chyzak-Nielsen 2019) and Pinsker give
                  TV(law(theta(t)), uniform) <= (1 - t) M / sqrt(2) whenever
                  |u*| <= 1 and t >= 1/2 (``path_tv_bound``).
5. Decoding.      Query the oracle at t_i in [1 - Delta, 1], form
                  Q_i = p_i D(t_i)^2 and decode the degree-4M polynomial with
                  Berlekamp-Welch (exact theorem) or interpolate at Chebyshev
                  nodes (robust corollary); output Q(0) / D(0)^2.

Exact arithmetic: if the stabilizer input is exact (amplitudes in
{0, +-1, +-i} / 2^{k/2}) and every u is rational, every p(t) is an exact
rational number. ``ExactRotationPath`` computes it with Gaussian-integer
arithmetic; ``recover_probability_exact`` runs the whole reduction step 5 on
exact data (Berlekamp-Welch over Q, implemented as decoding modulo a
word-size prime to locate the agreement set, then exact interpolation and
exact verification).
"""

from __future__ import annotations

import hashlib
import math
from fractions import Fraction
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

from ..core.pauli_fast import FastPauli, apply_rotation_sequence
from ..core.stabilizer import (
    StabilizerStateDescription,
    invert_gates,
    stabilizer_preparation_circuit,
    stabilizer_statevector,
)

# ---------------------------------------------------------------------------
# Cayley parametrisation of a rotation angle
# ---------------------------------------------------------------------------


def reduce_angle(theta) -> np.ndarray:
    """Representative of theta modulo pi in [-pi/2, pi/2). Changing theta by pi
    multiplies exp(-i theta h) by -1 (a global phase), so output probabilities
    are unchanged, and the reduced angle has |tan(theta/2)| <= 1."""
    return np.mod(np.asarray(theta, dtype=float) + np.pi / 2, np.pi) - np.pi / 2


def cayley_parameter(theta) -> np.ndarray:
    """u = tan(theta / 2): exp(-i theta h) = (1 - i u h)^2 / (1 + u^2)."""
    return np.tan(np.asarray(theta, dtype=float) / 2)


def angle_from_cayley(u) -> np.ndarray:
    """Inverse map, into the family's angle range [0, 2 pi)."""
    return np.mod(2 * np.arctan(np.asarray(u, dtype=float)), 2 * np.pi)


# ---------------------------------------------------------------------------
# Step 4: closeness of the path to the family distribution
# ---------------------------------------------------------------------------


def cauchy_kl(mu1: float, gamma1: float, mu2: float = 0.0, gamma2: float = 1.0) -> float:
    """KL(Cauchy(mu1, gamma1) || Cauchy(mu2, gamma2))
    = log(((gamma1 + gamma2)^2 + (mu1 - mu2)^2) / (4 gamma1 gamma2))
    (Chyzak-Nielsen, arXiv:1905.10965; finite and symmetric)."""
    return float(math.log(((gamma1 + gamma2) ** 2 + (mu1 - mu2) ** 2) / (4.0 * gamma1 * gamma2)))


def cauchy_tv_numeric(mu: float, gamma: float) -> float:
    """TV(Cauchy(mu, gamma), Cauchy(0, 1)) by quadrature, after the substitution
    x = tan(phi), under which Cauchy(0, 1) becomes the uniform law on (-pi/2, pi/2)."""
    from scipy.integrate import quad

    def integrand(phi: float) -> float:
        c, s = math.cos(phi), math.sin(phi)
        return abs(gamma / (gamma * gamma * c * c + (s - mu * c) ** 2) - 1.0)

    val, _ = quad(integrand, -math.pi / 2, math.pi / 2, limit=500)
    return val / (2.0 * math.pi)


def path_tv_bound(u_star, t: float) -> float:
    """Upper bound on TV(law of theta(t), uniform^M) for u_j(t) = (1-t) u*_j + t U_j,
    U_j i.i.d. standard Cauchy: u_j(t) ~ Cauchy((1-t) u*_j, t), so by Pinsker and
    subadditivity of TV over independent coordinates the bound is
    sum_j sqrt(KL_j / 2), capped at 1. For |u*_j| <= 1 and t >= 1/2 it is at most
    (1 - t) M / sqrt(2) (see ``simple_path_tv_bound``)."""
    if t <= 0:
        return 1.0
    u_star = np.asarray(u_star, dtype=float).reshape(-1)
    total = sum(math.sqrt(max(cauchy_kl((1 - t) * u, t), 0.0) / 2.0) for u in u_star)
    return min(1.0, total)


def simple_path_tv_bound(M: int, t: float) -> float:
    """(1 - t) M / sqrt(2): valid for |u*| <= 1 and 1/2 <= t <= 1, since then
    KL_j = log(1 + (1-t)^2 (1 + u*_j^2) / (4t)) <= (1-t)^2 / (2t) <= (1-t)^2."""
    return (1.0 - t) * M / math.sqrt(2.0)


# ---------------------------------------------------------------------------
# Step 3: the rational path (floating point)
# ---------------------------------------------------------------------------


class RotationPath:
    """p(t) = |<y| prod_j exp(-i theta_j(t) h_j) |psi_0>|^2 along the Cayley path
    u_j(t) = (1 - t) u*_j + t u^r_j between a target instance (t = 0) and a
    random one (t = 1).

    Args:
        paulis: the M rotation generators in application order (for C_B:
            the family's generators repeated L times).
        input_state: |psi_0> (for C_B: the stabilizer input |s>).
        output_index: y with p = |<y|U|psi_0>|^2 (for C_B and output x: y = x xor a).
        theta_star: target angles (reduced mod pi internally, so |u*| <= 1).
        u_random: the random endpoint u^r (i.i.d. standard Cauchy for C_B).
    """

    def __init__(self, paulis: Sequence[FastPauli], input_state, output_index: int, theta_star, u_random):
        self.paulis = list(paulis)
        self.M = len(self.paulis)
        theta_star = np.asarray(theta_star, dtype=float).reshape(-1)
        if theta_star.shape[0] != self.M:
            raise ValueError("theta_star must have one angle per rotation")
        self.u_star = cayley_parameter(reduce_angle(theta_star))
        self.u_random = np.asarray(u_random, dtype=float).reshape(-1)
        if self.u_random.shape[0] != self.M:
            raise ValueError("u_random must have one entry per rotation")
        self.psi0 = np.asarray(input_state, dtype=complex)
        self.y = int(output_index)
        self._idx = np.arange(self.psi0.shape[0], dtype=np.int64)

    @classmethod
    def for_family(cls, family, stabilizer, theta_star, mask: int, rng: np.random.Generator, x: int = 0):
        """Path for a C_B instance (stabilizer, theta_star of shape (L, m), mask)
        and output x, with a fresh standard-Cauchy endpoint."""
        theta_star = np.asarray(theta_star, dtype=float)
        L = theta_star.reshape(-1, family.m).shape[0]
        psi0 = stabilizer_statevector(stabilizer) if stabilizer is not None else np.eye(2 ** family.n)[0]
        return cls(list(family.paulis) * L, psi0, x ^ mask, theta_star, rng.standard_cauchy(L * family.m))

    @property
    def degree(self) -> int:
        """Degree bound 4M of the numerator polynomial Q(t)."""
        return 4 * self.M

    def u(self, t: float) -> np.ndarray:
        return (1.0 - t) * self.u_star + t * self.u_random

    def angles(self, t: float) -> np.ndarray:
        """theta(t) in [0, 2 pi): the C_B instance queried at path point t."""
        return angle_from_cayley(self.u(t))

    def log_denominator(self, t: float) -> float:
        """log D(t) = sum_j log(1 + u_j(t)^2)."""
        return float(np.sum(np.log1p(self.u(t) ** 2)))

    def numerator_amplitude(self, t: float) -> complex:
        """A(t) = <y| prod_j (1 - i u_j(t) h_j)^2 |psi_0>, a polynomial of degree
        <= 2M in t (unnormalised: overflows for large M; use for M <~ 200)."""
        psi = self.psi0.copy()
        for P, uj in zip(self.paulis, self.u(t)):
            for _ in range(2):
                psi = psi - 1j * uj * P.apply(psi, self._idx)
        return complex(psi[self.y])

    def numerator(self, t: float) -> float:
        """Q(t) = |A(t)|^2, a real polynomial of degree <= 4M."""
        return abs(self.numerator_amplitude(t)) ** 2

    def probability(self, t: float) -> float:
        """p(t) from the rational form Q(t) / D(t)^2."""
        return self.numerator(t) / math.exp(2.0 * self.log_denominator(t))

    def probability_direct(self, t: float) -> float:
        """p(t) by direct simulation of the rotations exp(-i theta_j(t) h_j)."""
        psi = apply_rotation_sequence(self.psi0, self.paulis, self.angles(t), self._idx)
        return float(abs(psi[self.y]) ** 2)


# ---------------------------------------------------------------------------
# Step 3 in exact arithmetic
# ---------------------------------------------------------------------------


def exact_input_amplitudes(stabilizer: Optional[StabilizerStateDescription], n: int) -> Tuple[List[int], List[int], int]:
    """Gaussian-integer amplitudes (re, im) and k with |s> = (re + i im) / 2^{k/2}
    (k = support dimension); |0^n> when ``stabilizer`` is None."""
    if stabilizer is None:
        re = [0] * (2 ** n)
        re[0] = 1
        return re, [0] * (2 ** n), 0
    k = len(stabilizer.basis)
    v = stabilizer_statevector(stabilizer) * math.sqrt(2.0 ** k)
    re = [int(round(z.real)) for z in v]
    im = [int(round(z.imag)) for z in v]
    if any(abs(complex(r, i) - z) > 1e-9 for r, i, z in zip(re, im, v)):
        raise AssertionError("stabilizer amplitudes are not Gaussian integers / 2^{k/2}")
    return re, im, k


def _pauli_table(P: FastPauli, dim: int) -> Tuple[List[int], List[Tuple[int, int]]]:
    """(src, coef): (P psi)[c] = coef[c] * psi[src[c]] with coef[c] in {+-1, +-i}."""
    f = complex(P.factor)
    fr, fi = int(round(f.real)), int(round(f.imag))
    if abs(complex(fr, fi) - f) > 1e-12 or abs(fr) + abs(fi) != 1:
        raise ValueError("Pauli factor must be in {+-1, +-i}")
    src, coef = [], []
    for c in range(dim):
        s = c ^ P.x
        sign = -1 if bin(s & P.z).count("1") & 1 else 1
        src.append(s)
        coef.append((sign * fr, sign * fi))
    return src, coef


class ExactRotationPath:
    """Exact rational version of ``RotationPath``: u*, u^r and t are Fractions,
    the input is an exact stabilizer state, and p(t), Q(t), D(t) are exact
    Fractions (Gaussian-integer arithmetic; sizes up to n ~ 6, M ~ 50)."""

    def __init__(
        self,
        paulis: Sequence[FastPauli],
        stabilizer: Optional[StabilizerStateDescription],
        n: int,
        output_index: int,
        u_star: Sequence,
        u_random: Sequence,
    ):
        self.paulis = list(paulis)
        self.M = len(self.paulis)
        self.n = n
        self.y = int(output_index)
        self.u_star = [Fraction(v) for v in u_star]
        self.u_random = [Fraction(v) for v in u_random]
        if len(self.u_star) != self.M or len(self.u_random) != self.M:
            raise ValueError("need one u* and one u^r per rotation")
        self.re0, self.im0, self.k = exact_input_amplitudes(stabilizer, n)
        self._tables = [_pauli_table(P, 2 ** n) for P in self.paulis]

    @property
    def degree(self) -> int:
        return 4 * self.M

    def u(self, t) -> List[Fraction]:
        t = Fraction(t)
        return [(1 - t) * a + t * b for a, b in zip(self.u_star, self.u_random)]

    def denominator(self, t) -> Fraction:
        """D(t) = prod_j (1 + u_j(t)^2)."""
        out = Fraction(1)
        for v in self.u(t):
            out *= 1 + v * v
        return out

    def numerator_at(self, us: Sequence[Fraction]) -> Fraction:
        """Q = |<y| prod_j (1 - i u_j h_j)^2 |s>|^2 for explicit rational u's."""
        den = 1
        for v in us:
            den = den * v.denominator // math.gcd(den, v.denominator)
        U = [int(v * den) for v in us]
        re, im = list(self.re0), list(self.im0)
        for (src, coef), Uj in zip(self._tables, U):
            for _ in range(2):  # (den - i Uj h) twice
                wr = [cr * re[s] - ci * im[s] for s, (cr, ci) in zip(src, coef)]
                wi = [cr * im[s] + ci * re[s] for s, (cr, ci) in zip(src, coef)]
                re = [den * a + Uj * b for a, b in zip(re, wi)]
                im = [den * a - Uj * b for a, b in zip(im, wr)]
        a_re, a_im = re[self.y], im[self.y]
        return Fraction(a_re * a_re + a_im * a_im, den ** (4 * self.M) * 2 ** self.k)

    def numerator(self, t) -> Fraction:
        return self.numerator_at(self.u(t))

    def probability_at(self, us: Sequence[Fraction]) -> Fraction:
        """Exact p for explicit rational u's (what an exact oracle returns)."""
        D = Fraction(1)
        for v in us:
            D *= 1 + v * v
        return self.numerator_at(us) / (D * D)

    def probability(self, t) -> Fraction:
        return self.probability_at(self.u(t))


# ---------------------------------------------------------------------------
# Step 5: decoding
# ---------------------------------------------------------------------------

def _to_field(v, modulus: Optional[int]):
    v = Fraction(v)
    if modulus is None:
        return v
    if v.denominator % modulus == 0:
        raise ZeroDivisionError("denominator divisible by the modulus")
    return v.numerator % modulus * pow(v.denominator, -1, modulus) % modulus


def _solve_any(aug: List[list], n_unknowns: int, modulus: Optional[int]) -> Optional[list]:
    """Some solution of the augmented system (free variables = 0), or None if
    inconsistent. Forward elimination + back substitution over Q (Fractions)
    or F_p."""
    rows = [list(r) for r in aug]
    piv_cols: List[int] = []
    r = 0
    for c in range(n_unknowns):
        pr = next((i for i in range(r, len(rows)) if rows[i][c] != 0), None)
        if pr is None:
            continue
        rows[r], rows[pr] = rows[pr], rows[r]
        if modulus is None:
            inv = Fraction(1) / rows[r][c]  # Fraction(1): never fall back to float
            rows[r][c:] = [v * inv for v in rows[r][c:]]
        else:
            inv = pow(rows[r][c], -1, modulus)
            rows[r][c:] = [v * inv % modulus for v in rows[r][c:]]
        piv = rows[r][c:]
        for i in range(r + 1, len(rows)):
            f = rows[i][c]
            if f != 0:
                if modulus is None:
                    rows[i][c:] = [a - f * b for a, b in zip(rows[i][c:], piv)]
                else:
                    rows[i][c:] = [(a - f * b) % modulus for a, b in zip(rows[i][c:], piv)]
        piv_cols.append(c)
        r += 1
        if r == len(rows):
            break
    if any(rows[i][-1] != 0 for i in range(r, len(rows))):
        return None
    sol = [0] * n_unknowns  # free variables = 0
    for i in range(r - 1, -1, -1):
        c = piv_cols[i]
        val = rows[i][-1] - sum(rows[i][j] * sol[j] for j in piv_cols[i + 1:])
        sol[c] = val % modulus if modulus is not None else val
    return sol


def _poly_eval(coef: Sequence, x, modulus: Optional[int]):
    acc = 0
    for c in reversed(coef):
        acc = acc * x + c
        if modulus is not None:
            acc %= modulus
    return acc


def berlekamp_welch(xs: Sequence, ys: Sequence, degree: int, max_errors: int, modulus: Optional[int] = None):
    """Exact Berlekamp-Welch decoding over Q (Fractions; ``modulus=None``) or F_p.

    Returns the coefficients [c_0, ..., c_degree] of the unique polynomial P of
    degree <= ``degree`` with P(x_i) = y_i for all but at most ``max_errors``
    indices, or None if there is none. Needs len(xs) >= degree + 2 max_errors + 1.
    Method: find E monic of degree e and N of degree <= d + e with
    N(x_i) = y_i E(x_i) for all i (a linear system), then P = N / E."""
    K, d, e = len(xs), degree, max_errors
    if K < d + 2 * e + 1:
        raise ValueError("need at least degree + 2*max_errors + 1 points")
    X = [_to_field(x, modulus) for x in xs]
    Y = [_to_field(y, modulus) for y in ys]
    n_unknowns = (d + e + 1) + e  # N_0..N_{d+e}, E_0..E_{e-1}  (E_e = 1)
    aug = []
    for x, y in zip(X, Y):
        pw = [1]
        for _ in range(d + e):
            pw.append(pw[-1] * x % modulus if modulus else pw[-1] * x)
        row = pw[: d + e + 1] + [(-(y * pw[j])) % modulus if modulus else -(y * pw[j]) for j in range(e)]
        rhs = y * pw[e] % modulus if modulus else y * pw[e]
        aug.append(row + [rhs])
    sol = _solve_any(aug, n_unknowns, modulus)
    if sol is None:
        return None
    num = list(sol[: d + e + 1])
    den = list(sol[d + e + 1:]) + [1]
    # polynomial long division num / den (den monic)
    q = [0] * (len(num) - e)
    for kdeg in range(len(num) - 1, e - 1, -1):
        cq = num[kdeg]
        q[kdeg - e] = cq
        if cq != 0:
            for j in range(e + 1):
                v = num[kdeg - e + j] - cq * den[j]
                num[kdeg - e + j] = v % modulus if modulus else v
    if any(c != 0 for c in num[:e]):
        return None
    coef = (q + [0] * (d + 1))[: d + 1]
    agree = sum(1 for x, y in zip(X, Y) if _poly_eval(coef, x, modulus) == y)
    if agree < K - e:
        return None
    return coef


def exact_decode_at(xs: Sequence, ys: Sequence, degree: int, max_errors: int, x0,
                    prime: int = 2 ** 61 - 1) -> Optional[Fraction]:
    """Berlekamp-Welch decoding over Q, evaluated at x0, done efficiently:
    decode modulo a word-size prime to locate the agreement set G, interpolate
    EXACTLY (Fractions, Newton divided differences) through degree + 1 points of
    G, and verify exactly that the interpolant matches y_i on all of G with
    |G| >= K - max_errors. A verified output is the unique polynomial of degree
    <= ``degree`` agreeing with all but <= max_errors points (two such agree on
    >= K - 2 max_errors >= degree + 1 points), i.e. exactly what Berlekamp-Welch
    over Q returns; returns None otherwise."""
    K, d, e = len(xs), degree, max_errors
    xs = [Fraction(x) for x in xs]
    ys = [Fraction(y) for y in ys]
    coef = berlekamp_welch(xs, ys, d, e, modulus=prime)
    if coef is None:
        return None
    G = [i for i in range(K) if _poly_eval(coef, _to_field(xs[i], prime), prime) == _to_field(ys[i], prime)]
    if len(G) < K - e:
        return None
    S = G[: d + 1]
    X = [xs[i] for i in S]
    c = [ys[i] for i in S]
    for j in range(1, d + 1):  # Newton divided differences
        for i in range(d, j - 1, -1):
            c[i] = (c[i] - c[i - 1]) / (X[i] - X[i - j])

    def ev(z: Fraction) -> Fraction:
        acc = c[d]
        for i in range(d - 1, -1, -1):
            acc = acc * (z - X[i]) + c[i]
        return acc

    if any(ev(xs[i]) != ys[i] for i in G[d + 1:]):
        return None
    return ev(Fraction(x0))


def chebyshev_nodes(K: int, lo: float, hi: float) -> np.ndarray:
    """Chebyshev nodes of the first kind on [lo, hi]."""
    k = np.arange(1, K + 1)
    return (lo + hi) / 2 + (hi - lo) / 2 * np.cos((2 * k - 1) * np.pi / (2 * K))


def chebyshev_extrapolate(nodes, values, x0: float, lo: float, hi: float) -> float:
    """Value at x0 of the degree-(K-1) interpolant of (nodes, values), computed
    in the Chebyshev basis of [lo, hi] (floating point; moderate degrees)."""
    from numpy.polynomial import chebyshev as C

    y = (2 * np.asarray(nodes, dtype=float) - lo - hi) / (hi - lo)
    coef = C.chebfit(y, np.asarray(values, dtype=float), len(nodes) - 1)
    return float(C.chebval((2 * x0 - lo - hi) / (hi - lo), coef))


def chebyshev_growth_bits(d: int, y: float) -> float:
    """log2 |T_d(y)| for |y| >= 1 (= log2 cosh(d arccosh|y|)). By Chebyshev's
    extremal property, a degree-d polynomial bounded by 1 on [-1, 1] is bounded
    by |T_d(y)| at y."""
    a = d * math.acosh(abs(y))
    return (a + math.log1p(math.exp(-2 * a)) - math.log(2)) / math.log(2)


def lebesgue_constant_bound(d: int) -> float:
    """Lebesgue constant of the d+1 Chebyshev nodes: <= (2/pi) ln(d+1) + 1."""
    return 2 / math.pi * math.log(d + 1) + 1


# ---------------------------------------------------------------------------
# Parameters of Theorem W2A and Corollary W2A-R
# ---------------------------------------------------------------------------


def exact_reduction_parameters(M: int, beta: float, eta: float = 2.0 ** -40) -> Dict[str, float]:
    """Parameters of Theorem W2A for an oracle that is exactly right on a
    3/4 + 1/beta fraction of C_B: Delta = 1/(2 sqrt2 beta M), K = 8 beta d points,
    e = floor((K - d - 1)/2) correctable errors, per-trial success
    >= 1/2 + 1/beta (Markov), and the number of trials for majority error <= eta."""
    d = 4 * M
    K = int(math.ceil(8 * beta * d))
    e = (K - d - 1) // 2
    Delta = 1.0 / (2 * math.sqrt(2) * beta * M)
    per_point = (0.25 - 1.0 / beta) + M * Delta / math.sqrt(2)  # = simple_path_tv_bound(M, 1 - Delta)
    fail = K * per_point / (e + 1)
    return {
        "degree": d, "points": K, "max_errors": e, "Delta": Delta,
        "per_point_error": per_point, "trial_failure_bound": fail,
        "trial_success_bound": 1 - fail,
        "trials": int(math.ceil(beta ** 2 * math.log(1 / eta) / 2)),
    }


def robust_reduction_parameters(M: int) -> Dict[str, float]:
    """Parameters of Corollary W2A-R: K = d + 1 Chebyshev nodes on [1 - Delta', 1]
    with Delta' = 1/(8 sqrt2 K M); oracle fraction 1 - 1/(8K); Cauchy tail cut
    T = 32 M / pi; per-trial failure <= 3/16 + 1/16. Output: log2 of the factor
    by which an additive oracle error is amplified at t = 0,
    Lambda_d * (1 + T^2)^{2M} * |T_d(2/Delta' - 1)|."""
    d = 4 * M
    K = d + 1
    Delta = 1.0 / (8 * math.sqrt(2) * K * M)
    T = 32 * M / math.pi
    lam = lebesgue_constant_bound(d)
    growth = chebyshev_growth_bits(d, 2 / Delta - 1)
    den_bits = 2 * M * math.log2(1 + T * T)
    return {
        "degree": d, "points": K, "Delta": Delta, "cauchy_cut": T,
        "oracle_fraction": 1 - 1 / (8 * K),
        "trial_failure_bound": K * (1 / (8 * K) + M * Delta / math.sqrt(2)) + 2 * M / (math.pi * T),
        "lebesgue_bits": math.log2(lam), "denominator_bits": den_bits, "growth_bits": growth,
        "amplification_bits": math.log2(lam) + den_bits + growth,
    }


# ---------------------------------------------------------------------------
# Step 2: embedding a worst-case circuit
# ---------------------------------------------------------------------------


def embed_worst_case(circuit, target_gates: Sequence[tuple], stabilizer: Optional[StabilizerStateDescription],
                     mask: int, n_layers: Optional[int] = None) -> np.ndarray:
    """Angles theta* (shape (L, m)) with X^mask U(theta*) |s> = e^{i phi} V |0^n>,
    obtained by compiling X^mask V C_s^dagger on the certified instance
    ``circuit`` (a RandomKLocalFermionHamiltonian that passes the certificate).
    Pads with zero layers up to ``n_layers`` (raises if more are needed)."""
    n = circuit.n_qubits
    gates: List[tuple] = []
    if stabilizer is not None:
        gates += invert_gates(stabilizer_preparation_circuit(stabilizer))
    gates += list(target_gates)
    gates += [("x", q) for q in range(n) if (mask >> (n - 1 - q)) & 1]
    angles = circuit.layered_angles(circuit.compile_gates(gates))
    if n_layers is not None:
        if angles.shape[0] > n_layers:
            raise ValueError(f"embedding needs {angles.shape[0]} layers > n_layers = {n_layers}")
        angles = np.vstack([angles, np.zeros((n_layers - angles.shape[0], angles.shape[1]))])
    return angles


# ---------------------------------------------------------------------------
# The full step 5 on exact data, with a corrupted oracle
# ---------------------------------------------------------------------------


class CorruptedExactOracle:
    """An average-case oracle for the exact demonstration: returns the exact
    p_C(0^n) except on a fixed pseudo-random set of instances of density
    ``error_rate`` (decided by a hash of the instance), where it returns an
    unrelated rational number."""

    def __init__(self, path: ExactRotationPath, error_rate: float, seed: int = 0):
        self.path = path
        self.error_rate = float(error_rate)
        self.seed = int(seed)
        self.queries = 0
        self.corrupted = 0

    def __call__(self, us: Sequence[Fraction]) -> Fraction:
        self.queries += 1
        h = hashlib.sha256((str(self.seed) + "|" + ",".join(map(str, us))).encode()).digest()
        if int.from_bytes(h[:8], "big") / 2.0 ** 64 < self.error_rate:
            self.corrupted += 1
            return Fraction(int.from_bytes(h[8:12], "big"), 2 ** 32)  # garbage in [0, 1)
        return self.path.probability_at(us)


def recover_probability_exact(
    path: ExactRotationPath,
    oracle: Callable[[Sequence[Fraction]], Fraction],
    n_points: int,
    max_errors: int,
    delta: Fraction = Fraction(1, 2),
) -> Optional[Fraction]:
    """Step 5 of the reduction on exact data: query the oracle at the C_B
    instances u(t_i), t_i = 1 - delta * i / (n_points - 1), form
    Q_i = p_i D(t_i)^2, decode the degree-4M polynomial exactly
    (``exact_decode_at``) and return p(0) = Q(0) / D(0)^2 as an exact Fraction
    (None if decoding fails, e.g. more than ``max_errors`` wrong answers).
    The u-vector u(t_i) is the instance's description in Cayley coordinates
    (theta_j = 2 arctan u_j)."""
    delta = Fraction(delta)
    ts = [1 - delta * Fraction(i, n_points - 1) for i in range(n_points)]
    Qs = []
    for t in ts:
        us = path.u(t)
        D = Fraction(1)
        for v in us:
            D *= 1 + v * v
        Qs.append(Fraction(oracle(us)) * D * D)
    Q0 = exact_decode_at(ts, Qs, path.degree, max_errors, 0)
    if Q0 is None:
        return None
    D0 = path.denominator(0)
    return Q0 / (D0 * D0)


__all__ = [
    "reduce_angle",
    "cayley_parameter",
    "angle_from_cayley",
    "cauchy_kl",
    "cauchy_tv_numeric",
    "path_tv_bound",
    "simple_path_tv_bound",
    "RotationPath",
    "ExactRotationPath",
    "exact_input_amplitudes",
    "berlekamp_welch",
    "exact_decode_at",
    "chebyshev_nodes",
    "chebyshev_extrapolate",
    "chebyshev_growth_bits",
    "lebesgue_constant_bound",
    "exact_reduction_parameters",
    "robust_reduction_parameters",
    "embed_worst_case",
    "CorruptedExactOracle",
    "recover_probability_exact",
]
