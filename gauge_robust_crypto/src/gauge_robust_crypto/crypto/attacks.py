"""
Classical attack baselines against the certified sampling family C_B
(paper, Section 8). C1 denotes the k-circuit XHOG puzzle (paper, Construction 7.3).

An attack is a classical algorithm that, given the public description of an
instance C = (s, theta, a), outputs a string z from some distribution q_C. Its
XHOG score is E_{z ~ q_C}[2^n p_C(z)] = 2^n sum_z q_C(z) p_C(z): the honest
quantum sampler scores about 2, uniform guessing exactly 1, and Construction C1
needs an average of at least b = 3/2. For an attack that prepares a pure state
psi' approximating the true output state psi, the relevant quantity is the
fidelity F = |<psi'|psi>|^2. There are two ways of using psi':

* SAMPLING from |psi'|^2 scores about 1 + F for Haar-like outputs;
* POST-SELECTION -- outputting the heaviest of K candidate strings under
  |psi'|^2 -- scores about 1 + F (H_K - 1) (white-noise model, H_K the K-th
  harmonic number). With K = 2^n, H_K ~ n ln 2 + gamma, so an exact simulator
  scores ~ n ln 2 + gamma, and winning C1 needs only F ~ 0.5 / (n ln 2 + gamma - 1)
  instead of F ~ 1/2 (``post_selection_score``, ``predicted_post_selection_score``).

The best linear XQUATH estimator built from psi' improves the mean squared
error by about F^2 Var(p_C(0^n)) ~ F^2 2^{-2n}; falsifying XQUATH therefore
needs F >~ 2^{-n/2}.

The attacks are EMULATED with statevectors at small n, to measure their exact
scores. Their classical costs are given by the cost models below. The
analytic decay laws (``predicted_*``) are checked against the emulations and
then used for the large-n cost table (``attack_cost_table``).

Attack families:

* Clifford rounding / near-Clifford. Round every angle to the nearest
  multiple of pi/4 (a Clifford rotation) except the gates kept exact. The
  kept part is simulated by the sum-over-Cliffords method, whose runtime is
  prod_j xi(R(phi_j)) with xi(R(phi)) = (cos(phi/2) + tan(pi/8) sin(phi/2))^2
  (Bravyi, Browne, Calpin, Campbell, Gosset and Howard, Quantum 3, 181 (2019):
  Fig. 1, and Prop. 1 for multiplicativity). Fidelity law:
  F ~ prod_{rounded j} cos^2(delta_j), where delta_j is the rounding offset.
* Pauli-path (sine-degree) truncation. Expand exp(-i theta P) = cos theta - i sin theta P
  and keep only the paths with at most w sine factors. Cost: sum_{k<=w} C(M, k) paths.
  Fidelity law: F ~ Pr[sum_j Bernoulli(sin^2 theta_j) <= w].
* Gate omission / patching (Gao et al., PRX Quantum 5, 010334 (2024), for 1D/2D
  circuits). Drop every rotation whose Pauli support crosses a qubit cut, then
  either simulate the rest exactly (omission) or sample from the product of
  the two patch marginals (patching). Fidelity law:
  F ~ prod_{omitted j} cos^2(theta_j), about 2^{-#omitted}.
* Low-degree (Fourier) samplers: Proposition 8.1 of the paper gives E[score] <= 1 + |S|/sqrt(2^n + 1)
  for every sampler whose OUTPUT DISTRIBUTION has Fourier support in a fixed
  family S of sets (``low_degree_spoofing_bound``), and 1 + |S|/sqrt(2^n + 1)
  + eta (6 2^n)^{1/3} for one within l1 distance eta of such a function
  (``robust_low_degree_bound``). It does NOT cover samplers that merely use
  few-body correlators and then post-process them, which have full Fourier
  support: the sign sampler (z_i = 1 iff <Z_i> < 0, ``sign_string``) and the
  argmax of the degree-<=k truncation (``truncation_argmax``) beat the bound at
  small n. ``optimal_low_degree_score`` solves the LP over all distributions
  with Fourier support on sets of size <= k.
* Exact simulation: statevector, Theta(M 2^n) time and 2^{n+4} bytes of memory;
  with post-selection it scores ~ n ln 2 + gamma per circuit, so it needs to
  break only a fraction (b - 1)/(n ln 2 + gamma - 1) of the k circuits of C1
  (``post_selection_fraction``, ``attack_cost_table``).
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from ..core.pauli_fast import FastPauli, apply_rotation_sequence
from ..core.stabilizer import stabilizer_statevector
from .puzzles import CertifiedSamplingFamily, SamplingInstance, XHOGPuzzle

CLIFFORD_STEP = np.pi / 4  # exp(-i k pi/4 P) is Clifford
GAUSSIAN_STEP = np.pi / 2  # exp(-i k pi/2 gamma_S) = (-i)^k gamma_S^k is fermionic Gaussian (|S| = 3, 4)
EULER_GAMMA = 0.5772156649015329

# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------


def xeb_score(p: np.ndarray, q: np.ndarray) -> float:
    """XHOG score of a sampler with output distribution q on an instance with
    output distribution p: E_{z~q}[2^n p(z)] (exact, no sampling noise)."""
    p = np.asarray(p, dtype=float)
    return float(p.size * np.dot(np.asarray(q, dtype=float), p))


def state_fidelity(psi: np.ndarray, phi: np.ndarray) -> float:
    """|<psi|phi>|^2 / (|psi|^2 |phi|^2)."""
    num = abs(np.vdot(psi, phi)) ** 2
    return float(num / (np.vdot(psi, psi).real * np.vdot(phi, phi).real))


def _distribution(psi: np.ndarray) -> np.ndarray:
    p = np.abs(psi) ** 2
    return p / p.sum()


def post_selection_score(p: np.ndarray, q: np.ndarray) -> float:
    """Score 2^n p(x*) of the attacker that outputs x* = argmax_x q(x), the
    heaviest string under its own approximation q (deterministic
    post-selection over all K = 2^n candidates)."""
    p = np.asarray(p, dtype=float)
    return float(p.size * p[int(np.argmax(np.asarray(q, dtype=float)))])


def harmonic_number(K: int) -> float:
    """H_K = sum_{j<=K} 1/j (exact sum up to 10^6, asymptotic expansion beyond)."""
    if K <= 10 ** 6:
        return float(np.sum(1.0 / np.arange(1, K + 1)))
    return math.log(K) + EULER_GAMMA + 1.0 / (2 * K) - 1.0 / (12 * K * K)


def predicted_post_selection_score(F: float, K: int) -> float:
    """1 + F (H_K - 1): the expected score of outputting the heaviest of K
    candidates under |psi'|^2, when psi' = sqrt(F) psi + sqrt(1 - F) psi_perp
    with Porter-Thomas amplitudes (white-noise model; E[2^n p | 2^n q = y] =
    1 - F + F y and E[max of K Exp(1)] = H_K). F = 1, K = 2^n: the exact
    simulator's score H_{2^n} ~ n ln 2 + gamma."""
    return 1.0 + F * (harmonic_number(K) - 1.0)


