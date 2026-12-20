#!/usr/bin/env python3
"""
Reproduce the numerical results of the paper (see its Appendix B and Table III).

Sections (select with --only, default: all):
  chain         exact native collision moment E[2^n sum p^2] via the Pauli chain (n <= 10;
                n = 11, 12 with --slow)
  moments       statevector estimates of the second moment and the anticoncentration fraction
  spectrum      one-layer chain diagnostics (n = 5, 6; n = 6 takes ~3 min)
  universality  compilation costs of the certified-universality compiler
  xhog          XHOG scores: honest / uniform guessing / Clifford-rounding attack
  transvection  collision identity Monte Carlo for the native ensemble (n <= 48)
  w2a           worst-to-average-case reduction (paper, Theorem 25 / Corollary 27):
                worst-case embedding sizes, exact end-to-end recovery through a
                corrupted oracle, Cauchy closeness, reduction parameters
  attacks       classical attack study (paper, Section VIII): emulated XHOG scores and fidelities of
                Clifford rounding / near-Clifford, Pauli-path truncation, gate omission,
                patching and low-degree spoofers (n = 6-14); decay-law validation;
                analytic attack costs vs exact simulation up to n = 100; post-selection
                (argmax) scores, the sign sampler, degree-<=k truncation argmax and the LP
                optimum over low-degree distributions; post-selection-aware attack costs;
                Heisenberg-operator weights on short Majorana monomials (Remark 41);
                effect of the gate order on exact simulation; a longer contraction-order
                search with --slow
  encodings     dim(g), M2 and Pauli weights in four fermion-to-qubit encodings
  dla           Lie-algebra checks for both families (exact closures for n = 5-7, n = 8 with
                --slow; n = 4, 5, 6 sweeps, certification acceptance, spreading coverage,
                single degrees, Hubbard closures, non-Clifford invariance) -- not in the
                default run

Usage:
  python scripts/reproduce_numerics.py [--only SECTION ...] [--json OUT.json] [--seed N] [--slow]

All randomness is seeded; results print as one JSON object per line.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time

import numpy as np

from certified_majorana_circuits.circuits import RandomKLocalFermionHamiltonian
from certified_majorana_circuits.crypto import CertifiedSamplingFamily
from certified_majorana_circuits.crypto.puzzles import SamplingInstance
from certified_majorana_circuits.validation import (
    collision_exact_chain,
    collision_transvection_mc,
    pauli_mixing_spectrum,
)

SECTIONS = ("chain", "moments", "spectrum", "universality", "xhog", "transvection", "w2a", "attacks", "encodings")
SLOW = False
SEED = 2026


def emit(results, key, row):
    row = {k: (float(v) if isinstance(v, (np.floating, np.integer)) else v) for k, v in row.items()}
    results.setdefault(key, []).append(row)
    print(json.dumps({key: row}), flush=True)


def run_chain(results, rng):
    for n in ((4, 5, 6, 7, 8, 9, 10, 11, 12) if SLOW else (4, 5, 6, 7, 8, 9, 10)):
        for L in (1, 2):
            if n > 10 and L == 2:
                continue
            c = RandomKLocalFermionHamiltonian(n_modes=n, n_layers=1, seed=1)
            t0 = time.time()
            v = collision_exact_chain(c, L)
            haar = 2 * 2 ** n / (2 ** n + 1)
            emit(results, "chain", {"n": n, "L": L, "E2nZ": v, "haar": haar, "ratio": v / haar,
                                    "sec": time.time() - t0})


def run_moments(results, rng):
    """Statevector checks of Proposition 18 (stabilizer input) and Theorem 19 (|0^n> input)."""
    from certified_majorana_circuits.crypto import collision_statistics
    from certified_majorana_circuits.core.pauli_fast import apply_rotation_sequence

    for n, count in ((5, 4000), (6, 4000)):
        fam = CertifiedSamplingFamily(n, n_layers=1, seed=1)
        r = collision_statistics(fam, count, np.random.default_rng([SEED, 8, n]))
        r["circuits"] = count
        emit(results, "moments_stabilizer_input", r)
    for n, count in ((4, 40000), (5, 40000)):
        c = RandomKLocalFermionHamiltonian(n_modes=n, n_layers=1, seed=1)
        # n = 4 has no certified instance (its DLA is never full), so the circuits are applied directly
        paulis, idx = c.fast_generators(), np.arange(2 ** n, dtype=np.int64)
        gen, z = np.random.default_rng([SEED, 9, n]), np.empty(count)
        for i in range(count):
            psi = np.zeros(2 ** n, dtype=complex)
            psi[0] = 1.0
            psi = apply_rotation_sequence(psi, paulis, gen.uniform(0.0, 2.0 * np.pi, len(paulis)), idx)
            z[i] = 2 ** n * np.sum(np.abs(psi) ** 4)
        mc, se, exact = z.mean(), z.std(ddof=1) / np.sqrt(count), collision_exact_chain(c, 1)
        emit(results, "moments_native", {"n": n, "circuits": count, "mc": mc, "mc_se": se,
                                         "exact_chain": exact, "z": (mc - exact) / se})
    run_zero_fraction(results)


def run_zero_fraction(results):
    """Fraction of pairs (C, x) with p_C(x) = 0 on the q = 4 grid, L = 1 (paper, Section VII A). Values of
    2^n p below 1e-24 count as zero; the smallest larger value shows that the threshold separates."""
    for n, count in ((5, 4000), (6, 4000), (7, 2000), (8, 1000)):
        fam = CertifiedSamplingFamily(n, n_layers=1, seed=3, angle_bits=4)
        gen, zeros, smallest = np.random.default_rng([SEED, 14, n]), 0, np.inf
        for _ in range(count):
            p = 2 ** n * fam.output_distribution(fam.sample_instance(gen))
            z = p < 1e-24
            zeros += int(z.sum())
            smallest = min(smallest, float(p[~z].min()))
        emit(results, "moments_zero_fraction", {"n": n, "q": 4, "circuits": count, "zero_pairs": zeros,
                                                "zero_fraction": zeros / (count * 2 ** n), "smallest_nonzero": smallest})


def run_spectrum(results, rng):
    for n in (5, 6):
        t0 = time.time()
        s = pauli_mixing_spectrum(RandomKLocalFermionHamiltonian(n_modes=n, seed=1))
        s.update({"n": n, "sec": time.time() - t0})
        emit(results, "spectrum", s)


def run_universality(results, rng):
    for n in range(5, 13):
        t0 = time.time()
        c = RandomKLocalFermionHamiltonian.generate_certified(n_modes=n, seed=1)
        ok, info = c.certify_universality()
        info.update({"n": n, "ok": ok, "definition_4_5_max_cost": c.compilation_cost_profile()["max_cost"],
                     "cost_bound": c.default_cost_bound(n), "sec": time.time() - t0})
        emit(results, "universality", info)
    run_cost_survey(results)


def run_cost_survey(results):
    """Cost-bounded certificate (paper, Definition 12): acceptance and exact worst compile cost over the
    compiler's Pauli rotations (Z_q, X_q, Z_a Z_b), seeds 0-39 (no randomness consumed)."""
    for n in (5, 6, 7, 8):
        t0 = time.time()
        dla_ok, worst = 0, []
        for seed in range(40):
            c = RandomKLocalFermionHamiltonian(n_modes=n, n_layers=1, seed=seed)
            if c.certify_full_dla()[0]:
                dla_ok += 1
                worst.append(c.compilation_cost_profile()["max_cost"])
        bound = RandomKLocalFermionHamiltonian.default_cost_bound(n)
        worst = sorted(worst)
        emit(results, "universality_cost_survey", {
            "n": n, "seeds": 40, "full_dla_accepted": dla_ok,
            "cost_bounded_accepted": sum(w <= bound for w in worst), "cost_bound": bound,
            "worst_cost_median": float(np.median(worst)), "worst_cost_max": worst[-1],
            "worst_costs_above_bound": [w for w in worst if w > bound], "sec": time.time() - t0})


