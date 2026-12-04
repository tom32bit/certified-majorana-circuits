"""
One-way puzzles from certified Majorana random circuits (repaired crypto layer).

This module implements the cryptographic constructions of the research
document (Version 5.0, Sections 4 and 7.2). It replaces the earlier
"gauge-floor" security argument, which used Proposition 1 -- an UPPER bound on
the cost of known classical simulators, i.e. a necessary condition for
hardness -- as if it were a lower bound on all simulators. Here every security
claim is a reduction to an explicitly stated, standard-form assumption:

* ``CertifiedSamplingFamily`` -- the circuit family C_B:
  a uniformly random stabilizer input state |s>, then L layers of unit-phase
  rotations exp(-i phi_j h_j) about the signed generators h_j of a
  DLA-certified mixed-degree Majorana instance (Family B), then a uniformly
  random Pauli-X output mask. Because random stabilizer states form an exact
  3-design, for EVERY choice of angles the output ensemble has exactly Haar
  second and third moments:
      E[2^n sum_x p(x)^2]       = 2^{n+1} / (2^n + 1)              (< 2)
      E[2^{2n} sum_x p(x)^3]    = 6 4^n / ((2^n + 1)(2^n + 2))     (< 6)
  Proven consequences: anticoncentration in the sense of Khurana-Tomer
  Definition 5.1(1) with p(n) = 2, gamma(n) = 8 (Paley-Zygmund), and the
  correctness bound of the XHOG puzzle below. Angle grids with <= 3 bits are
  rejected: {k pi/4} rotations are Clifford, so such circuits are
  classically simulable (Gottesman-Knill).

* ``XHOGPuzzle`` -- a classically-secure one-way puzzle (equivalently an
  inefficient-verifier proof of quantumness, Morimae-Shirakawa-Yamakawa,
  STOC 2025). Puzzle: k independent circuits C_1..C_k from C_B. Key: one
  output string z_i per circuit. Ver (unbounded): accept iff
  (1/k) sum_i 2^n p_{C_i}(z_i) >= b.
    - Correctness (PROVEN): honest samples give i.i.d. nonnegative scores with
      mean mu_n and second moment nu_n as above, so by Maurer's inequality
      Pr[reject] <= exp(-k (mu_n - b)^2 / (2 nu_n)) -- negligible for
      k = Theta(n).
    - Classical security (reduction): a PPT classical adversary whose expected
      average score is >= 1 + eps (constant eps > 0, infinitely many n) yields
      an estimator of p_C(0^n) beating the trivial mean-squared error by
      eps^2 2^{-3n} (estimator scale c = 1 + eps), contradicting XQUATH(C_B)
      (Aaronson-Gunn 2019, whose fixed scale c = b gives only 1/2 + 1/(2b)).
      Hence, under XQUATH, no PPT adversary wins with probability 1/b + delta.
      The proof embeds the XQUATH challenge at a random position with a random
      output shift; see the research document, Theorem C1.

* Khurana-Tomer route (Theorem C2). If C_B satisfies KT Definition 5.1
  (anticoncentration: proven; approximate hardness: Conjecture AH) and the
  complexity hypothesis of KT Theorem 5.1 holds, then KT Theorems 5.1, 5.2
  and 4.3 (via Chung-Goldin-Gray 2024) give one-way puzzles secure against
  quantum adversaries, hence quantum bit commitments. The puzzle they give is
  the next-bit puzzle on the size-mixture, mode-bit distribution built in the
  proof of KT Theorem 5.1 (``kt_theorem51_sample``). ``NextBitPuzzle`` is the
  simpler native variant, whose security follows from the separate (unproven)
  Conjecture NAH(C_B); see its docstring.

All verifiers here are deliberately inefficient (exact output probabilities
by statevector simulation), exactly as the definitions allow; they are meant
for small-n demonstrations and tests, not deployment.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

from ..circuits import RandomKLocalFermionHamiltonian
from ..core.pauli_fast import apply_rotation_sequence
from ..core.stabilizer import (
    StabilizerStateDescription,
    random_stabilizer_description,
    stabilizer_statevector,
)


def haar_collision_moment(n: int) -> float:
    """E[2^n sum_x p(x)^2] for a Haar-random (or any state-2-design) n-qubit state."""
    d = 2.0 ** n
    return 2.0 * d / (d + 1.0)


def haar_third_moment(n: int) -> float:
    """E[2^{2n} sum_x p(x)^3] for a Haar-random (or any state-3-design) state."""
    d = 2.0 ** n
    return 6.0 * d * d / ((d + 1.0) * (d + 2.0))


@dataclass(frozen=True, eq=False)
class SamplingInstance:
    """Classical description of one circuit from C_B (public)."""

    stabilizer: Optional[StabilizerStateDescription]  # None => input |0...0>
    angles: np.ndarray  # shape (n_layers, n_generators)
    mask: int  # output Pauli-X mask (basis-state integer, qubit q = bit n-1-q)


class CertifiedSamplingFamily:
    """The circuit family C_B of the repaired crypto layer (see module docstring).

    Args:
        n_modes: number of fermionic modes = qubits (>= 5 for a certified instance).
        n_layers: number of Family-B layers L.
        angle_bits: None for continuous angles (float64), otherwise the angle
            grid {2 pi k / 2^q}; q <= 3 is rejected (Clifford-only grid).
        stabilizer_input: random stabilizer input (True: anticoncentration and
            XHOG correctness are PROVEN) or |0...0> ("native" ensemble, whose
            anticoncentration is the subject of Conjecture AC-native).
        output_mask: append a uniformly random Pauli-X mask (hiding property;
            makes the distribution invariant under appending NOT gates, as
            XQUATH requires).
        seed: seed for certified key generation of the Family-B instance
            (the instance acts as public parameters).
        circuit: an explicit Family-B instance (must certify).
    """

    def __init__(
        self,
        n_modes: int,
        n_layers: int = 1,
        angle_bits: Optional[int] = None,
        stabilizer_input: bool = True,
        output_mask: bool = True,
        seed: Optional[int] = None,
        circuit: Optional[RandomKLocalFermionHamiltonian] = None,
    ):
        if angle_bits is not None and angle_bits < 4:
            raise ValueError(
                "angle grids with <= 3 bits ({k pi/4}) contain only Clifford rotations, "
                "so every circuit would be classically simulable (Gottesman-Knill); "
                "use angle_bits >= 4 or continuous angles"
            )
        if circuit is None:
            circuit = RandomKLocalFermionHamiltonian.generate_certified(n_modes=n_modes, seed=seed)
        elif not circuit.certify_compilation_cost()[0]:
            raise ValueError("the Family-B instance does not pass the cost-bounded certificate "
                             "(full DLA and compile cost <= 8 n^4 per compiler Pauli rotation)")
        self.circuit = circuit
        self.n = circuit.n_qubits
        self.n_layers = n_layers
        self.angle_bits = angle_bits
        self.stabilizer_input = stabilizer_input
        self.output_mask = output_mask
        self.paulis = circuit.fast_generators()
        self.m = len(self.paulis)
        self._idx = np.arange(2 ** self.n, dtype=np.int64)

    # -- sampling ------------------------------------------------------------
    def sample_angles(self, rng: np.random.Generator) -> np.ndarray:
        shape = (self.n_layers, self.m)
        if self.angle_bits is None:
            return rng.uniform(0.0, 2.0 * np.pi, size=shape)
        grid = 2 ** self.angle_bits
        return 2.0 * np.pi * rng.integers(0, grid, size=shape) / grid

    def sample_instance(self, rng: np.random.Generator) -> SamplingInstance:
        stab = random_stabilizer_description(self.n, rng) if self.stabilizer_input else None
        mask = int(rng.integers(0, 2 ** self.n)) if self.output_mask else 0
        return SamplingInstance(stab, self.sample_angles(rng), mask)

    # -- (quantum) evaluation, simulated exactly -------------------------------
    def input_state(self, inst: SamplingInstance) -> np.ndarray:
        if inst.stabilizer is not None:
            return stabilizer_statevector(inst.stabilizer)
        psi = np.zeros(2 ** self.n, dtype=complex)
        psi[0] = 1.0
        return psi

    def output_state(self, inst: SamplingInstance) -> np.ndarray:
        psi = self.input_state(inst)
        for layer in np.asarray(inst.angles).reshape(-1, self.m):
            psi = apply_rotation_sequence(psi, self.paulis, layer, self._idx)
        if inst.mask:
            psi = psi[self._idx ^ inst.mask]  # (X^a psi)[c] = psi[c xor a]
        return psi

    def output_distribution(self, inst: SamplingInstance) -> np.ndarray:
        p = np.abs(self.output_state(inst)) ** 2
        return p / p.sum()

    def sample_outputs(
        self, inst: SamplingInstance, shots: int, rng: np.random.Generator
    ) -> np.ndarray:
        """Measurement outcomes (basis-state integers) -- what the honest QPT
        sampler produces by running the circuit."""
        return rng.choice(2 ** self.n, size=shots, p=self.output_distribution(inst))

    # -- exact moments (stabilizer-input family) -------------------------------
    def exact_collision_moment(self) -> Optional[float]:
        """E[2^n sum_x p(x)^2] -- exact (Haar value) for the stabilizer-input
        family, unknown in closed form otherwise (None)."""
        return haar_collision_moment(self.n) if self.stabilizer_input else None

    def exact_third_moment(self) -> Optional[float]:
        return haar_third_moment(self.n) if self.stabilizer_input else None


class XHOGPuzzle:
    """k-circuit heavy-output puzzle over C_B: a classically-secure one-way
    puzzle / inefficient-verifier proof of quantumness (see module docstring).

    Args:
        family: a ``CertifiedSamplingFamily`` (stabilizer input required for
            the proven correctness bound).
        k: number of independent circuits per puzzle (default: enough for
            correctness error <= 2^{-n}).
        b: score threshold, 1 < b < E[score] (default 1.5; honest mean ~ 2).
    """

    def __init__(self, family: CertifiedSamplingFamily, k: Optional[int] = None, b: float = 1.5):
        if not b > 1.0:
            raise ValueError("threshold b must exceed 1 (the score of uniform guessing)")
        self.family = family
        self.b = float(b)
        if k is None:
            k = self.required_k(family.n, self.b, target_log2_error=family.n)
        self.k = int(k)

    @staticmethod
    def required_k(n: int, b: float, target_log2_error: float) -> int:
        """Smallest k with Maurer bound exp(-k t^2/(2 nu)) <= 2^{-target}, where
        t = mu_n - b (stabilizer-input family)."""
        mu, nu = haar_collision_moment(n), haar_third_moment(n)
        t = mu - b
        if t <= 0:
            raise ValueError(f"threshold b={b} is not below the honest mean {mu:.4f}")
        return int(math.ceil(2.0 * nu * target_log2_error * math.log(2.0) / (t * t)))

    def samp(self, rng: np.random.Generator) -> Tuple[Tuple[SamplingInstance, ...], np.ndarray]:
        """QPT sampler (simulated): returns (puzzle, key)."""
        puzzle = tuple(self.family.sample_instance(rng) for _ in range(self.k))
        key = np.array([self.family.sample_outputs(inst, 1, rng)[0] for inst in puzzle])
        return puzzle, key

    def score(self, puzzle: Sequence[SamplingInstance], key: Sequence[int]) -> float:
        """(1/k) sum_i 2^n p_{C_i}(z_i) -- computed exactly (inefficient)."""
        d = 2 ** self.family.n
        vals = [d * self.family.output_distribution(inst)[int(z)] for inst, z in zip(puzzle, key)]
        return float(np.mean(vals))

    def ver(self, puzzle: Sequence[SamplingInstance], key: Sequence[int]) -> bool:
        """Unbounded verifier: accept iff the cross-entropy score reaches b."""
        if len(puzzle) != self.k or len(key) != self.k:
            return False
        if any(not (0 <= int(z) < 2 ** self.family.n) for z in key):
            return False
        return self.score(puzzle, key) >= self.b

    def correctness_error_bound(self) -> float:
        """Proven bound on Pr[Ver rejects an honest key] (Maurer's inequality
        with the exact Haar moments of the stabilizer-input family)."""
        if not self.family.stabilizer_input:
            raise ValueError("the proven bound needs the stabilizer-input family")
        mu, nu = haar_collision_moment(self.family.n), haar_third_moment(self.family.n)
        t = mu - self.b
        return float(math.exp(-self.k * t * t / (2.0 * nu))) if t > 0 else 1.0

    def classical_soundness_threshold(self) -> float:
        """Under XQUATH(C_B), no PPT classical adversary wins with probability
        >= this value + delta, for any constant delta > 0 and all large n
        (Theorem C1(ii), v5.5: 1/b; Aaronson-Gunn's fixed estimator gives the
        weaker 1/2 + 1/(2b))."""
        return 1.0 / self.b


def kt_theorem51_sample(families: Dict[int, "CertifiedSamplingFamily"], rng: np.random.Generator):
    """One draw of the distribution D_n built in the proof of Khurana-Tomer
    Theorem 5.1 from a Definition-5.1 family (here C_B at the sizes given in
    ``families``, keyed by size l, standing in for l <- [t(n)]): l uniform,
    C <- C_B(l), y <- C, mode bit b uniform; returns (b, l, C, y if b else 0).
    KT Theorem 5.2's puzzle asks for the next bit of a uniformly random prefix
    of the serialised string (b, C, y-or-0^l)."""
    sizes = sorted(families)
    ell = sizes[int(rng.integers(0, len(sizes)))]
    fam = families[ell]
    inst = fam.sample_instance(rng)
    b = int(rng.integers(0, 2))
    y = int(fam.sample_outputs(inst, 1, rng)[0]) if b else 0
    return b, ell, inst, y


class NextBitPuzzle:
    """The SIMPLIFIED ("native") next-bit puzzle on C_B: puzzle =
    (instance, i, y_1..y_i), key = y_{i+1} (0-indexed: the bit of qubit i),
    where y is one measurement outcome of the instance's circuit.

    Scope (corrected in v5.2 after checking KT Section 5): Khurana-Tomer
    Theorem 5.1 does NOT show that this native distribution has native
    approximation hardness (KT Definition 5.2). From a Definition-5.1 family
    it builds a DERIVED distribution: sample a size l <- [t(n)], C <- C_B(l),
    y <- C and a mode bit b, and output the string (b, C, y) if b = 1 and
    (b, C, 0^l) if b = 0. KT Theorem 5.2's next-bit puzzle is then taken over
    prefixes of that whole string. Theorem C2 (one-way puzzles under
    Conjecture AH(C_B) and P^#P/qpoly not in ioBQP/qpoly) is about that derived
    puzzle (``kt_theorem51_sample`` describes one draw). Security of THIS simplified puzzle
    instead follows from Conjecture NAH(C_B): KT Definition 5.2 for the native
    distribution of C_B (with grid angles), a different and unproven assumption;
    NAH is sufficient, not known to be necessary. It is kept as a
    small-n demonstration of the conditional-sampling task. Amplification of
    a distributional puzzle to a standard one is KT Theorem 4.3
    (Chung-Goldin-Gray 2024, Theorem 33)."""

    def __init__(self, family: CertifiedSamplingFamily):
        self.family = family

    def samp(self, rng: np.random.Generator) -> Tuple[Tuple[SamplingInstance, int, int], int]:
        n = self.family.n
        inst = self.family.sample_instance(rng)
        y = int(self.family.sample_outputs(inst, 1, rng)[0])
        i = int(rng.integers(0, n))
        prefix = y >> (n - i)
        key = (y >> (n - 1 - i)) & 1
        return (inst, i, prefix), key

    def conditional_probability_one(self, puzzle: Tuple[SamplingInstance, int, int]) -> float:
        """Exact Pr[key = 1 | puzzle] (inefficient)."""
        inst, i, prefix = puzzle
        n = self.family.n
        p = self.family.output_distribution(inst)
        ys = np.arange(2 ** n, dtype=np.int64)
        match = (ys >> (n - i)) == prefix
        tot = p[match].sum()
        if tot <= 0:
            return 0.5
        ones = p[match & (((ys >> (n - 1 - i)) & 1) == 1)].sum()
        return float(ones / tot)

    def statistical_distance(
        self,
        adversary: Callable[[Tuple[SamplingInstance, int, int]], int],
        trials: int,
        rng: np.random.Generator,
        repeats: int = 32,
    ) -> float:
        """Monte-Carlo estimate of SD({s, k}, {s, A(s)}) = E_s |q_s - a_s|, where
        q_s is the true conditional probability and a_s the adversary's
        probability of answering 1 (estimated from ``repeats`` calls). Biased
        upward by about sqrt(2/pi) sqrt(q(1-q)/repeats): a perfect adversary
        scores ~0.06 at repeats = 32, not 0."""
        total = 0.0
        for _ in range(trials):
            puzzle, _ = self.samp(rng)
            q = self.conditional_probability_one(puzzle)
            a = np.mean([adversary(puzzle) for _ in range(repeats)])
            total += abs(q - a)
        return total / trials


def collision_statistics(
    family: CertifiedSamplingFamily, n_instances: int, rng: np.random.Generator
) -> Dict[str, float]:
    """Measured second/third moments and KT anticoncentration fraction of a
    sampling family, next to the exact Haar values (which the stabilizer-input
    family matches exactly in expectation)."""
    n = family.n
    d = 2 ** n
    z2, z3, frac = [], [], []
    for _ in range(n_instances):
        p = family.output_distribution(family.sample_instance(rng))
        z2.append(d * np.sum(p ** 2))
        z3.append(d * d * np.sum(p ** 3))
        frac.append(np.mean(p >= 1.0 / (2.0 * d)))
    return {
        "n": float(n),
        "collision_moment": float(np.mean(z2)),
        "collision_moment_stderr": float(np.std(z2) / math.sqrt(n_instances)),
        "haar_collision_moment": haar_collision_moment(n),
        "third_moment": float(np.mean(z3)),
        "haar_third_moment": haar_third_moment(n),
        "anticoncentration_fraction": float(np.mean(frac)),
        "paley_zygmund_lower_bound": 0.125,
    }