def post_selection_fraction(n: int, b: float = 1.5) -> float:
    """Fraction f of the k circuits of Construction C1 an exact simulator must
    break when it outputs argmax_x p_C(x) on those and uniform guesses on the
    rest: 1 + f (n ln 2 + gamma - 1) = b."""
    return (b - 1.0) / (n * math.log(2.0) + EULER_GAMMA - 1.0)


def _input_state(family: CertifiedSamplingFamily, inst: SamplingInstance) -> np.ndarray:
    return family.input_state(inst)


def _flat(family: CertifiedSamplingFamily, inst: SamplingInstance) -> Tuple[List[FastPauli], np.ndarray]:
    angles = np.asarray(inst.angles, dtype=float).reshape(-1, family.m)
    return list(family.paulis) * angles.shape[0], angles.reshape(-1)


def _with_angles(inst: SamplingInstance, flat_angles: np.ndarray, m: int) -> SamplingInstance:
    return SamplingInstance(inst.stabilizer, np.asarray(flat_angles, dtype=float).reshape(-1, m), inst.mask)


# ---------------------------------------------------------------------------
# Clifford rounding / near-Clifford simulation
# ---------------------------------------------------------------------------


def rounding_offsets(angles, step: float = CLIFFORD_STEP) -> np.ndarray:
    """delta_j = theta_j - (nearest multiple of ``step``), in [-step/2, step/2].
    step = pi/4: nearest Clifford rotation; step = pi/2: nearest fermionic
    Gaussian one (for the degree-3/4 Majorana generators of C_B, a rotation is
    Gaussian only at multiples of pi/2, where it is proportional to I or gamma_S)."""
    a = np.asarray(angles, dtype=float)
    return a - np.round(a / step) * step


def rotation_extent(theta) -> np.ndarray:
    """Stabilizer extent of the magic state of exp(-i theta P). The gate is
    Clifford-equivalent to R(2 theta) = diag(1, e^{2 i theta}), and
    xi(R(phi)) = (cos(phi/2) + tan(pi/8) sin(phi/2))^2 for phi = 2 theta mod pi/2
    (BBCCGH19, Fig. 1; checked against a direct l1 minimisation in the tests)."""
    phi = np.mod(2 * np.asarray(theta, dtype=float), np.pi / 2)
    return (np.cos(phi / 2) + np.tan(np.pi / 8) * np.sin(phi / 2)) ** 2


def near_clifford_keep_mask(angles, keep: int, step: float = CLIFFORD_STEP) -> np.ndarray:
    """Boolean mask of the ``keep`` gates with the largest rounding offsets
    |delta_j| (the ones whose rounding would cost the most fidelity)."""
    d = np.abs(rounding_offsets(angles, step))
    mask = np.zeros(d.shape, dtype=bool)
    if keep > 0:
        mask[np.argsort(-d, kind="stable")[:keep]] = True
    return mask


def near_clifford_angles(angles, keep_mask: np.ndarray, step: float = CLIFFORD_STEP) -> np.ndarray:
    """Angles with every gate outside ``keep_mask`` rounded to {k * step}."""
    a = np.asarray(angles, dtype=float)
    return np.where(keep_mask, a, a - rounding_offsets(a, step))


def predicted_rounding_log2_fidelity(angles, keep_mask: Optional[np.ndarray] = None,
                                     step: float = CLIFFORD_STEP) -> float:
    """log2 of prod_{rounded} cos^2(delta_j) (the per-gate fidelity law)."""
    d = rounding_offsets(angles, step)
    if keep_mask is not None:
        d = d[~keep_mask]
    return float(np.sum(np.log2(np.cos(d) ** 2)))


def near_clifford_cost_bits(angles, keep_mask: np.ndarray) -> float:
    """log2 of the sum-over-Cliffords cost prod_{kept} xi(theta_j) (poly factors omitted)."""
    a = np.asarray(angles, dtype=float)[keep_mask]
    return float(np.sum(np.log2(rotation_extent(a))))


def gaussian_two_term_cost_bits(angles) -> float:
    """log2 prod_j (|cos theta_j| + |sin theta_j|)^2 = sum_j log2(1 + |sin 2 theta_j|):
    the l1 cost of the natural two-term Gaussian decomposition
    exp(-i theta gamma_S) = cos(theta) I - i sin(theta) gamma_S used by
    sum-over-Gaussians simulators. It is an upper bound on the Gaussian extent
    of each gate; the stabilizer input adds its own (large) Gaussian extent."""
    a = np.asarray(angles, dtype=float)
    a = a[a != 0.0]
    return float(np.sum(np.log2(1.0 + np.abs(np.sin(2 * a)))))


def near_clifford_cost_to_fidelity(angles, target_fidelity: float = 0.5) -> Dict[str, float]:
    """Cheapest near-Clifford attack reaching F >= target (greedy, which is
    optimal to first order): round the gates with the smallest |delta| while
    prod cos^2(delta) >= target, and simulate the rest exactly. Returns the
    number of rounded and kept gates and log2 of the kept part's cost."""
    a = np.asarray(angles, dtype=float).reshape(-1)
    d = np.abs(rounding_offsets(a))
    order = np.argsort(d, kind="stable")
    loss = np.cumsum(-np.log2(np.cos(d[order]) ** 2))
    budget = -math.log2(target_fidelity)
    r = int(np.searchsorted(loss, budget, side="right"))
    keep = np.ones(a.shape, dtype=bool)
    keep[order[:r]] = False
    return {"rounded": r, "kept": int(keep.sum()), "cost_bits": near_clifford_cost_bits(a, keep),
            "log2_fidelity": predicted_rounding_log2_fidelity(a, keep)}