def run_xhog(results, rng):
    for n, n_circuits in ((5, 4000), (6, 4000), (7, 4000), (8, 3000), (9, 1000), (10, 600)):
        fam = CertifiedSamplingFamily(n, n_layers=1, seed=3)
        honest, cliff, unif = [], [], []
        eps, eta = [], []  # exact excess XEB and collision excess of the Clifford-rounding spoofer
        t0 = time.time()
        for _ in range(n_circuits):
            inst = fam.sample_instance(rng)
            p = fam.output_distribution(inst)
            honest.append(2 ** n * p[rng.choice(2 ** n, p=p)])
            unif.append(2 ** n * p[rng.integers(0, 2 ** n)])
            # classical attack: round every angle to the Clifford grid {k pi/4} and sample
            # the resulting stabilizer circuit (efficient classically by Gottesman-Knill)
            rounded = np.round(inst.angles / (np.pi / 4)) * (np.pi / 4)
            q = fam.output_distribution(SamplingInstance(inst.stabilizer, rounded, inst.mask))
            cliff.append(2 ** n * p[rng.choice(2 ** n, p=q)])
            eps.append(2 ** n * float(np.dot(p, q)) - 1)  # exact, no randomness consumed
            eta.append(2 ** n * float(np.dot(q, q)) - 1)
        k = float(n_circuits)
        emit(results, "xhog", {
            "n": n, "m": fam.m, "circuits": n_circuits,
            "honest_mean": np.mean(honest), "honest_se": np.std(honest) / math.sqrt(k),
            "clifford_round_mean": np.mean(cliff), "clifford_round_se": np.std(cliff) / math.sqrt(k),
            "uniform_mean": np.mean(unif), "uniform_se": np.std(unif) / math.sqrt(k),
            # best linear XQUATH estimator built from the spoofer: MSE gain 2^{-2n} E[eps]^2 / E[eta],
            # reported in units of 2^{-3n} (XQUATH forbids Omega(1) in these units)
            "clifford_round_eps": float(np.mean(eps)), "clifford_round_eta": float(np.mean(eta)),
            "clifford_round_eps_se": float(np.std(eps) / math.sqrt(k)),
            "clifford_round_xquath_gain_se": float(
                2 * 2 ** n * abs(np.mean(eps)) * np.std(eps) / math.sqrt(k) / np.mean(eta)),
            "clifford_round_xquath_gain": float(2 ** n * np.mean(eps) ** 2 / np.mean(eta)),
            "sec": time.time() - t0,
        })