# ---------------------------------------------------------------------------
# Pauli-path truncation by sine degree
# ---------------------------------------------------------------------------


def path_truncated_state(paulis: Sequence[FastPauli], angles, psi0: np.ndarray, max_sine: int) -> np.ndarray:
    """Sum of all Pauli paths with at most ``max_sine`` sine factors through
    prod_j (cos theta_j - i sin theta_j P_j), applied to psi0 (unnormalised).
    Dynamic programme over the number of sine factors used so far."""
    idx = np.arange(np.asarray(psi0).shape[0], dtype=np.int64)
    comps = [np.asarray(psi0, dtype=complex)] + [np.zeros_like(psi0, dtype=complex) for _ in range(max_sine)]
    for P, th in zip(paulis, np.asarray(angles, dtype=float)):
        if th == 0.0:
            continue
        c, s = math.cos(th), math.sin(th)
        new = [c * comps[0]]
        for k in range(1, max_sine + 1):
            new.append(c * comps[k] - 1j * s * P.apply(comps[k - 1], idx))
        comps = new
    return np.sum(comps, axis=0)


def predicted_path_fidelity(angles, max_sine: int) -> float:
    """Pr[K <= w] for K = sum_j Bernoulli(sin^2 theta_j) (Poisson binomial):
    the squared weight of the kept paths when the path components are
    orthogonal, as they are on average for scrambled outputs."""
    probs = np.sin(np.asarray(angles, dtype=float)) ** 2
    probs = probs[probs > 0]
    dist = np.zeros(max_sine + 1)  # dist[k] = Pr[K = k] for k <= w (mass above w is dropped)
    dist[0] = 1.0
    for pj in probs:
        dist = (1 - pj) * dist + pj * np.concatenate(([0.0], dist[:-1]))
    return float(dist.sum())


def path_count_bits(M: int, w: int) -> float:
    """log2 sum_{k<=w} C(M, k) (number of kept paths)."""
    ks = np.arange(0, min(w, M) + 1)
    logs = np.array([math.lgamma(M + 1) - math.lgamma(k + 1) - math.lgamma(M - k + 1) for k in ks]) / math.log(2)
    top = logs.max()
    return float(top + math.log2(np.sum(2.0 ** (logs - top))))


# ---------------------------------------------------------------------------
# Gate omission / patching
# ---------------------------------------------------------------------------


def cut_masks(paulis: Sequence[FastPauli], n: int, cut: int) -> Tuple[np.ndarray, np.ndarray]:
    """(in_A, in_B): generators supported inside qubits [0, cut) / [cut, n)
    (qubit q is bit n-1-q of the support mask x|z)."""
    mask_b = (1 << (n - cut)) - 1
    mask_a = ((1 << n) - 1) ^ mask_b
    sup = [P.x | P.z for P in paulis]
    in_a = np.array([(s & mask_b) == 0 for s in sup])
    in_b = np.array([(s & mask_a) == 0 for s in sup])
    return in_a, in_b


def jw_kept_fraction(n: int, cut: int) -> float:
    """Fraction of Family-B generators (all degree-3 and degree-4 Majorana
    monomials, Jordan-Wigner) supported on one side of the cut. In JW a
    degree-4 monomial on modes j1<j2<j3<j4 has support [j1,j2] u [j3,j4], and a
    degree-3 monomial has support [0,j1] u [j2,j3] (its Z-prefix reaches qubit 0),
    so the count is C(cut,3) + C(cut,4) + C(n-cut,4)."""
    c = cut
    return (math.comb(c, 3) + math.comb(c, 4) + math.comb(n - c, 4)) / (math.comb(n, 3) + math.comb(n, 4))


def predicted_omission_log2_fidelity(angles, omitted: np.ndarray) -> float:
    """log2 prod_{omitted} cos^2(theta_j)."""
    a = np.asarray(angles, dtype=float)[omitted]
    return float(np.sum(np.log2(np.maximum(np.cos(a) ** 2, 1e-300))))


def patch_product(p: np.ndarray, n: int, cut: int) -> np.ndarray:
    """Product of the marginals of p on qubits [0, cut) and [cut, n)."""
    P = np.asarray(p, dtype=float).reshape(2 ** cut, 2 ** (n - cut))
    return np.outer(P.sum(axis=1), P.sum(axis=0)).reshape(-1)


def marginal_product(p: np.ndarray, n: int) -> np.ndarray:
    """Product of the n exact single-qubit marginals of p."""
    T = np.asarray(p, dtype=float).reshape((2,) * n)
    q = np.ones(1)
    for ax in range(n):
        m = T.sum(axis=tuple(i for i in range(n) if i != ax))
        q = np.kron(q, m)
    return q


# ---------------------------------------------------------------------------
# Fixed low-degree Fourier support (paper, Proposition 8.1) and exact-simulation cost
# ---------------------------------------------------------------------------


def walsh_hadamard(v: np.ndarray) -> np.ndarray:
    """Unnormalised Walsh-Hadamard transform: out[S] = sum_x v[x] (-1)^{popcount(S & x)}."""
    v = np.array(v, dtype=float)
    N, h = v.size, 1
    while h < N:
        v = v.reshape(-1, 2 * h)
        a, b = v[:, :h].copy(), v[:, h:].copy()
        v[:, :h], v[:, h:] = a + b, a - b
        v = v.reshape(-1)
        h *= 2
    return v


def fourier_coefficients(p: np.ndarray) -> np.ndarray:
    """p_hat(S) = E_{x~p}[(-1)^{S.x}] = <Z_S> for every S (bitmask indexing as for x).
    XHOG identity: 2^n sum_x q(x) p(x) = sum_S q_hat(S) p_hat(S)."""
    return walsh_hadamard(p)


def _degrees(n: int) -> np.ndarray:
    return np.array([bin(S).count("1") for S in range(2 ** n)])