def run_transvection(results, rng):
    plan = ((8, 400), (12, 400), (16, 400), (20, 300), (24, 300), (32, 200), (40, 120), (48, 80))
    for n, samples in plan:
        for L in ((1, 2) if n <= 32 else (1,)):
            c = RandomKLocalFermionHamiltonian(n_modes=n, n_layers=1, seed=1)
            t0 = time.time()
            r = collision_transvection_mc(c, L, samples=samples, rng=rng)
            r.update({"n": n, "L": L, "m": len(c.hamiltonian_terms), "sec": time.time() - t0})
            emit(results, "transvection", r)


def run_w2a(results, rng):
    """Theorem 25 / Corollary 27 of the paper."""
    from fractions import Fraction

    from certified_majorana_circuits.core import apply_gates, cubic_gap, cubic_phase_circuit, random_stabilizer_description
    from certified_majorana_circuits.crypto.worst_to_average import (
        CorruptedExactOracle, ExactRotationPath, RotationPath, angle_from_cayley, cauchy_kl,
        cauchy_tv_numeric, embed_worst_case, exact_reduction_parameters, recover_probability_exact,
        reduce_angle, robust_reduction_parameters,
    )

    # (a) embedding a #P-hard instance: <0|V|0> = gap(f)/2^4 for a cubic f over F_2
    cub, quad, lin = [(0, 1, 2), (1, 2, 3)], [(0, 3)], [2]
    V = cubic_phase_circuit(4, cub, quad, lin)
    p_target = (cubic_gap(4, cub, quad, lin) / 16) ** 2
    sizes = {}
    for n in (5, 6, 7, 8):
        c = RandomKLocalFermionHamiltonian.generate_certified(n_modes=n, seed=1)
        fam = CertifiedSamplingFamily(n, n_layers=1, circuit=c)
        for trial in range(2):
            t0 = time.time()
            desc, a = random_stabilizer_description(n, rng), int(rng.integers(2 ** n))
            theta = embed_worst_case(c, V, desc, a)
            fam.n_layers = theta.shape[0]
            out = fam.output_state(SamplingInstance(desc, theta, a))
            tgt = apply_gates(np.eye(2 ** n)[0], V, n)
            k = int(np.argmax(abs(tgt)))
            err = float(np.max(np.abs(out - out[k] / tgt[k] * tgt)))
            nz = int(np.count_nonzero(np.abs(reduce_angle(theta)) > 1e-12))
            sizes.setdefault(n, []).append(theta.size)
            emit(results, "w2a_embedding", {
                "n": n, "m": fam.m, "layers": theta.shape[0], "M_slots": int(theta.size),
                "nonzero_rotations": nz, "max_abs_reduced_angle_over_pi": float(np.max(np.abs(reduce_angle(theta))) / np.pi),
                "state_error": err, "p0": float(abs(out[0]) ** 2), "p_target": p_target, "sec": time.time() - t0})
    # (b) exact end-to-end recovery of p(0) through a corrupted average-case oracle, with the
    #     theorem's majority vote over trials with fresh Cauchy endpoints u^r (one full layer:
    #     M = m rotations; target angles on the q = 4 grid, dyadic Cayley parameters |u*| <= 1)
    from collections import Counter

    for n, err_rate, e, trials in ((5, 0.1, 15, 5), (5, 0.2, 25, 5), (6, 0.1, 30, 3), (7, 0.1, 50, 1)):
        c = RandomKLocalFermionHamiltonian.generate_certified(n_modes=n, seed=1)
        gens = c.fast_generators()
        M = len(gens)
        t0 = time.time()
        desc, a = random_stabilizer_description(n, rng), int(rng.integers(2 ** n))
        th = reduce_angle(rng.integers(0, 16, M) * np.pi / 8)
        ustar = [Fraction(int(round(v * 4096)), 4096) for v in np.tan(th / 2)]
        outcomes, values, corrupted = [], [], []
        oracle = None
        for trial in range(trials):
            ur = [Fraction(int(round(v * 4096)), 4096) for v in rng.standard_cauchy(M)]
            path = ExactRotationPath(gens, desc, n, a, ustar, ur)
            if oracle is None:  # one fixed oracle (its bad set is a fixed set of instances)
                oracle = CorruptedExactOracle(path, err_rate, seed=int(rng.integers(2 ** 31)))
                exact = path.probability(0)
            before = oracle.corrupted
            got = recover_probability_exact(path, oracle, n_points=4 * M + 2 * e + 1, max_errors=e)
            corrupted.append(oracle.corrupted - before)
            outcomes.append("exact" if got == exact else ("declined" if got is None else "wrong"))
            if got is not None:
                values.append(got)
        top = Counter(values).most_common(1)
        majority_ok = bool(top) and top[0][0] == exact and top[0][1] > trials / 2
        flt = RotationPath(gens, desc_state(desc), a, angle_from_cayley(np.array([float(v) for v in ustar])),
                           np.zeros(M)).probability_direct(0.0)
        emit(results, "w2a_exact_recovery", {
            "n": n, "M": M, "degree": 4 * M, "points": 4 * M + 2 * e + 1, "max_errors": e,
            "error_rate": err_rate, "trials": trials, "corrupted_per_trial": corrupted,
            "outcomes": outcomes, "majority_equals_exact": majority_ok, "p0": float(exact),
            "float_check": abs(float(exact) - flt), "sec": time.time() - t0})
    # (c) tightness of the per-gate closeness bound (|u*| <= 1, epsilon = 1 - t)
    for ustar in (0.0, 1.0):
        for eps in (0.1, 0.01, 0.001):
            mu, g = eps * ustar, 1 - eps
            emit(results, "w2a_closeness", {"u_star": ustar, "eps": eps, "tv_numeric": cauchy_tv_numeric(mu, g),
                                            "pinsker": float(np.sqrt(cauchy_kl(mu, g) / 2)), "simple": eps / np.sqrt(2)})
    # (d) reduction parameters at the measured embedding sizes (M = L* m rotation slots)
    for n, Ms in sizes.items():
        M = max(Ms)
        ex = exact_reduction_parameters(M, beta=8)
        rb = robust_reduction_parameters(M, beta=8)
        emit(results, "w2a_parameters", {
            "n": n, "M": M, "exact_points": ex["points"], "exact_Delta": ex["Delta"],
            "exact_trial_success_bound": ex["trial_success_bound"], "robust_Delta": rb["Delta"],
            "robust_oracle_fraction": rb["oracle_fraction"], "robust_trial_success_bound": rb["trial_success_bound"],
            "robust_amplification_bits": rb["amplification_bits"], "closed_form_bits": rb["closed_form_bits"]})