def degree_truncation(p: np.ndarray, n: int, k: int) -> np.ndarray:
    """g = sum_{|S| <= k} p_hat(S) chi_S / 2^n: the degree-<=k Fourier truncation
    of p (sums to 1, but may be negative)."""
    coef = fourier_coefficients(p)
    coef[_degrees(n) > k] = 0.0
    return walsh_hadamard(coef) / 2 ** n


def low_degree_sampler(p: np.ndarray, n: int, k: int) -> np.ndarray:
    """A degree-<=k spoofer: q = u + lam (g - u), where g is the degree-<=k
    Fourier truncation of p (exact coefficients, i.e. an all-powerful oracle
    for k-body correlations) and lam <= 1 is the largest value keeping q >= 0.
    q has Fourier support on sets of size <= k, so Proposition 8.1 applies.
    (Not the best such sampler: see ``optimal_low_degree_score``.)"""
    N = 2 ** n
    g = degree_truncation(p, n, k)
    u = 1.0 / N
    neg = g < 0
    lam = min(1.0, float(np.min(u / (u - g[neg])))) if np.any(neg) else 1.0
    return u + lam * (g - u)


def optimal_low_degree_score(p: np.ndarray, n: int, k: int) -> float:
    """max E_{z~q}[2^n p(z)] over ALL distributions q with Fourier support on
    sets of size <= k: the linear programme
        max 1 + sum_{1<=|S|<=k} c_S p_hat(S)  s.t.  1 + sum_S c_S chi_S(x) >= 0 for all x,
    with q(x) = 2^{-n}(1 + sum_S c_S chi_S(x)) (scipy HiGHS). This is the
    exact optimum Proposition 8.1 bounds in expectation."""
    from scipy.optimize import linprog

    N = 2 ** n
    deg = _degrees(n)
    sets = np.flatnonzero((deg >= 1) & (deg <= k))
    ph = fourier_coefficients(p)[sets]
    chi = 1.0 - 2.0 * (deg[np.arange(N)[:, None] & sets[None, :]] & 1)  # chi[x, S] = (-1)^{|x & S|}
    res = linprog(-ph, A_ub=-chi, b_ub=np.ones(N), bounds=[(-1.0, 1.0)] * sets.size, method="highs")
    if not res.success:
        raise RuntimeError(f"LP failed: {res.message}")
    return float(1.0 - res.fun)


def sign_string(p: np.ndarray, n: int) -> int:
    """The sign sampler: output z with z_q = 1 iff <Z_q> < 0. It uses only the n
    one-body correlators but has FULL Fourier support (a point mass), so
    Proposition 8.1 does not apply; it beats the singleton bound at small n
    through the third moment E[p_hat(S) p_hat(T) p_hat(S xor T)] = 2/((2^n+1)(2^n+2))."""
    ph = fourier_coefficients(p)
    return int(sum(1 << (n - 1 - q) for q in range(n) if ph[1 << (n - 1 - q)] < 0))


def truncation_argmax(p: np.ndarray, n: int, k: int) -> int:
    """argmax_x of the degree-<=k truncation g (post-selection on exact
    k-body correlators; full Fourier support, outside Proposition 8.1)."""
    return int(np.argmax(degree_truncation(p, n, k)))


def low_degree_spoofing_bound(n: int, k: int) -> float:
    """Proposition 8.1: E[score] - 1 <= |S| / sqrt(2^n + 1) for every sampler whose
    output distribution has Fourier support in a fixed family S; here S = all
    nonempty sets of size <= k."""
    size = sum(math.comb(n, j) for j in range(1, k + 1))
    return size / math.sqrt(2.0 ** n + 1)


def robust_low_degree_bound(n: int, k: int, eta: float) -> float:
    """Corollary 8.2 of the paper: if ||q_C - g_C||_1 <= eta for some g_C with Fourier support
    in S u {emptyset} and |g_hat| <= 1 (S = sets of size <= k), then
    E[score] <= 1 + |S|/sqrt(2^n + 1) + eta (6 2^n)^{1/3}, using
    E[2^n max_x p] <= (E sum_x (2^n p(x))^3)^{1/3} < (6 2^n)^{1/3} (exact third
    moment of the stabilizer-input family, paper, Proposition 5.3)."""
    return 1.0 + low_degree_spoofing_bound(n, k) + eta * (6.0 * 2.0 ** n) ** (1.0 / 3.0)


def family_b_size(n: int, L: int = 1) -> int:
    """M = L (C(n,3) + C(n,4)) rotations."""
    return L * (math.comb(n, 3) + math.comb(n, 4))


def jw_mean_weight(n: int) -> float:
    """Mean JW Pauli weight of a Family-B generator (order statistics of a
    uniform k-subset of {0..n-1}: E[j_1] + 1 = E[j_{i+1} - j_i] = (n+1)/(k+1)).
    Degree 4: support [j1, j2] u [j3, j4]; degree 3: [0, j1] u [j2, j3]."""
    w4 = 2 * ((n + 1) / 5 + 1)
    w3 = (n + 1) / 4 + (n + 1) / 4 + 1  # E[j1 + 1] + E[j3 - j2 + 1]
    c3, c4 = math.comb(n, 3), math.comb(n, 4)
    return (c3 * w3 + c4 * w4) / (c3 + c4)


def encoding_mean_weight(n: int, encoding: str, samples: int = 4000, rng: Optional[np.random.Generator] = None) -> float:
    """Mean Pauli weight of random Family-B monomials (degree 3 w.p. C(n,3)/(C(n,3)+C(n,4)),
    random flavours) under a given encoding, by sampling."""
    from ..core.encodings import EncodingType, get_encoding

    rng = np.random.default_rng(0) if rng is None else rng
    enc = get_encoding(EncodingType(encoding), n)
    xs = np.zeros((2 * n, n), dtype=np.uint8)
    zs = np.zeros((2 * n, n), dtype=np.uint8)
    for mode in range(n):
        for t in (0, 1):
            P = enc.majorana_to_pauli(mode, t)
            xs[2 * mode + t], zs[2 * mode + t] = P.x, P.z
    c3, c4 = math.comb(n, 3), math.comb(n, 4)
    tot = 0
    for _ in range(samples):
        k = 3 if rng.random() < c3 / (c3 + c4) else 4
        modes = rng.choice(n, k, replace=False)
        idx = 2 * modes + rng.integers(0, 2, k)
        x = np.bitwise_xor.reduce(xs[idx], axis=0)
        z = np.bitwise_xor.reduce(zs[idx], axis=0)
        tot += int(np.count_nonzero(x | z))
    return tot / samples


def attack_cost_table(n: int, L: int = 1, rng: Optional[np.random.Generator] = None,
                      target_fidelity: float = 0.5, encodings: Sequence[str] = ("ternary_tree",),
                      b: float = 1.5, lambdas: Sequence[int] = (64, 128)) -> Dict[str, float]:
    """Analytic attack costs for continuous-angle C_B at size (n, L), from i.i.d.
    uniform angles alone (no simulation):
    * exact statevector: log2 operations ~ n + log2 M + 3; log2 bytes = n + 4;
    * exact simulation against Construction C1 at security parameter lambda
      (k = XHOGPuzzle.required_k(n, b, lambda) circuits): a SAMPLING simulator must
      break half of them (log2 ops + log2(k/2)); a POST-SELECTING one outputs
      argmax p_C on a fraction f = (b-1)/(n ln 2 + gamma - 1) of them
      (log2 ops + log2 ceil(f k)) -- the cheapest known attack;
    * near-Clifford (sum over Cliffords) reaching F = target (sampling attacker),
      F = f (post-selecting attacker; attacker-optimistic, ignores the cost of
      locating the heaviest string) and F = 2^{-n/2} (the fidelity at which an
      efficient attack would start to falsify XQUATH); also for the q = 4 angle
      grid (half the gates T-like, half exactly Clifford). These count
      stabilizer terms; each term costs about M n^2 further operations
      (``near_clifford_per_term_log2_ops``) and norm estimation a further delta^{-2};
    * near-Gaussian: l1 cost of the natural two-term Gaussian decomposition;
    * sine-degree path truncation reaching F = target (w = median of the Poisson binomial);
    * gate omission at the balanced cut: log2 of the expected fidelity, -#omitted;
    * honest two-qubit gate count per layer, 2(w - 1) CNOTs per weight-w rotation (JW and others)."""
    rng = np.random.default_rng(0) if rng is None else rng
    M = family_b_size(n, L)
    angles = rng.uniform(0.0, 2 * np.pi, M)
    nc = near_clifford_cost_to_fidelity(angles, target_fidelity)
    probs = np.sin(angles) ** 2
    mean, var = probs.sum(), (probs * (1 - probs)).sum()
    w = int(math.ceil(mean + math.sqrt(var) * _norm_ppf(target_fidelity)))
    cut = n // 2
    kept = jw_kept_fraction(n, cut)
    row = {
        "n": n, "L": L, "M": M,
        "statevector_log2_ops": n + math.log2(M) + 3, "statevector_log2_bytes": n + 4,
        "near_clifford_log2_cost": nc["cost_bits"], "near_clifford_rounded": nc["rounded"],
        "near_clifford_log2_cost_xquath": near_clifford_cost_to_fidelity(angles, 2.0 ** (-n / 2))["cost_bits"],
        "near_clifford_log2_cost_q4": near_clifford_cost_to_fidelity(
            2 * np.pi * rng.integers(0, 16, M) / 16, target_fidelity)["cost_bits"],
        "gaussian_two_term_log2_cost": gaussian_two_term_cost_bits(angles),
        "path_truncation_w": w, "path_truncation_log2_cost": path_count_bits(M, w),
        "omission_kept_fraction": kept, "omission_log2_fidelity": -(1 - kept) * M,
        "honest_2q_gates_jw": M * 2 * (jw_mean_weight(n) - 1),
    }
    for enc in encodings:
        row[f"honest_2q_gates_{enc}"] = M * 2 * (encoding_mean_weight(n, enc, rng=rng) - 1)
    # post-selection and per-term costs; no further rng use
    f = post_selection_fraction(n, b)
    row["exact_argmax_score"] = n * math.log(2.0) + EULER_GAMMA
    row["post_selection_fraction"] = f
    for lam in lambdas:
        k = XHOGPuzzle.required_k(n, b, lam)
        row[f"k_lambda{lam}"] = k
        row[f"exact_sampling_log2_ops_lambda{lam}"] = row["statevector_log2_ops"] + math.log2(k / 2)
        row[f"exact_argmax_log2_ops_lambda{lam}"] = row["statevector_log2_ops"] + math.log2(max(1, math.ceil(f * k)))
    row["near_clifford_log2_cost_post"] = near_clifford_cost_to_fidelity(angles, f)["cost_bits"]
    row["near_clifford_per_term_log2_ops"] = math.log2(M) + 2 * math.log2(n)
    return row


def early_fixing_saving_bits(mode_sets: Sequence[Sequence[int]], n: int) -> float:
    """log2 of the factor by which an exact simulation of ONE layer gets cheaper if
    output bits are fixed as soon as they are decided. ``mode_sets`` lists the modes
    of each generator in order of application.

    In the occupation basis a generator on S flips the bits in S. Before rotation j,
    the parities orthogonal (over F_2) to the sets j, j+1, ... are already final, so
    2^r amplitudes suffice, r being the rank of the remaining sets."""
    basis: Dict[int, int] = {}
    weight = 0.0
    M = len(mode_sets)
    for done, S in enumerate(reversed(mode_sets)):
        if len(basis) == n:
            return float(math.log2(M) - math.log2(weight + (M - done)))
        v = sum(1 << q for q in S)
        while v:
            lead = v.bit_length()
            if lead not in basis:
                basis[lead] = v
                break
            v ^= basis[lead]
        weight += 2.0 ** (len(basis) - n)
    return float(math.log2(M) - math.log2(weight))


def _norm_ppf(p: float) -> float:
    from scipy.stats import norm

    return float(norm.ppf(p))


# ---------------------------------------------------------------------------
# Heisenberg-picture surrogates: Majorana / Pauli propagation (paper, Remark 8.3)
# ---------------------------------------------------------------------------