def run_full_support(results):
    """Part (f) of the attack study, with its own random stream."""
    # (f) full-support samplers built from few-body correlators (outside Proposition 39),
    # exact simulation + post-selection, and the LP optimum over degree-<=k distributions.
    # Own stream, so (a)-(e) keep their numbers and (f) does not depend on cotengra.
    from certified_majorana_circuits.crypto.attacks import (
        harmonic_number, low_degree_sampler, low_degree_spoofing_bound, optimal_low_degree_score,
        sign_string, truncation_argmax, xeb_score)
    rng_f = np.random.default_rng([SEED, 6])
    for n, count, n_lp in ((6, 4000, 200), (8, 4000, 200), (10, 4000, 100), (12, 2000, 50)):
        fam = CertifiedSamplingFamily(n, n_layers=1, seed=3)
        N = 2 ** n
        t0 = time.time()
        vals = {"sign": [], "exact_argmax": [], "trunc_argmax_1": [], "trunc_argmax_2": [],
                "lp_low_degree_1": [], "lp_low_degree_2": [], "low_degree_1": [], "low_degree_2": []}
        for i in range(count):
            p = fam.output_distribution(fam.sample_instance(rng_f))
            vals["sign"].append(N * p[sign_string(p, n)])
            vals["exact_argmax"].append(N * p.max())
            for k in (1, 2):
                vals[f"trunc_argmax_{k}"].append(N * p[truncation_argmax(p, n, k)])
                if i < n_lp:
                    vals[f"lp_low_degree_{k}"].append(optimal_low_degree_score(p, n, k))
                    vals[f"low_degree_{k}"].append(xeb_score(p, low_degree_sampler(p, n, k)))
        row = {"n": n, "instances": count, "lp_instances": n_lp,
               "fs_bound_1": 1 + low_degree_spoofing_bound(n, 1), "fs_bound_2": 1 + low_degree_spoofing_bound(n, 2),
               "H_2^n": harmonic_number(N), "n_ln2_plus_gamma": n * math.log(2) + 0.5772156649015329}
        for key, v in vals.items():
            row[key] = float(np.mean(v))
            row["se_" + key] = float(np.std(v) / math.sqrt(len(v)))
        row["sec"] = time.time() - t0
        emit(results, "attacks_full_support", row)