def majorana_length_table(family: CertifiedSamplingFamily) -> np.ndarray:
    """length[x * 2^n + z] = |T| for the Majorana monomial gamma_T (T a subset of
    the 2n Majorana operators of the family's encoding) that is proportional to
    the Pauli X^x Z^z (bit convention of FastPauli). The map T -> Pauli is a
    bijection onto all 4^n Pauli strings (checked)."""
    n = family.n
    enc = family.circuit.encoding
    xs, zs = [], []
    for mode in range(n):
        for t in (0, 1):
            P = enc.majorana_to_pauli(mode, t)
            xs.append(sum(int(P.x[q]) << (n - 1 - q) for q in range(n)))
            zs.append(sum(int(P.z[q]) << (n - 1 - q) for q in range(n)))
    X = np.zeros(1, dtype=np.int64)
    Z = np.zeros(1, dtype=np.int64)
    Lg = np.zeros(1, dtype=np.int64)
    for xm, zm in zip(xs, zs):  # subsets by doubling: T without / with this Majorana
        X, Z, Lg = np.concatenate((X, X ^ xm)), np.concatenate((Z, Z ^ zm)), np.concatenate((Lg, Lg + 1))
    table = np.full(4 ** n, -1, dtype=np.int64)
    table[X * 2 ** n + Z] = Lg
    if np.any(table < 0):
        raise ValueError("Majorana monomials do not cover all Pauli strings")
    return table


def heisenberg_weight_profile(family: CertifiedSamplingFamily, inst: SamplingInstance, S: int,
                              length_table: Optional[np.ndarray] = None,
                              top_k: Sequence[int] = ()) -> Dict[str, np.ndarray]:
    """Exact Pauli/Majorana weight profile of the Heisenberg operator
    O_S = U^dag Z_S U of an instance (U = the rotation part, all layers), which
    gives p_hat(S) = (-1)^{|a & S|} <s|O_S|s>. With O_S = sum_Q c_Q Q, sum_Q c_Q^2 = 1:
    * by_length[l] = sum of c_Q^2 over Majorana monomials of length l;
    * by_weight[w] = sum of c_Q^2 over Pauli strings of weight w;
    * count_length[l], count_weight[w]: number of non-identity strings in each class
      (count / (4^n - 1) is the expected weight of a Haar-random traceless O);
    * top_k[i]: total weight of the top_k[i] largest c_Q^2 -- the most any
      ADAPTIVE K-sparse surrogate (e.g. coefficient-threshold truncation) can capture.
    Remark 8.3: under the stabilizer 2-design, ANY surrogate A_S supported on a
    set V of strings (e.g. truncated Majorana or Pauli propagation) gains at most
    2^{-2n} w_V(S) / (2^n + 1) in the XQUATH mean squared error, w_V(S) = weight of O_S on V.
    Dense 2^n x 2^n linear algebra: n <= 10."""
    n = family.n
    d = 2 ** n
    idx = np.arange(d, dtype=np.int64)
    U = np.eye(d, dtype=complex)
    for layer in np.asarray(inst.angles, dtype=float).reshape(-1, family.m):
        for P, th in zip(family.paulis, layer):
            if th == 0.0:
                continue
            src = idx ^ P.x
            sign = (1 - 2 * _parity(src & P.z)).astype(float)
            U = math.cos(th) * U - 1j * math.sin(th) * (P.factor * sign)[:, None] * U[src, :]
    zdiag = 1.0 - 2.0 * _parity(idx & S)
    O = U.conj().T @ (zdiag[:, None] * U)
    table = majorana_length_table(family) if length_table is None else length_table
    return operator_weight_profile(O, table, top_k)


def operator_weight_profile(O: np.ndarray, length_table: np.ndarray,
                            top_k: Sequence[int] = ()) -> Dict[str, np.ndarray]:
    """Pauli-coefficient weights c_Q^2 = |Tr(Q O)|^2 / d^2 of a Hermitian O with
    O^2 = I, grouped as in ``heisenberg_weight_profile`` (also used for the
    Haar reference O = V^dag Z_S V)."""
    d = O.shape[0]
    n = d.bit_length() - 1
    idx = np.arange(d, dtype=np.int64)
    # Tr(X^x Z^z O) = sum_k (-1)^{z.k} O[k, k ^ x]  -> Walsh-Hadamard over k for each x
    V = O[idx[None, :], idx[None, :] ^ idx[:, None]]  # V[x, k] = O[k, k ^ x]
    W = (np.abs(_wht_rows(V)) ** 2 / d ** 2).reshape(-1)  # index x * d + z
    table = length_table
    xz = np.arange(d * d, dtype=np.int64)
    pw = _popcount((xz // d) | (xz % d))
    nonid = xz != 0
    top = np.cumsum(np.sort(W)[::-1])
    return {
        "top_k": np.array([top[min(K, top.size) - 1] for K in top_k]),
        "by_length": np.bincount(table, weights=W, minlength=2 * n + 1),
        "by_weight": np.bincount(pw, weights=W, minlength=n + 1),
        "count_length": np.bincount(table[nonid], minlength=2 * n + 1),
        "count_weight": np.bincount(pw[nonid], minlength=n + 1),
        "total": float(W.sum()),
    }


def _parity(a: np.ndarray) -> np.ndarray:
    return _popcount(a) & 1


def _popcount(a: np.ndarray) -> np.ndarray:
    a = np.asarray(a, dtype=np.int64).copy()
    c = np.zeros_like(a)
    while np.any(a):
        c += a & 1
        a >>= 1
    return c


def _wht_rows(A: np.ndarray) -> np.ndarray:
    """Unnormalised Walsh-Hadamard transform of every row of A."""
    A = np.array(A, dtype=complex)
    r, d = A.shape
    h = 1
    while h < d:
        A = A.reshape(r, -1, 2 * h)
        a, b = A[:, :, :h].copy(), A[:, :, h:].copy()
        A[:, :, :h], A[:, :, h:] = a + b, a - b
        A = A.reshape(r, d)
        h *= 2
    return A


# ---------------------------------------------------------------------------
# Tensor-network contraction search (optional dependency: cotengra)
# ---------------------------------------------------------------------------


def circuit_tensor_network(family: CertifiedSamplingFamily, inst: SamplingInstance, x: int = 0):
    """Tensor network for the amplitude <x| X^a U(theta) C_s |0^n> of a C_B instance,
    in einsum form: (inputs, output, size_dict, arrays), hyperedges allowed.

    Encoding chosen to favour the attacker:
    * every rotation cos(t) I - i sin(t) P is ONE hyperedge index c_j, shared by
      the vector (cos t, -i sin t * phase) and one small tensor per qubit of supp(P);
    * diagonal factors (the Z parts of P, and the S, Z and CZ gates of the
      stabilizer preparation C_s) reuse the wire index instead of creating a new one;
    * CNOTs are written as H CZ H.
    The amplitude equals ``family.output_state(inst)[x]`` (checked in the tests)."""
    n = family.n
    from ..core.stabilizer import stabilizer_preparation_circuit

    inputs: List[tuple] = []
    arrays: List[np.ndarray] = []
    counter = [0]

    def fresh(prefix: str) -> str:
        counter[0] += 1
        return f"{prefix}{counter[0]}"

    wire = [fresh("w") for _ in range(n)]
    for q in range(n):
        inputs.append((wire[q],))
        arrays.append(np.array([1.0, 0.0], dtype=complex))

    h = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2.0)
    xm = np.array([[0, 1], [1, 0]], dtype=complex)

    def one_qubit(q: int, mat: np.ndarray) -> None:
        new = fresh("w")
        inputs.append((wire[q], new))
        arrays.append(mat.T.copy())  # index order (in, out): T[i, o] = <o|mat|i>
        wire[q] = new

    def diag1(q: int, d) -> None:
        inputs.append((wire[q],))
        arrays.append(np.asarray(d, dtype=complex))

    def cz(a: int, b: int) -> None:
        inputs.append((wire[a], wire[b]))
        arrays.append(np.array([[1, 1], [1, -1]], dtype=complex))

    gates = stabilizer_preparation_circuit(inst.stabilizer) if inst.stabilizer is not None else []
    for g in gates:
        name = g[0]
        if name == "h":
            one_qubit(g[1], h)
        elif name == "x":
            one_qubit(g[1], xm)
        elif name == "s":
            diag1(g[1], [1, 1j])
        elif name == "z":
            diag1(g[1], [1, -1])
        elif name == "cz":
            cz(g[1], g[2])
        elif name == "cx":
            one_qubit(g[2], h)
            cz(g[1], g[2])
            one_qubit(g[2], h)
        else:
            raise ValueError(f"unexpected preparation gate {g}")

    paulis, angles = _flat(family, inst)
    for P, th in zip(paulis, angles):
        if th == 0.0:
            continue
        c = fresh("c")
        inputs.append((c,))
        arrays.append(np.array([math.cos(th), -1j * math.sin(th) * P.factor], dtype=complex))
        for q in range(n):
            bit = n - 1 - q
            xq, zq = (P.x >> bit) & 1, (P.z >> bit) & 1
            if not (xq or zq):
                continue
            if not xq:  # Z^c: diagonal, reuse the wire index
                inputs.append((wire[q], c))
                arrays.append(np.array([[1, 1], [1, -1]], dtype=complex))
            else:  # (X Z^zq)^c: T[w_in, w_out, c]
                new = fresh("w")
                T = np.zeros((2, 2, 2), dtype=complex)
                T[0, 0, 0] = T[1, 1, 0] = 1.0
                T[0, 1, 1] = 1.0
                T[1, 0, 1] = -1.0 if zq else 1.0
                inputs.append((wire[q], new, c))
                arrays.append(T)
                wire[q] = new
    y = x ^ inst.mask
    for q in range(n):
        inputs.append((wire[q],))
        arrays.append(np.eye(2, dtype=complex)[(y >> (n - 1 - q)) & 1])
    size_dict = {ix: 2 for term in inputs for ix in term}
    return inputs, (), size_dict, arrays


def tensor_network_search(family: CertifiedSamplingFamily, inst: SamplingInstance,
                          max_repeats: int = 8, methods: Sequence[str] = ("greedy",),
                          seed: int = 0, reconfigure: bool = False) -> Dict[str, float]:
    """Contraction-order search (cotengra hyper-optimiser) for one amplitude.
    Returns log2 of the largest intermediate tensor (the contraction width) and
    log2 of the total cost (scalar multiply-adds) of the best order found, next
    to the time-ordered contraction of the same network (= statevector
    simulation, width n + 1 because one rotation index is open at a time).
    ``reconfigure`` adds cotengra's subtree reconfiguration to every trial.
    A direct statevector simulator needs only about 2^(n+1) M multiplications.
    Needs ``cotengra``."""
    import random

    import cotengra as ctg

    inputs, output, size_dict, _ = circuit_tensor_network(family, inst)
    random.seed(seed)
    np.random.seed(seed)
    opt = ctg.HyperOptimizer(methods=list(methods), max_repeats=max_repeats, minimize="flops",
                             parallel=False, progbar=False, optlib="random",
                             reconf_opts={} if reconfigure else None)
    tree = opt.search(inputs, output, size_dict)
    # baseline in the SAME network: contract in circuit (time) order, i.e. statevector simulation
    N = len(inputs)
    ssa_path = [(0, 1)] + [(k, N + k - 2) for k in range(2, N)]
    seq = ctg.ContractionTree.from_path(inputs, output, size_dict, ssa_path=ssa_path)
    n = family.n
    M = int(np.count_nonzero(np.asarray(inst.angles)))
    return {
        "n": n, "M": M, "tensors": N, "indices": len(size_dict),
        "width": float(tree.contraction_width()), "log2_cost": float(math.log2(max(tree.contraction_cost(), 1))),
        "time_order_width": float(seq.contraction_width()),
        "time_order_log2_cost": float(math.log2(max(seq.contraction_cost(), 1))),
        "statevector_width": float(n), "statevector_log2_ops": n + math.log2(M) + 3,
    }


# ---------------------------------------------------------------------------
# Emulation of the attack suite on one instance
# ---------------------------------------------------------------------------


def run_attack_suite(
    family: CertifiedSamplingFamily,
    inst: SamplingInstance,
    keeps: Sequence[int] = (0,),
    sines: Sequence[int] = (),
    cut: Optional[int] = None,
    gaussian: bool = False,
    lp: bool = False,
) -> Dict[str, float]:
    """Exact XHOG scores (and fidelities, where defined) of every attack on one
    instance, with the predicted values of the decay laws. Keys:
    honest, round_t (score), F_round_t, Fpred_round_t, cost_round_t (log2),
    path_w, F_path_w, Fpred_path_w, cost_path_w, omission, F_omission,
    Fpred_omission, patch, marginal_product, low_degree_k (k = 1, 2) and the
    Proposition 8.1 bound bound_low_degree_k.
    Post-selection and full-support samplers: ps_<attack> is the
    score of outputting argmax of the attack's own distribution, PSpred_<attack>
    = 1 + F (H_{2^n} - 1); exact_argmax (= 2^n max p) and exact_argmax_pred
    (= H_{2^n}); sign (the sign sampler); trunc_argmax_k (argmax of the
    degree-<=k truncation); lp_low_degree_k (LP optimum over degree-<=k
    distributions, only if ``lp``)."""
    n, m = family.n, family.m
    N = 2 ** n
    HN = harmonic_number(N)
    paulis, angles = _flat(family, inst)
    psi = family.output_state(inst)
    p = _distribution(psi)
    out: Dict[str, float] = {"honest": xeb_score(p, p), "uniform": 1.0, "M": float(angles.size)}
    out["exact_argmax"] = float(N * p.max())
    out["exact_argmax_pred"] = HN
    out["sign"] = float(N * p[sign_string(p, n)])
    for k in (1, 2):
        out[f"trunc_argmax_{k}"] = float(N * p[truncation_argmax(p, n, k)])
        if lp:
            out[f"lp_low_degree_{k}"] = optimal_low_degree_score(p, n, k)
    if gaussian:
        psi_g = family.output_state(_with_angles(inst, near_clifford_angles(
            angles, np.zeros(angles.shape, dtype=bool), GAUSSIAN_STEP), m))
        out["gauss_round"] = xeb_score(p, _distribution(psi_g))
        out["F_gauss_round"] = state_fidelity(psi, psi_g)
        out["Fpred_gauss_round"] = 2.0 ** predicted_rounding_log2_fidelity(angles, None, GAUSSIAN_STEP)
        out["cost_gauss_two_term"] = gaussian_two_term_cost_bits(angles)
    for t in keeps:
        mask = near_clifford_keep_mask(angles, t)
        psi_r = family.output_state(_with_angles(inst, near_clifford_angles(angles, mask), m))
        p_r = _distribution(psi_r)
        out[f"round_{t}"] = xeb_score(p, p_r)
        out[f"F_round_{t}"] = state_fidelity(psi, psi_r)
        out[f"ps_round_{t}"] = post_selection_score(p, p_r)
        out[f"PSpred_round_{t}"] = predicted_post_selection_score(out[f"F_round_{t}"], N)
        out[f"Fpred_round_{t}"] = 2.0 ** predicted_rounding_log2_fidelity(angles, mask)
        out[f"cost_round_{t}"] = near_clifford_cost_bits(angles, mask)
    if sines:
        psi0 = _input_state(family, inst)
        idx = np.arange(2 ** n, dtype=np.int64)
        for w in sines:
            phi = path_truncated_state(paulis, angles, psi0, w)
            if inst.mask:
                phi = phi[idx ^ inst.mask]
            p_w = _distribution(phi)
            out[f"path_{w}"] = xeb_score(p, p_w)
            out[f"F_path_{w}"] = state_fidelity(psi, phi)
            out[f"ps_path_{w}"] = post_selection_score(p, p_w)
            out[f"PSpred_path_{w}"] = predicted_post_selection_score(out[f"F_path_{w}"], N)
            out[f"Fpred_path_{w}"] = predicted_path_fidelity(angles, w)
            out[f"cost_path_{w}"] = path_count_bits(int(np.count_nonzero(angles)), w)
    cut = n // 2 if cut is None else cut
    in_a, in_b = cut_masks(paulis, n, cut)
    omitted = ~(in_a | in_b)
    psi_o = family.output_state(_with_angles(inst, np.where(omitted, 0.0, angles), m))
    p_o = _distribution(psi_o)
    out["omitted_fraction"] = float(omitted.mean())
    out["omission"] = xeb_score(p, p_o)
    out["F_omission"] = state_fidelity(psi, psi_o)
    out["ps_omission"] = post_selection_score(p, p_o)
    out["PSpred_omission"] = predicted_post_selection_score(out["F_omission"], N)
    out["Fpred_omission"] = 2.0 ** predicted_omission_log2_fidelity(angles, omitted)
    out["patch"] = xeb_score(p, patch_product(p_o, n, cut))
    out["marginal_product"] = xeb_score(p, marginal_product(p, n))
    for k in (1, 2):
        out[f"low_degree_{k}"] = xeb_score(p, low_degree_sampler(p, n, k))
        out[f"bound_low_degree_{k}"] = 1.0 + low_degree_spoofing_bound(n, k)
    return out


__all__ = [
    "xeb_score",
    "state_fidelity",
    "EULER_GAMMA",
    "post_selection_score",
    "harmonic_number",
    "predicted_post_selection_score",
    "post_selection_fraction",
    "degree_truncation",
    "optimal_low_degree_score",
    "sign_string",
    "truncation_argmax",
    "robust_low_degree_bound",
    "rounding_offsets",
    "rotation_extent",
    "near_clifford_keep_mask",
    "near_clifford_angles",
    "predicted_rounding_log2_fidelity",
    "near_clifford_cost_bits",
    "near_clifford_cost_to_fidelity",
    "gaussian_two_term_cost_bits",
    "GAUSSIAN_STEP",
    "circuit_tensor_network",
    "tensor_network_search",
    "majorana_length_table",
    "heisenberg_weight_profile",
    "operator_weight_profile",
    "path_truncated_state",
    "predicted_path_fidelity",
    "path_count_bits",
    "cut_masks",
    "jw_kept_fraction",
    "predicted_omission_log2_fidelity",
    "patch_product",
    "marginal_product",
    "walsh_hadamard",
    "fourier_coefficients",
    "low_degree_sampler",
    "low_degree_spoofing_bound",
    "family_b_size",
    "jw_mean_weight",
    "encoding_mean_weight",
    "attack_cost_table",
    "run_attack_suite",
]