def run_attacks(results, rng):
    """Classical attack study (paper, Section VIII)."""
    from certified_majorana_circuits.crypto.attacks import attack_cost_table, run_attack_suite

    # (a) emulated attacks on continuous-angle C_B, L = 1
    pairs, ps_pairs = [], []
    plan = ((6, 200), (8, 100), (10, 40), (12, 24), (14, 16))
    for n, count in plan:
        fam = CertifiedSamplingFamily(n, n_layers=1, seed=3)
        M = fam.m
        keeps = (0, M // 4, M // 2, 3 * M // 4) if n <= 10 else (0, M // 2, 3 * M // 4)
        sines = (M // 4, M // 2) if n <= 10 else ()
        t0 = time.time()
        rows = [run_attack_suite(fam, fam.sample_instance(rng), keeps=keeps, sines=sines, gaussian=n <= 10,
                                 lp=n <= 12)
                for _ in range(count)]
        mean = {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}
        se = {k: float(np.std([r[k] for r in rows]) / math.sqrt(count)) for k in rows[0]}
        extra = ["gauss_round"] if n <= 10 else []
        for key in [f"round_{t}" for t in keeps] + [f"path_{w}" for w in sines] + ["omission"] + extra:
            pairs.append((n, key, mean["F_" + key], mean["Fpred_" + key]))
        for key in [f"round_{t}" for t in keeps] + [f"path_{w}" for w in sines] + ["omission"]:
            ps_pairs.append((n, key, mean["F_" + key], mean["ps_" + key], se["ps_" + key], mean["PSpred_" + key]))
        row = {"n": n, "M": M, "instances": count, "xquath_threshold_F": 2.0 ** (-n / 2), "sec": time.time() - t0}
        row.update({k: mean[k] for k in mean})
        row.update({"se_" + k: se[k] for k in ("honest", "round_0", "omission", "patch", "marginal_product",
                                               "exact_argmax", "sign", f"ps_round_{M // 2}")})
        emit(results, "attacks_emulated", row)
    # (b) decay laws vs emulation (where the prediction is above the random-overlap floor)
    good = [(n, k, F, Fp) for n, k, F, Fp in pairs if Fp >= 0.05]
    dev = [abs(F - Fp) / Fp for _, _, F, Fp in good]
    emit(results, "attacks_law_validation", {
        "settings": len(good), "mean_rel_dev": float(np.mean(dev)), "max_rel_dev": float(np.max(dev)),
        "points": [[n, k, round(F, 4), round(Fp, 4)] for n, k, F, Fp in good]})
    # (b') post-selection law 1 + F (H_{2^n} - 1) vs emulated argmax scores
    emit(results, "attacks_post_selection_law", {
        "points": [[n, k, round(F, 4), round(ps, 3), round(se_ps, 3), round(pred, 3)]
                   for n, k, F, ps, se_ps, pred in ps_pairs if F >= 0.05]})
    # (c) analytic attack costs vs exact simulation (i.i.d. uniform angles, L = 1)
    for n in (20, 30, 40, 50, 60, 80, 100):
        emit(results, "attacks_cost_table", attack_cost_table(n, L=1, rng=rng))
    # (d) the q = 4 angle grid: half the rotations are exactly Clifford, half T-like
    from certified_majorana_circuits.crypto.attacks import rounding_offsets
    for n, count in ((6, 200), (8, 100), (10, 40), (12, 24)):
        famq = CertifiedSamplingFamily(n, n_layers=1, seed=3, angle_bits=4)
        rows = []
        for _ in range(count):
            inst = famq.sample_instance(rng)
            nT = int(np.sum(np.abs(rounding_offsets(np.asarray(inst.angles).reshape(-1))) > 1e-9))
            r = run_attack_suite(famq, inst, keeps=(0, nT // 2, nT))
            rows.append({"T_like": nT, "round_0": r["round_0"], "F_round_0": r["F_round_0"],
                         "Fpred_round_0": r["Fpred_round_0"], "half_T": r[f"round_{nT // 2}"],
                         "F_half_T": r[f"F_round_{nT // 2}"], "Fpred_half_T": r[f"Fpred_round_{nT // 2}"],
                         "cost_half_T": r[f"cost_round_{nT // 2}"], "all_T": r[f"round_{nT}"],
                         "cost_all_T": r[f"cost_round_{nT}"], "honest": r["honest"]})
        row = {"n": n, "M": famq.m, "instances": count}
        row.update({k: float(np.mean([x[k] for x in rows])) for k in rows[0]})
        emit(results, "attacks_q4_grid", row)
    # (e) tensor-network contraction-order search for one amplitude (needs cotengra)
    try:
        from certified_majorana_circuits.crypto.attacks import tensor_network_search
        import cotengra  # noqa: F401
    except ImportError:
        emit(results, "attacks_tensor_network", {"skipped": "cotengra not installed (pip install cotengra)"})
    else:
        for n in (6, 8, 10):
            fam = CertifiedSamplingFamily(n, n_layers=1, seed=3)
            t0 = time.time()
            r = tensor_network_search(fam, fam.sample_instance(rng), max_repeats=4)
            r["sec"] = time.time() - t0
            emit(results, "attacks_tensor_network", r)
        # the attacker may choose the encoding: ternary tree, with logarithmic Pauli weight
        from certified_majorana_circuits.core import EncodingType
        for n in (6, 8, 10):
            fam = CertifiedSamplingFamily(n, n_layers=1, circuit=RandomKLocalFermionHamiltonian.generate_certified(
                n_modes=n, seed=3, encoding=EncodingType.TERNARY_TREE))
            t0 = time.time()
            r = tensor_network_search(fam, fam.sample_instance(np.random.default_rng([SEED, 13, n])), max_repeats=4)
            r.update({"encoding": "ternary_tree", "sec": time.time() - t0})
            emit(results, "attacks_tensor_network_ternary_tree", r)
        for n in ((8, 10) if SLOW else ()):
            fam = CertifiedSamplingFamily(n, n_layers=1, seed=3)
            t0 = time.time()
            r = tensor_network_search(fam, fam.sample_instance(np.random.default_rng([SEED, 10, n])),
                                      max_repeats=128, methods=("greedy", "labels"), reconfigure=True)
            r.update({"trials": 128, "sec": time.time() - t0})
            emit(results, "attacks_tensor_network_long", r)
    run_full_support(results)
    # (g) Remark 41 of the paper: Majorana / Pauli propagation. Exact weight of the Heisenberg
    # operator U^dag Z_q U on short Majorana monomials / low-weight Paulis, and the best
    # adaptive K-sparse capture, vs a Haar-random reference V^dag Z_q V.
    from certified_majorana_circuits.crypto.attacks import (
        heisenberg_weight_profile, majorana_length_table, operator_weight_profile)
    from certified_majorana_circuits.utils.helpers import haar_random_unitary
    rng_g = np.random.default_rng([SEED, 7])
    for n, count in ((6, 40), (8, 20), (10, 6)):
        fam = CertifiedSamplingFamily(n, n_layers=1, seed=3)
        tab = majorana_length_table(fam)
        Ks = (n ** 2, n ** 3, n ** 4)
        t0 = time.time()
        prof, haar = [], []
        for _ in range(count):
            S = 1 << int(rng_g.integers(n))
            prof.append(heisenberg_weight_profile(fam, fam.sample_instance(rng_g), S, tab, top_k=Ks))
            V = haar_random_unitary(n, seed=int(rng_g.integers(2 ** 31)))
            zdiag = 1.0 - 2.0 * np.array([bin(x & S).count("1") & 1 for x in range(2 ** n)])
            haar.append(operator_weight_profile(V.conj().T @ (zdiag[:, None] * V), tab, top_k=Ks))
        cl = prof[0]["count_length"] / (4 ** n - 1)
        cw = prof[0]["count_weight"] / (4 ** n - 1)
        row = {"n": n, "instances": count, "M": fam.m}
        for l in (2, 4, 6):
            row[f"majorana_len_le{l}"] = float(np.mean([p["by_length"][:l + 1].sum() for p in prof]))
            row[f"haar_majorana_len_le{l}"] = float(cl[:l + 1].sum())
        for w in (1, 2, 3):
            row[f"pauli_wt_le{w}"] = float(np.mean([p["by_weight"][:w + 1].sum() for p in prof]))
            row[f"haar_pauli_wt_le{w}"] = float(cw[:w + 1].sum())
        for i, K in enumerate(Ks):
            row[f"top{K}"] = float(np.mean([p["top_k"][i] for p in prof]))
            row[f"haar_top{K}"] = float(np.mean([h["top_k"][i] for h in haar]))
        row["sec"] = time.time() - t0
        emit(results, "attacks_heisenberg_weight", row)
    # (g') every Pauli string is moved by many gates: the smallest number of generators of a layer
    # that anticommute with a non-identity string
    from certified_majorana_circuits.validation.anticoncentration import symplectic_generators
    for n in (6, 8, 10):
        gens = symplectic_generators(CertifiedSamplingFamily(n, n_layers=1, seed=3).circuit)
        s = np.arange(4 ** n, dtype=np.int64)
        xs, zs = s >> n, s & ((1 << n) - 1)
        cnt = sum((np.bitwise_count((xs & gz) ^ (zs & gx)) & 1).astype(np.int32) for gx, gz in gens)
        emit(results, "attacks_anticommuting", {"n": n, "M": len(gens), "min_anticommuting": int(cnt[1:].min())})
    # (h) effect of the gate order on exact simulation (L = 1)
    import itertools

    from certified_majorana_circuits.crypto.attacks import early_fixing_saving_bits
    for n in (8, 12, 20, 30, 60, 80, 100):
        sets = [s for k in (3, 4) for s in itertools.combinations(range(n), k)]
        rnd = [early_fixing_saving_bits([sets[i] for i in np.random.default_rng([SEED, 11, n, t]).permutation(len(sets))], n)
               for t in range(5)]
        emit(results, "attacks_gate_order", {"n": n, "lexicographic_saving_bits": early_fixing_saving_bits(sets, n),
                                             "random_saving_bits_max_of_5": max(rnd)})


def run_encodings(results, rng):
    """Encoding invariance (paper, Appendix E)."""
    from certified_majorana_circuits.circuits import FermiHubbardHVA
    from certified_majorana_circuits.core import EncodingType

    encs = [EncodingType.JORDAN_WIGNER, EncodingType.BRAVYI_KITAEV, EncodingType.PARITY, EncodingType.TERNARY_TREE]
    for name, c in (("hubbard_n4", FermiHubbardHVA(n_sites=2, n_layers=2, U=8.0)),
                    ("family_b_n5", RandomKLocalFermionHamiltonian(n_modes=5, n_layers=1, seed=3))):
        params = np.random.default_rng([SEED, 12]).uniform(0, 2 * np.pi, size=c.get_parameter_count())
        res = c.verify_gauge_invariance(c.get_reference_state(), encs, parameters=params)
        for enc, v in res.items():
            emit(results, "encodings", {"circuit": name, "encoding": enc.value, **v})


def desc_state(desc):
    from certified_majorana_circuits.core import stabilizer_statevector

    return stabilizer_statevector(desc)


def run_dla(results, rng):
    """Family-B Lie-algebra checks (paper, Sections III and IV)."""
    import itertools
    from math import comb

    from certified_majorana_circuits.circuits import FermiHubbardHVA
    from certified_majorana_circuits.core import compute_dla_dimension, compute_m2, pauli_sum_to_dense
    from certified_majorana_circuits.utils.helpers import haar_random_unitary

    # (a) n = 4 mixed-degree instances are sub-maximal and the certificate declines all of them
    dims, declined = [], 0
    for seed in range(20):
        c = RandomKLocalFermionHamiltonian(n_modes=4, n_layers=1, seed=seed)
        dims.append(c.verify_dla_su()[1])
        declined += int(not c.certify_full_dla()[0])
    emit(results, "dla_n4_sweep", {"seeds": 20, "dim_min": min(dims), "dim_max": max(dims),
                                   "distinct_dims": sorted(set(dims)), "certificate_declined": declined})
    # (a') fullness over the seeds of the certificate survey
    for n in (5, 6):
        bad = {}
        for seed in range(40):
            full, dim = RandomKLocalFermionHamiltonian(n_modes=n, n_layers=1, seed=seed).verify_dla_su()
            if not full:
                bad[str(seed)] = dim
        emit(results, "dla_fullness_sweep", {"n": n, "seeds": 40, "not_full": bad})
    # (a'') single degrees at n = 6
    for k in (3, 4):
        dim = RandomKLocalFermionHamiltonian(n_modes=6, k_local=k, n_layers=1, seed=1).verify_dla_su()[1]
        emit(results, "dla_single_degree", {"n": 6, "k": k, "dim": dim})
    # (b) certification acceptance at n = 5, 6 (six seeds each); fallback = truncated closure used
    acc, fallback = 0, 0
    for n in (5, 6):
        for seed in range(6):
            ok, info = RandomKLocalFermionHamiltonian(n_modes=n, n_layers=1, seed=seed).certify_full_dla()
            acc += int(ok)
            fallback += int(ok and "truncation_cap" in info)
    emit(results, "dla_certification", {"instances": 12, "accepted": acc, "via_fallback": fallback})
    # (c) spreading lemma: direct triple-triple edge coverage of distinct-mode vertex pairs
    for n in (6, 8):
        cov = []
        for seed in range(20):
            c = RandomKLocalFermionHamiltonian(n_modes=n, n_layers=1, seed=seed)
            triples = [m for s, m in c._majorana_meta if len(s) == 3]
            buckets = {}
            for m3 in triples:
                bits = [1 << i for i in range(2 * n) if m3 >> i & 1]
                for b in bits:
                    buckets.setdefault(m3 ^ b, []).append(b)
            edges = {a | b for lst in buckets.values() for a, b in itertools.combinations(lst, 2)}
            cov.append(len(edges) / (comb(n, 2) * 4))
        emit(results, "dla_spreading", {"n": n, "seeds": 20, "coverage_mean": float(np.mean(cov)),
                                        "formula": 1 - (15 / 16) ** comb(n - 2, 2)})
    # (c') exact sparse closure: mixed-degree Family B reaches the full su(2^n) (n = 8: ~10 min, --slow)
    for n in ((5, 6, 7, 8) if SLOW else (5, 6, 7)):
        t0 = time.time()
        full, dim = RandomKLocalFermionHamiltonian(n_modes=n, n_layers=1, seed=1).verify_dla_su()
        emit(results, "dla_full_dla", {"n": n, "dim": dim, "full_su": full, "sec": time.time() - t0})
    # (c'') Hubbard ansatz: traceless generators, one parameter per spin or a common one
    # (charge-sector method; n = 8 takes ~10 min, --slow)
    for sites in ((2, 3, 4) if SLOW else (2, 3)):
        h = FermiHubbardHVA(n_sites=sites, n_layers=1)
        built = [{k: v for k, v in g.items() if k != (0, 0)} for g in h.build_grouped_generators()]
        t0 = time.time()
        h.build_grouped_generators = lambda gens=built: gens
        row = {"n": 2 * sites, "dim": h.compute_dla_dimension_charge_sector(),
               "bound": FermiHubbardHVA.symmetry_dla_upper_bound(sites)}
        if sites < 4:
            hop = 2 * (sites - 1)
            common = [{k: built[i].get(k, 0) + built[i + 1].get(k, 0) for k in {**built[i], **built[i + 1]}}
                      for i in range(0, hop, 2)] + built[hop:]
            h.build_grouped_generators = lambda gens=common: gens
            row["dim_common_spin_parameter"] = h.compute_dla_dimension_charge_sector()
        row["sec"] = time.time() - t0
        emit(results, "dla_hubbard", row)
    # (d) dim(g) is invariant under a random NON-Clifford unitary; M2 is not
    h = FermiHubbardHVA(n_sites=2, n_layers=1)
    gens = [pauli_sum_to_dense(g, 4) for g in h.build_grouped_generators()]
    V = haar_random_unitary(4, seed=7)
    ref = h.get_reference_state()
    emit(results, "dla_non_clifford", {
        "dim_before": compute_dla_dimension(4, [1j * G for G in gens]),
        "dim_after": compute_dla_dimension(4, [1j * V @ G @ V.conj().T for G in gens]),
        "m2_reference": compute_m2(ref, 4), "m2_conjugated": compute_m2(V @ ref, 4)})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="+", choices=SECTIONS + ("dla",), default=list(SECTIONS))
    ap.add_argument("--json", default=None, help="also write all results to this JSON file")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--slow", action="store_true",
                    help="also run the long computations of the chain, attacks and dla sections")
    args = ap.parse_args(argv)
    global SLOW, SEED
    SLOW = args.slow
    SEED = args.seed
    rng = np.random.default_rng(args.seed)
    results = {}
    runners = {"chain": run_chain, "moments": run_moments, "encodings": run_encodings, "spectrum": run_spectrum, "universality": run_universality,
               "xhog": run_xhog, "transvection": run_transvection, "w2a": run_w2a, "attacks": run_attacks,
               "dla": run_dla}
    for name in SECTIONS + ("dla",):
        if name in args.only:
            # xhog and transvection share one stream and should be run together (the
            # default); the results of the other sections do not depend on what ran before.
            section_rng = np.random.default_rng(args.seed) if name in ("w2a", "attacks") else rng
            runners[name](results, section_rng)
            if args.json:
                with open(args.json, "w") as fh:
                    json.dump(results, fh, indent=1)
    print("DONE", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
