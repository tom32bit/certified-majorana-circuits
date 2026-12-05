# Certified Majorana Random Circuits: Universality, Anticoncentration, and One-Way Puzzles

## Finalized research documentation — crypto layer repaired (v5.5)

---

**Authors (Proposed):** Abdullah Al Shafin, S.M. Yousuf Iqbal Tomal  
**Affiliation:** Department of Computer Science and Engineering, BRAC University, Dhaka, Bangladesh  
**Document Type:** Full Research Documentation (Version 5.5)  
**Date Prepared:** July 2026; revised December 2026 (v5.0–v5.5)  
**Status (v5.5):** Pre-submission. Proofs are machine-checked where possible (§11.3), and the findings of an internal review of C1, C2, W2A and the attack study are fixed in v5.5. The crypto layer was repaired after a full audit (§1, Version 5.0 correction). **Proved:** symmetry classification (§7.4); constructive DLA certificate ⇒ certified poly-depth universality and worst-case #P-hardness (Proposition U, §7.7); exact anticoncentration of the certified sampling family `𝒞_B` (Proposition AC, §7.2); correctness of the k-circuit XHOG puzzle and its reduction to XQUATH (Theorem C1); the Khurana–Tomer instantiation (Theorem C2, conditional on Conjecture AH + `P^#P ⊄ (io)BQP/qpoly`); the collision identity (Theorem D1′, §7.3); **new in v5.1:** average-case `#P`-hardness of exact computation and of computation to additive error `2^{−O(M log M)}` for `𝒞_B`, via a Cayley-path worst-to-average reduction (Theorem W2A, Corollary W2A-R, §7.2). **New in v5.2–v5.5:** classical attack study (O6, first full pass; Proposition FS and Remark MP; exact simulation with post-selection is the best known attack, so 128-bit security needs `n ≈ 100`, §7.2) and an internal audit of Theorems C1, C2 and W2A that corrected the explicit Construction C2 (§11.3). **Open:** O1, O3–O9 (§11.1); O2 was closed in v5.1. **Withdrawn:** the gauge-floor security argument, gauge-robustness as a security property, 2-design ⇒ PRU, and the bit-security tables.

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Authors' Prior Work](#2-authors-prior-work)
3. [Foundational Paper: The Encoding Gauge](#3-foundational-paper-the-encoding-gauge)
   - 3.1 [Core Result Overview](#31-core-result-overview)
   - 3.2 [Key Definitions and Formalism](#32-key-definitions-and-formalism)
   - 3.3 [Central Lemmas and Propositions](#33-central-lemmas-and-propositions)
   - 3.4 [Numerical Validation](#34-numerical-validation)
4. [The Framing Decision: Quantum Cryptography, Not PQC](#4-the-framing-decision-quantum-cryptography-not-pqc)
   - 4.1 [Why the Construction is a Quantum-Native Primitive](#41-why-the-construction-is-a-quantum-native-primitive)
   - 4.2 [The One-Way Puzzle / Quantum-Advantage Framework (revised, v5.0)](#42-the-one-way-puzzle--quantum-advantage-framework-revised-v50)
   - 4.3 [The Correct Adversary Model (revised, v5.0)](#43-the-correct-adversary-model-revised-v50)
   - 4.4 [What Changes and What Does Not (v5.0)](#44-what-changes-and-what-does-not-v50)
5. [The Research Gap](#5-the-research-gap)
   - 5.1 [What the Encoding Gauge Paper Establishes](#51-what-the-encoding-gauge-paper-establishes)
   - 5.2 [What Quantum Cryptography Currently Has (updated, v5.0)](#52-what-quantum-cryptography-currently-has-updated-v50)
   - 5.3 [The Missing Bridge (v5.0)](#53-the-missing-bridge-v50)
6. [The Proposed Research Idea (revised, v5.0)](#6-the-proposed-research-idea-revised-v50)
   - 6.1 [Full Title](#61-full-title)
   - 6.2 [Abstract](#62-abstract)
   - 6.3 [Core Thesis (v5.0)](#63-core-thesis-v50)
   - 6.4 [The Key Observations (v5.0)](#64-the-key-observations-v50)
7. [Technical Contributions in Detail](#7-technical-contributions-in-detail)
   - 7.1 [Contribution 1 (revised, v5.0): What Gauge Invariance Does — and Does Not — Buy Cryptographically](#71-contribution-1-revised-v50-what-gauge-invariance-does--and-does-not--buy-cryptographically)
   - 7.2 [Contribution 2 (repaired, v5.0): One-Way Puzzles from Certified Majorana Circuits](#72-contribution-2-repaired-v50-one-way-puzzles-from-certified-majorana-circuits)
   - 7.3 [Contribution 3 (revised, v5.0): Pseudorandom Unitaries (Conjecture) and Design/Anticoncentration Theory](#73-contribution-3-revised-v50-pseudorandom-unitaries-conjecture-and-designanticoncentration-theory)
   - 7.4 [Contribution 4: Explicit Circuit Family Construction and Symmetry Classification](#74-contribution-4-explicit-circuit-family-construction-and-symmetry-classification)
   - 7.5 [Contribution 5 (reframed, v5.0): Positioning in MicroCrypt — Independence from OWFs and LWE](#75-contribution-5-reframed-v50-positioning-in-microcrypt--independence-from-owfs-and-lwe)
   - 7.6 [Contribution 6: A Sparse Lie-Closure Algorithm for Grouped Generators](#76-contribution-6-a-sparse-lie-closure-algorithm-for-grouped-generators)
   - 7.7 [Contribution 7 (extended, v5.0): Constructive DLA Certification — Certified Keygen and Certified Universality](#77-contribution-7-extended-v50-constructive-dla-certification--certified-keygen-and-certified-universality)
8. [Literature Pre-Emption Analysis](#8-literature-pre-emption-analysis)
   - 8.1 [Search Methodology](#81-search-methodology)
   - 8.2 [Closest Existing Works and Separation Analysis](#82-closest-existing-works-and-separation-analysis)
   - 8.3 [Non-Overlap Summary Table (revised, v5.0)](#83-non-overlap-summary-table-revised-v50)
   - 8.4 [Final Novelty Verdict (revised, v5.0)](#84-final-novelty-verdict-revised-v50)
9. [What Is Novel (revised, v5.0)](#9-what-is-novel-revised-v50)
10. [Why This Is Impactful (revised, v5.0)](#10-why-this-is-impactful-revised-v50)
11. [Status of Results and Verification (revised, v5.0)](#11-status-of-results-and-verification-revised-v50)
   - 11.1 [Mathematical Status](#111-mathematical-status)
   - 11.2 [Computational Status (v5.0)](#112-computational-status-v50)
   - 11.3 [Internal Audit of Theorems C1, C2 and W2A (v5.2)](#113-internal-audit-of-theorems-c1-c2-and-w2a-v52)
12. [Glossary of Key Terms (revised, v5.0)](#12-glossary-of-key-terms-revised-v50)
13. [References and Cited Literature](#13-references-and-cited-literature)

---

## 1. Executive Summary

This document is the finalized research plan for a novel contribution to **quantum cryptography** that emerges directly from the authors' existing paper, *"The Encoding Gauge of Fermionic Variational Quantum Algorithms: Classical Simulability is Relative, Trainability is Invariant."*

The existing paper proves a central dichotomy: certain quantum resources — specifically the **dynamical Lie algebra (DLA) dimension** `dim(𝔤)` and the **non-stabilizerness (magic)** `M₂` — are **gauge-invariant** under the encoding orbit of fermion-to-qubit mappings. No change of representation (Jordan-Wigner, Bravyi-Kitaev, ternary tree encodings, etc.) can alter these quantities. They control the encoding-optimized cost of the known classical simulators (Proposition 1), so large values are necessary for classical hardness but do not prove it (§3.3).

The program began from the idea that **these gauge-invariant resources could serve as the foundation for quantum cryptographic security**, with immunity to re-encoding ("gauge-robustness") as a new security property. Version 5.0 withdraws both readings: large invariants do not imply classical hardness (§3.3), and robustness to efficient re-encodings is automatic for every primitive secure against efficient adversaries (Proposition R). The proposed paper builds on what survives. The certified Majorana random-circuit family `𝒞_B` has proved anticoncentration, certified polynomial-depth universality and average-case `#P`-hardness of exact and near-exact computation, and it carries two one-way puzzles whose security reduces to named assumptions of standard form (§7.2). The gauge results enter as the encoding-invariance of the certificates and of the assumption statements (§7.1).

### Key Correction (Version 5.0): The Cryptographic Layer Is Repaired

A full audit of Version 4.4 (2026-11-30) found that, although the physics and the certification machinery were sound, the cryptographic claims did not follow from the stated results. Version 5.0 repairs the cryptographic layer. Every security claim is now either a proved statement or a proved reduction to an explicitly named assumption of standard form, and claims that cannot be repaired are withdrawn or downgraded to conjectures.

| # | v4.4 claim | Problem | v5.0 repair |
|---|---|---|---|
| 1 | Classical-adversary security proved from the gauge floor (§7.2) | Proposition 1 bounds the cost of the *known* simulators from above; large `dim(𝔤)` and `M₂` are **necessary** for hardness, not sufficient. Counterexample: depth-2 brickwork circuits with T gates have full DLA and `M₂ = Θ(n)` yet are MPS-simulable. The reduction's "classical" simulator also ran the quantum circuit | Gauge floor repositioned as a necessary-condition filter (§7.1). Classical security now reduces to XQUATH (Theorem C1) |
| 2 | Single-sample / empirical-TV one-way puzzle | Correctness fails (a re-run reproduces `m` with probability ≈ `2/2ⁿ`: measured 0.078 at `n=5`, 0.031 at `n=6`); the identity key `θ′ = 0` trivially verifies; polynomially many samples cannot separate anticoncentrated distributions | Two corrected constructions on the certified family `𝒞_B`: the k-circuit XHOG puzzle (correctness **proved**; classical security ⇐ XQUATH) and the Khurana–Tomer next-bit puzzle (quantum security ⇐ one standard-form conjecture) (§7.2) |
| 3 | "Gauge-robustness" as a new security property | Every efficient adversary can apply a Clifford re-encoding itself (Proposition R); v4.4's own PRU proof never used the family | Withdrawn as a security novelty; what survives is the encoding-invariance of the certificates and of the assumption statements (§7.1) |
| 4 | 2-design ⇒ PRU; "`Ω(2^{n/2})`, 128-bit quantum security at `n≈256`" | The Clifford group is a 3-design yet efficiently distinguishable from Haar; the `n/2` bound had no derivation | PRU security stated as Conjecture PRU; PRUs from OWFs (Ma–Huang; Metger–Poremba–Sinha–Yuen; Schuster–Haferkamp–Huang) acknowledged; all bit-security numbers removed (§7.3) |
| 5 | "≥3-bit angle grid: zero discretization loss" (Lemma D3) | `{kπ/4}` rotations are all Clifford, so that ensemble is classically simulable (verified: `M₂ = 0` exactly), and Theorem D2's density fails there | `q ≥ 4` required and enforced in code (§7.2, §7.3) |

Further corrections: (a) the code's "Bravyi-Kitaev" encoding violated the canonical anticommutation relations and its parity/ternary-tree encodings were identical to Jordan-Wigner, so the earlier "invariant in four encodings" numerics were conjugations by arbitrary CNOT networks. All four encodings are now correct (CAR-checked), and invariance is verified by rebuilding circuits natively in each encoding (§7.4.3). (b) Theorems D1–D4′ describe the unit-phase ensemble, while the code used Gaussian couplings; the crypto layer now uses the unit-phase ensemble. (c) Theorem D4′'s Lemma C is unproven, so D4′ is downgraded to a conditional statement. (d) v4.4's status "**no formally open problems remain**" is withdrawn; the open items are listed in §11.1.

**What the repaired layer establishes:**
- **Proved:** exact anticoncentration of `𝒞_B` (random stabilizer input; Proposition AC); certified poly-depth universality and worst-case `#P`-hardness (Proposition U); average-case `#P`-hardness of exact and `2^{−O(M log M)}`-approximate computation (Theorem W2A, Corollary W2A-R; v5.1); samplers with fixed low-degree Fourier support fail (Proposition FS; v5.2; scope corrected in v5.5); correctness of the XHOG puzzle; the collision identity for uniform-phase Pauli-rotation ensembles (Theorem D1′).
- **Proved reductions to named assumptions:** classical security ⇐ XQUATH(𝒞_B) (Theorem C1), which yields inefficient-verifier proofs of quantumness; quantum security ⇐ Conjecture AH(𝒞_B) + `P^#P ⊄ (io)BQP/qpoly` via Khurana–Tomer (Theorem C2), which yields one-way puzzles and quantum bit commitments without one-way functions.
- **Conjectures:** AH(𝒞_B), XQUATH(𝒞_B), AC-native, PRU(𝒞_B); NAH(𝒞_B) only for the simplified native next-bit puzzle (§7.2, v5.2).

The Version 3.0 and 4.0 corrections below are kept for the record. Where they conflict with Version 5.0 (notably the gauge-floor security argument, the family division of labour, and the 2-design/PRU claims), Version 5.0 governs.

### Key Correction (Version 3.0): Symmetry Resolves the DLA, and It Changes the Division of Labor Between the Two Circuit Families

Full numerical verification (reported in this version, §7.4) established that **the two circuit families play structurally different, not interchangeable, roles**:

- **Fermi-Hubbard HVA (Family A).** Its hopping and interaction generators conserve total spin-up and spin-down particle number *separately* (proved, §7.4.1). Consequently its DLA is confined to a symmetry sector and is **provably not** the full `su(2ⁿ)`, at any system size. Exact computation (using a new grouped-generator Lie-closure algorithm, §7.6, since each generator here is a *sum* of several Pauli terms sharing one circuit parameter — the individual-Pauli-term count used in earlier analysis measures a different, larger quantity than the physical DLA) gives `dim(𝔤) = 24` at `n=4` and `343` at `n=6`, against a proved upper bound of `35` and `399` respectively. The bound itself remains **exponential** in `n` (`~4ⁿ/(πL)`), so Family A remains a viable **classical**-hardness witness — but it cannot support the full-space 2-design / PRU construction, at any depth.
- **Random k-local (Family B, SYK-type).** A *single* Majorana-monomial degree `k` is confined the same way (fermion parity `Π = Z^{⊗n}` is conserved when `k` is even, and a related — numerically similar but not identical — confinement occurs for a single odd `k`). **Mixing an odd and an even degree** (the family is redefined here to draw monomials from `k ∈ {3,4}` by default, rather than a single fixed `k`) breaks the parity superselection; exact numerical verification confirms `dim(𝔤) = 4ⁿ − 1` (the full `su(2ⁿ)`) **exactly** at `n = 5, 6, 7, 8` — four independent, exact confirmations at every size where the family has enough distinct monomials to be well-defined.

**Practical consequence for the theory built on top:** the one-wayness construction's *classical*-adversary security argument (gauge floor) is available to both families; its *full quantum-adversary* argument and the entire PRU construction (both require `dim(𝔤) = su(2ⁿ)`) are available **only** to Family B. Every claim in this document that depends on `dim(𝔤) = su(2ⁿ)` is now stated with this family qualification, and every numerical claim is backed by an exact reproducible computation (§7.4, §7.6), not a conjecture.

### Key Correction (Version 4.0): The One-Wayness Claim is Re-Grounded in a Non-Relativized Reduction

A literature review conducted after Version 3.0 (undertaken specifically to close Contribution 2's classical-vs-quantum reduction gap) found that **Kretschmer-Qian-Tal (STOC 2025)** [Ref. 45] — the paper Version 3.0 used as its "primary framework reference" for the quantum-computable one-way function (QC-OWF) construction — proves its results entirely by **oracle relativization**: a classical oracle relative to which `P = NP` and QC-OWFs simultaneously exist, using a bespoke Forrelation/AC⁰-sensitivity argument with no concrete circuit family. This is a legitimate and important existence result, but it provides **no reusable reduction template** ("simulation-hardness implies inversion-hardness") that a concrete construction like ours can adapt. Version 3.0 did not distinguish "QC-OWFs are a well-studied object" from "Kretschmer-Qian-Tal's proof technique transfers to our setting" — it does not.

The one-wayness claim is therefore **re-grounded** in a different, non-relativized paper already cited in Version 3.0 for a different purpose: **Khurana & Tomer, "Founding Quantum Cryptography on Quantum Advantage, or, Towards Cryptography from #P-Hardness"** (arXiv:2409.15248, STOC 2025) [Ref. 43]. That paper builds **one-way puzzles (OWPuzzs)** and quantum bit commitments from the *concrete, unrelativized* assumption `P^#P ⊄ (io)BQP/qpoly`, shown equivalent to the hardness of approximating output probabilities of random quantum circuits / BosonSampling / Random Circuit Sampling / IQP sampling — the same species of claim (classical hardness of approximating a circuit's output statistics) that this paper's own gauge floor (Proposition 1) already makes. Their reduction additionally *contains* the worst-case-to-average-case step (a polynomial-interpolation argument in the Aaronson-Arkhipov / Bouland-Fefferman-Nirkhe-Vazirani lineage), which was previously an independent, unaddressed open item in this document (§7.1, §11.1).

**What this changes:** the target cryptographic primitive for Contribution 2 is now a **one-way puzzle** (Khurana-Tomer / Khurana-Tomer 2024 definition), not a QC-OWF in the Kretschmer-Qian-Tal sense — a weaker, but rigorously groundable, primitive. This is a genuine trade of claim strength for actual provability, consistent with this document's overall priority (correct and honest over impressive-sounding). Kretschmer-Qian-Tal's QC-OWF is retained as related work and a possible future strengthening, not the load-bearing definition. **What remains open, and is now the single unified technical target** (subsuming what were three separate open items — the one-wayness reduction gap, the PRU/2-design depth bound, and the worst-case-to-average-case reduction): verifying that our circuit family's output-probability-approximation problem satisfies the anticoncentration / polynomial-interpolation structure that the Khurana-Tomer reduction requires, which — by the same logic that ties 2-design formation to `dim(𝔤)=su(2ⁿ)` — is expected to hold for Family B and not for Family A. Two independent, converging (but not yet used as primary) literature results support this general direction: Fefferman, Ghosh, Sinha & Yuen (arXiv:2504.15343, 2025) construct one-way *state* generators from a "no-learning" hardness conjecture on random circuits via a concrete (non-oracle) protocol; Hiroka, Hsieh & Morimae (arXiv:2507.01292, 2025) prove OWPuzzs exist iff proper quantum distribution learning is hard on average, a constructive black-box equivalence. Both corroborate that state/distribution-learning hardness — exactly what the gauge floor is about — is the right kind of assumption for a VQA-circuit-based one-wayness claim, even though Khurana-Tomer's concrete #P-hardness route is adopted as primary here for being the least reliant on a freshly-invented conjecture.

### Contributions of the Proposed Paper (v5.0)

1. **Symmetry classification of two fermionic circuit families** (exact, unchanged). Fermi-Hubbard HVA is confined by spin-resolved charge conservation (`dim 𝔤 = 24/343/4658` of a proved bound `35/399/4899` at `n=4/6/8`). A single Majorana degree is confined by fermion parity; mixed odd+even degree reaches `su(2ⁿ)`.
2. **Constructive DLA certification** (§7.7). A sound polynomial-time certificate of full `su(2ⁿ)` drives certified key generation, and the certificate is a *compiler*: with compile costs bounded at key generation (v5.5), every certified instance is universal at polynomial depth with angles in `{kπ/8}`, giving worst-case `#P`-hardness (Proposition U). A Cayley-path worst-to-average reduction lifts this to average-case `#P`-hardness of exact and `2^{−O(M log M)}`-approximate computation on `𝒞_B` (Theorem W2A, Corollary W2A-R; v5.1).
3. **The certified Majorana sampling family `𝒞_B` with proved anticoncentration** (Proposition AC), plus the **collision identity** (Theorem D1′). The identity makes anticoncentration of any uniform-phase Pauli-rotation ensemble classically estimable far beyond statevector sizes; numerics reach `n = 48`.
4. **Two one-way puzzles on `𝒞_B`** (§7.2):
   - **Construction C1 (k-circuit XHOG):** correctness proved; classical security ⇐ XQUATH (Theorem C1); yields inefficient-verifier proofs of quantumness.
   - **Construction C2 (Khurana–Tomer next-bit):** quantum security ⇐ Conjecture AH + `P^#P ⊄ (io)BQP/qpoly` (Theorem C2); yields quantum bit commitments without one-way functions.
5. **MicroCrypt positioning** (§7.5). The constructions use no one-way functions. Security against NP-oracle adversaries is not claimed: Khurana–Tomer remark on it only informally (§7.2).
6. **Algorithms.** A sparse Lie closure for grouped generators, and a charge-sector-decomposed closure (exact `n=8` Hubbard DLA).
7. **Correct, CAR-verified encodings and genuine gauge-invariance checks** (§7.4.3). Circuits are rebuilt natively per encoding, which makes precise the sense in which the assumptions are representation-independent.

PRUs appear only as Conjecture PRU (§7.3). "Gauge-robustness" is no longer claimed as a security property (Proposition R).

---

## 2. Authors' Prior Work

| Title | Year | Venue |
|---|---|---|
| Quantum-enhanced attention mechanism in NLP | 2025 | arXiv:2501.15630 |
| Quantum convolutional neural network | 2024 | arXiv:2410.16344 |
| Quantum Token Obfuscation via Superposition | 2024 | arXiv:2411.01252 |
| Geometric Latent Space Tomography | 2025 | arXiv:2512.15801 |
| The Encoding Gauge of Fermionic VQAs | (in progress) | Preprint |

The present work draws on three of these strands:
- **Quantum computing and VQA theory:** the encoding-gauge paper (§3) and the VQA/QCNN work;
- **Quantum cryptography:** quantum token obfuscation (arXiv:2411.01252);
- **Quantum resource theory:** the magic and DLA theory of the encoding-gauge paper.

---

## 3. Foundational Paper: The Encoding Gauge

### 3.1 Core Result Overview

The paper *"The Encoding Gauge of Fermionic Variational Quantum Algorithms: Classical Simulability is Relative, Trainability is Invariant"* proves that for fermionic VQAs:

> **Simulability is not an intrinsic property of the circuit. It depends on the fermion-to-qubit encoding chosen.**

The central result classifies quantum computational resources into two classes under the encoding gauge:

| Class | Resources | Behavior under encoding change |
|---|---|---|
| **Gauge-covariant** | Pauli weight `W`, causal-cone width `ν` | Change when encoding changes |
| **Gauge-invariant** | DLA dimension `dim(𝔤)`, non-stabilizerness `M₂` | Unchanged under any encoding |

**Cryptographic reading (corrected, v5.0):** Representation-independent hardness *requires* large `dim(𝔤)` AND large `M₂` (necessary conditions), and no re-encoding can reduce these quantities. They are therefore the right *certification targets*. They are not a lower bound on simulation cost: see §7.1 for what they do and do not imply. (§7.4 adds a second axis: how much of the maximum `dim(𝔤)` an ansatz's symmetries permit.)

### 3.2 Key Definitions and Formalism

#### Fermion-to-Qubit Encodings

A **fermion-to-qubit encoding** on `n` modes is a faithful `*`-isomorphism of the fermionic operator algebra onto `n`-qubit operators. The standard family:

- **Jordan-Wigner (JW):** Majorana operators map to Pauli strings of weight `O(n)`
- **Bravyi-Kitaev (BK):** Weight reduced to `O(log n)`
- **Bravyi-Kitaev tree:** Logarithmic weight
- **Parity encoding:** Weight `O(n)`
- **Ternary tree:** Weight-optimal, `O(log n)`

Each encoding is determined by an invertible linear map over GF(2), realized by a CNOT network. Any two encodings `E`, `E'` satisfy:

```
E'(·) = C E(·) C†
```

for some Clifford unitary `C`. The set of all such encodings forms a **Clifford-equivalence class**: the **encoding gauge**.

#### The Four Simulability Resources

**Pauli Weight `W`:** For a Pauli string `P ∈ 𝒫ₙ`, the weight `|P|` counts non-identity tensor factors. Truncated Pauli propagation simulation cost scales as `n^{O(W)}`.

**Causal-Cone Width `ν`:** The width of the backward causal cone of an observable. Light-cone contraction simulation costs `2^{O(ν)}`.

**Dynamical Lie Algebra Dimension `dim(𝔤)`:** For ansatz `U(θ) = ∏ₖ e^{-iθₖHₖ}`:
```
𝔤 = ⟨iH₁, ..., iHK⟩_Lie
```
Lie-algebraic simulation costs `poly(dim(𝔤))`. Here `Hₖ` is the (possibly multi-term) Hermitian generator that shares parameter `θₖ` — the DLA is generated by these `Hₖ` as indivisible units, not by their individual Pauli-term summands (a distinction that matters when `Hₖ` is a genuine sum, as in the Fermi-Hubbard HVA; see §7.4 and §7.6).

**Non-Stabilizerness (Magic) `M₂`:** Second stabilizer Rényi entropy of pure state `|ψ⟩`:
```
M₂(|ψ⟩) = −log₂ [ 2^{−n} Σ_{P ∈ 𝒫ₙ} ⟨ψ|P|ψ⟩⁴ ]
```
Vanishes on stabilizer states. Stabilizer-rank simulation costs `2^{O(M₂)}`.

**Truncation Weight `W*`:** The smallest Pauli weight cutoff at which truncated propagation reproduces expectation values to within tolerance `ε`. Empirically measured simulation cost.

### 3.3 Central Lemmas and Propositions

#### Lemma 1 — Resource Transformation Under the Gauge

*Let `E'(·) = C E(·) C†` for Clifford unitary `C`. Then:*

*(i) DLA dimension is invariant:*
```
dim(C𝔤C†) = dim(𝔤)
```
*(Proof: Clifford conjugation is a Lie-algebra automorphism)*

*(ii) Second stabilizer Rényi entropy is invariant:*
```
M₂(C|ψ⟩) = M₂(|ψ⟩)
```
*(Proof: A Clifford permutes 𝒫ₙ up to sign; sign cancels in the fourth power)*

*(iii) Pauli weight is in general NOT invariant.*
*(Proof: A CNOT staircase carries Z₁ to Z₁Z₂···Zₙ)*

**Numerical status (this document, §7.4.3):** Lemma 1 is re-verified here for *grouped* generators (Family A), via exact dense Clifford conjugation of the true multi-term Hubbard generators — not just for the individual-Pauli-term decomposition, which trivially satisfies phase-agnostic invariance regardless of whether it is the physically meaningful quantity. `dim(𝔤) = 24` is confirmed identical across Jordan-Wigner, Bravyi-Kitaev, parity, and ternary-tree encodings at `n=4`.

#### Proposition 1 — Gauge Floor

*The encoding-optimized simulation cost satisfies:*
```
cost* = min( n^{O(W_opt)}, poly(dim(𝔤)), 2^{O(M₂)} )
```
*Consequently:*

*(i) cost* ≤ min( poly(dim(𝔤)), 2^{O(M₂)} ) — independent of Pauli weight*

*(ii) If cost* is super-polynomial, then dim(𝔤) is super-polynomial AND M₂ is super-logarithmic.*

**Cryptographic reading (corrected, v5.0):** `cost*` is the encoding-optimised cost of the three *known* simulation methods. Statement (i) is an **upper bound** and (ii) gives **necessary** conditions for hardness. The invariants therefore certify that the two invariant-controlled simulators fail in every encoding — a necessary-condition filter. They are **not** a lower bound on classical simulation cost in general: a depth-2 brickwork circuit with T gates has full DLA and `M₂ = Θ(n)` yet is MPS-simulable (§7.1). Versions 1.0–4.4 read Proposition 1 as a lower bound, and every cryptographic claim built on that reading has been withdrawn or repaired (§1, Version 5.0 correction).

#### Lemma 2 — Gauge-Invariance of the Cost Landscape

*For fixed fermionic ansatz, observable, and reference state:*
```
L_E(θ) = L_{E'}(θ)   for every encoding E, E'
```
*Consequently, ∇L and Var_θ[∂ₖL] are exactly gauge-invariant.*

**Meaning:** Trainability is a property of the physics, not the encoding. The same applies to the computational hardness of evaluating the circuit.

### 3.4 Numerical Validation

| Claim | Validation method | Precision achieved |
|---|---|---|
| Encodings are isospectral | Eigenvalue comparison across encodings | `10^{-15}` |
| Physical expectation values identical | Statevector simulation vs. each encoding | `10^{-15}` |
| Pauli weight is gauge-covariant | Computed W for JW, BK, parity up to n=30 | Linear vs. logarithmic separation confirmed |
| `dim(𝔤)` is gauge-invariant | Dense + sparse closure across encodings | Machine precision |
| `M₂` is gauge-invariant | Stabilizer Rényi entropy for each encoding | Machine precision |
| Gradient vector is gauge-invariant | Central finite differences across encodings | `10^{-12}` |
| Barren-plateau variance ratio | Computed over random parameters | Ratio = 1.000 exactly |
| `dim(𝔤) = n² − 1` for free fermions | Sparse Lie closure confirmed to n=24 | Exact integer |

---

## 4. The Framing Decision: Quantum Cryptography, Not PQC

This section explains the single most important structural decision in this paper and why it must be made correctly before any writing begins.

### 4.1 Why the Construction is a Quantum-Native Primitive

The proposed OWF is evaluated by **running a quantum VQA circuit**. The proposed PRU is a **parameterized quantum unitary**. Both require a quantum computer to evaluate. This places them in a precise and well-studied category: **quantum-native cryptographic primitives**, distinct from post-quantum cryptography.

The distinction is not semantic. It determines:
- Which security model applies
- Which adversary is relevant
- Which related work to compare against

**Post-quantum cryptography (PQC):** Functions like matrix-vector multiplication (LWE), code syndrome computation (code-based), or hash evaluation (hash-based). All are evaluated classically. Security is against a quantum adversary who cannot classically simulate the hardness assumption.

**Quantum cryptography (this paper):** Functions evaluated by quantum circuits. Security is against a quantum adversary who cannot invert the quantum computation, even with full quantum resources.

Conflating the two categories produces a security argument that proves classical hardness but claims quantum security — a gap that any reviewer will immediately identify. This version of the document eliminates that gap, and additionally eliminates a second, subtler gap: claiming quantum (2-design) security for a circuit family whose Lie algebra is *proved* not to reach the full unitary group on which that argument depends (§7.4.1).

### 4.2 The One-Way Puzzle / Quantum-Advantage Framework (revised, v5.0)

The framework is the line of work that turns *sampling-based quantum advantage* into cryptography. The following statements are checked against the primary sources; the precise definitions are reproduced in §7.2.

- **One-way puzzles** (Khurana & Tomer, STOC 2024; definitions as in KT arXiv:2409.15248, Definition 4.2). A QPT sampler outputs a classical (puzzle, key) pair. Verification is a Boolean function with **no efficiency requirement**. Correctness holds with overwhelming probability; no QPT adversary with quantum advice finds a valid key except with negligible probability. One-way puzzles imply quantum bit commitments.
- **Distributional one-way puzzles** (KT Definition 4.3) are equivalent to one-way puzzles (Chung, Goldin & Gray, CRYPTO 2024).
- **From quantum advantage to one-way puzzles** (Khurana & Tomer, arXiv:2409.15248, STOC 2025). Suppose a uniformly samplable circuit family satisfies their Definition 5.1: (1) weak anticoncentration — a `1/γ(n)` fraction of pairs (circuit, uniform outcome) has probability `≥ 1/(p(n)·2ⁿ)`; and (2) average-case `#P`-hardness of approximating output probabilities to relative error `1/p(n)`. Then one-way puzzles exist **iff** `P^#P ⊄ (io)BQP/qpoly` (formal Theorem 5.1 hypothesis: `P^#P/qpoly ⊄ ioBQP/qpoly`). Their explicit puzzle (Theorem 5.2) asks the adversary to sample the next output bit given a prefix. The framework is generic: KT state that it captures the conjectures behind RCS, BosonSampling, IQP and DQC. Under `P^#P ⊄ ioBQP^NP` the constructions remain secure against NP-oracle adversaries (KT §1.2).
- **Classical security ⇔ quantum advantage** (Morimae, Shirakawa & Yamakawa, STOC 2025). Classically-secure one-way puzzles — unbounded verifier, uniform PPT adversaries, `(1 − negl)` correctness, inverse-polynomial gap — exist **iff** inefficient-verifier proofs of quantumness (IV-PoQ) exist. No gap amplification is known in the classical setting.
- **XQUATH** (Aaronson & Gunn 2019, Definition 1) and its consequence: no polynomial-time classical algorithm solves XHOG — outputting samples with mean probability `≥ b/2ⁿ` — with probability `> 1/2 + 1/(2b)` (their Theorem 1). Gao et al. (PRX Quantum 2024) give evidence against XQUATH for local `D`-dimensional circuits up to the scrambling depth `~n^{1/D}`. For `𝒞_B`, Theorem C1(ii) sharpens Aaronson–Gunn's threshold to `1/b`.

**Why this is the right home.** Version 4.x used the gauge floor to supply hardness and reached for Khurana–Tomer only for the quantum half. In v5.0 the entire hardness burden is carried by the framework's standard ingredients, instantiated on a certified, physically motivated circuit family:
- anticoncentration (proved for `𝒞_B`);
- worst-case `#P`-hardness (proved for certified instances, via the compiler);
- average-case `#P`-hardness of exact and near-exact computation (proved, Theorem W2A, v5.1);
- one average-case conjecture of standard form, needed only in the approximation regime (relative error `1/poly`).

The gauge-invariant quantities play the supporting role they can actually play (§7.1).

### 4.3 The Correct Adversary Model (revised, v5.0)

**Evaluation:** quantum polynomial time (prepare a stabilizer state, apply `L` layers of Majorana-monomial rotations, measure occupations).

**Adversaries and the corresponding statements:**

| Adversary | Primitive | Security statement | Assumption |
|---|---|---|---|
| Classical PPT (uniform) | Construction C1 (k-circuit XHOG) | Theorem C1: wins with probability `< 1/b + δ` | XQUATH(𝒞_B) |
| QPT with quantum advice | Construction C2 (KT next-bit puzzle, amplified) | Theorem C2: negligible success | Conjecture AH(𝒞_B) + `P^#P ⊄ (io)BQP/qpoly` |
| QPT with an NP oracle | Construction C2 | Not claimed: KT §1.2 is an informal remark with no theorem (Remark after Theorem C2) | would need `P^#P/qpoly ⊄ ioBQP^NP/qpoly` and relativizing reductions |

**Re-encoding:** every adversary can apply any efficient re-encoding, so all statements are automatically encoding-independent (Proposition R, §7.1). This is a consistency property, not a separate security claim.

**Family roles.** Family B (via `𝒞_B`) carries both constructions. Family A's v4.x role as a "classical-hardness witness" rested on the invalid gauge-floor reading and is withdrawn. Whether Hubbard-HVA sampling satisfies KT Definition 5.1 is open. Its anticoncentration condition only needs a `1/poly` fraction, which the exponentially large charge sectors could supply, but that would require within-sector universality, which has not been analysed (item O8).

### 4.4 What Changes and What Does Not (v5.0)

| Element | Status in Version 5.0 |
|---|---|
| Lemma 1, Lemma 2 (invariance of `dim 𝔤`, `M₂`, cost landscape) | **Unchanged** (now verified natively in four correct encodings, §7.4.3) |
| Proposition 1 (gauge floor) | **Unchanged as physics; its cryptographic reading is corrected** — a necessary-condition filter, not a lower bound (§3.3, §7.1) |
| Symmetry classification (§7.4), certificate (§7.4.2), Lie-closure algorithms (§7.6) | **Unchanged** |
| One-wayness | **Repaired**: Constructions C1/C2 with Theorems C1/C2 (§7.2); the v4.x single-output puzzle and its "complete reduction" are withdrawn |
| Quantum-adversary hardness | **Repaired**: via KT Definition 5.1 on `𝒞_B`; the "2-design ⇒ inversion lower bound" argument is withdrawn |
| PRU construction | **Downgraded** to Conjecture PRU (§7.3) |
| Gauge-robustness | **Withdrawn** as a security property; retained as encoding-invariance of certificates and assumptions (§7.1) |
| Design theory D1–D4′ | **Corrected** (scope of D1; D3 needs `q ≥ 4`; D2 needs non-Clifford angles; D4′ conditional on unproven Lemma C) and **extended** (collision identity D1′) |
| Separation from LWE | **Reframed** as MicroCrypt positioning (§7.5); the representation-theoretic "proposition" and oracle sketches are withdrawn |
| Average-case hardness of exact/near-exact computation | **New in v5.1:** proved (Theorem W2A, Corollary W2A-R, §7.2) |
| Security-parameter table | **Withdrawn** (§7.2) |
| Paper title | **Changed** (§6.1); gauge material becomes a subsidiary theme |

---

## 5. The Research Gap

### 5.1 What the Encoding Gauge Paper Establishes

The encoding gauge paper firmly establishes:

1. **Mathematical framework:** Encoding orbits as a Clifford gauge group; classification of resources as covariant vs. invariant
2. **Proved theorem:** Non-stabilizerness and DLA dimension are Clifford-invariant (Lemma 1)
3. **Proved proposition:** The encoding-optimized cost of the known classical simulators is bounded *above* in terms of the invariant resources, so large invariants are necessary for classical hardness (Proposition 1 — gauge floor; a necessary-condition filter, not a lower bound, §3.3)
4. **Practical criterion:** Genuine quantum hardness requires large invariant resources; covariant Pauli weight is not sufficient

### 5.2 What Quantum Cryptography Currently Has (updated, v5.0)

The quantum cryptography field as of late 2026:

- Pseudorandom states (Ji–Liu–Song 2018) and **pseudorandom unitaries from quantum-secure OWFs** (Metger–Poremba–Sinha–Yuen 2024; Ma–Huang 2024/25; low depth: Schuster–Haferkamp–Huang)
- Quantum-computable OWFs relative to oracles (Kretschmer–Qian–Tal 2025)
- **One-way puzzles from `#P`-hardness / quantum advantage** (Khurana–Tomer 2024/2025). OWPuzz ⇔ distributional OWPuzz (Chung–Goldin–Gray 2024); **classically-secure OWPuzz ⇔ IV-PoQ** (Morimae–Shirakawa–Yamakawa 2025); OWPuzz ⇔ hardness of quantum distribution learning (Hiroka–Hsieh–Morimae 2025)
- Pseudomagic states (Gu et al. 2024); pseudorandom density matrices (Bansal et al. 2025); PQC from stabilizer decoding (Lu et al. 2026)
- **Fermionic sampling advantage with proven anticoncentration** (Fermion Sampling, Oszmaniec et al. 2022; log depth, Mathur–Kerenidis 2026)

**Missing (v5.0 reading).** The frameworks that turn sampling hardness into cryptography are generic. What is missing are **instantiations whose hypotheses are certified for each deployed instance**: universality (hence worst-case hardness) checked at key generation, and anticoncentration proved rather than assumed, on physically motivated circuit families. Also missing are tools that make the remaining hypotheses (anticoncentration of untwirled ensembles) computable at scale. The v4.x claim that the gap is "hardness grounded in representation-independent resources" does not survive Proposition R: every security notion against efficient adversaries is already representation-independent.

### 5.3 The Missing Bridge (v5.0)

> **No existing work provides a sampling-based cryptographic instantiation in which (i) the deployed circuit carries a constructive certificate of universality, and hence worst-case `#P`-hardness; (ii) anticoncentration is proved exactly; and (iii) the untwirled ensemble's anticoncentration is classically computable — all on a physically motivated (SYK-type) fermionic family whose symmetry classification is exact.**

The encoding-gauge framework contributes the correct reading of which quantities can certify anything about a fermionic problem (invariants, not Pauli weight), plus the multi-encoding verification methodology.

---

## 6. The Proposed Research Idea (revised, v5.0)

### 6.1 Full Title

**Recommended (v5.0):** **"Certified Majorana Random Circuits: Universality, Anticoncentration, and One-Way Puzzles"**

*Alternatives:*
- "One-Way Puzzles from Certified SYK-Type Random Circuits"
- "Fermionic Quantum Advantage as a Cryptographic Primitive: Certified Majorana Circuits, Exact Anticoncentration and One-Way Puzzles"
- "Symmetry, Certification and Sampling Hardness in Fermionic Circuits, with Applications to One-Way Puzzles"

The v4.x title ("Gauge-Robust Quantum Cryptography: One-Way Puzzles and Pseudorandom Unitaries from Encoding-Invariant Quantum Resources") is retired. Its two headline notions do not survive scrutiny: gauge-robustness is automatic (Proposition R), and the PRU is a conjecture. The repository is now `certified-majorana-circuits`; the Python package keeps its import name `gauge_robust_crypto`.

### 6.2 Abstract

> We study random Majorana-monomial ("SYK-type") circuits as a physically motivated and certifiable source of quantum-advantage-based cryptography. Two exact symmetry results organize the landscape. Fermi-Hubbard variational circuits conserve spin-resolved particle number, so their dynamical Lie algebra is confined (exactly 24, 343 and 4658 dimensions, against proved bounds of 35, 399 and 4899, at 4, 6 and 8 qubits). A single Majorana degree is confined by fermion parity, whereas mixing an odd and an even degree reaches `su(2ⁿ)`. For the mixed-degree family we give a sound polynomial-time certificate of full Lie algebra and show that it is constructive: the bracket chains it harvests compile every Pauli rotation exactly from the circuit's own gates, with angles in `{kπ/8}`. With compile costs checked against a polynomial bound at key generation, every certified key is therefore universal at polynomial depth, and its output probabilities are `#P`-hard to compute in the worst case. Preparing a uniformly random stabilizer input makes the output ensemble's second and third moments exactly Haar, which proves anticoncentration. For this sampling family, a Cayley-path worst-to-average reduction shows that computing output probabilities exactly, or to additive error `2^{−O(M log M)}` for `M` rotations, is `#P`-hard on average. On this family we instantiate two one-way puzzles. The first is a multi-circuit cross-entropy puzzle whose correctness we prove and whose classical security reduces to XQUATH; it yields an inefficient-verifier proof of quantumness. The second is the Khurana–Tomer next-bit puzzle, secure against quantum adversaries under one standard-form average-case hardness conjecture and `P^#P ⊄ (io)BQP/qpoly`; it yields quantum bit commitments without one-way functions. We also prove an exact identity: the average collision probability of any uniform-phase Pauli-rotation circuit ensemble equals a Lagrangian-intersection statistic of random symplectic transvections. This makes the untwirled ensemble's anticoncentration classically computable far beyond statevector sizes, and numerics up to 48 qubits show Haar-level anticoncentration after a single layer. Finally, rebuilding the circuits natively in four standard fermion-to-qubit encodings gives identical invariants while Pauli weights change, which makes precise the sense in which the assumptions are representation-independent.

### 6.3 Core Thesis (v5.0)

**Part A (symmetry decides expressivity).** Gauge invariance fixes *that* `dim(𝔤)` is representation-independent. An ansatz's physical symmetries fix *how large* it can be: charge conservation confines Hubbard HVA, parity confines single-degree Majorana circuits, and mixed degree escapes both. Proved, with exact numerics.

**Part B (certification is constructive).** The full-DLA certificate does more than decide fullness. Its harvested bracket chains give exact compilations; with their costs bounded at key generation, certified instances are universal at polynomial depth and inherit worst-case `#P`-hardness. Along the Cayley path this worst-case hardness transfers to the average case for exact and near-exact computation (Theorem W2A). Proved.

**Part C (anticoncentration).** A random stabilizer input makes the second and third moments exactly Haar for every circuit, so anticoncentration and puzzle correctness hold unconditionally. For the untwirled ensemble, the collision identity makes anticoncentration classically computable, and the numerics support it after one layer (Conjecture AC-native).

**Part D (cryptography from sampling hardness).** With Parts B and C supplying worst-case hardness, average-case hardness of near-exact computation, and anticoncentration, the remaining assumption is a single standard-form average-case conjecture in the approximation regime (AH), or XQUATH in the classical setting. The Khurana–Tomer and Morimae–Shirakawa–Yamakawa frameworks then give one-way puzzles, quantum commitments and proofs of quantumness — none of which require one-way functions.

### 6.4 The Key Observations (v5.0)

**Observation 1 (invariants are filters, not proofs).** Proposition 1 shows that large `dim(𝔤)` and `M₂` are necessary for classical hardness in every encoding. Certifying them rules out the two invariant-controlled simulators; it does not establish hardness.

**Observation 2 (re-encoding robustness is free).** Efficient re-encodings are available to every adversary, so security is automatically encoding-independent (Proposition R). Invariance matters for *certification*, not for security definitions.

**Observation 3 (the cryptographic template).** One-way puzzles from sampling hardness need three things: anticoncentration, average-case approximate hardness, and a complexity hypothesis. These are exactly KT Definition 5.1 plus `P^#P ⊄ (io)BQP/qpoly`.

**Observation 4 (certification supplies worst-case hardness).** The certificate's chains are compilations, so worst-case `#P`-hardness of a deployed instance is a theorem, not an assumption.

**Observation 5 (twirling decouples correctness from hardness).** A random stabilizer input fixes the moments of order ≤ 3 exactly, for any circuit. Anticoncentration and puzzle correctness then become theorems, and hardness is isolated in one conjecture.

**Observation 6 (second moments are blind to magic).** Uniform phases and Clifford-grid phases share the same second moment (Theorem D1′), so design or anticoncentration statements can never certify hardness on their own. This is why the q = 3 grid had to be excluded.

---

## 7. Technical Contributions in Detail

### 7.1 Contribution 1 (revised, v5.0): What Gauge Invariance Does — and Does Not — Buy Cryptographically

#### Motivation

Versions 1.0–4.4 treated two statements as the cryptographic core of the program: (a) the gauge floor makes large `dim(𝔤)` and `M₂` a *lower bound* on classical simulation cost, and (b) security grounded in gauge-invariant resources is *immune to re-encoding attacks*, a new security property called gauge-robustness. Both statements are incorrect as cryptographic claims, for elementary reasons. This section states precisely what survives, because what survives is still useful: it is the encoding-independence of the *certified properties* and of the *assumptions*, not a new security notion.

#### The gauge floor is a necessary-condition filter, not a hardness proof

Proposition 1 (§3.3) concerns `cost*`, the encoding-optimised cost of the three **known** simulation methods (Pauli propagation, Lie-algebraic simulation, stabilizer-rank simulation). Its operative content is the upper bound `cost* ≤ min(poly(dim 𝔤), 2^{O(M₂)})` together with its contrapositive (ii): if `dim(𝔤)` is polynomial or `M₂` is logarithmic, one of the known simulators is efficient — **in every encoding**, because both quantities are gauge-invariant. Large invariants are therefore **necessary** for classical hardness and say nothing about other algorithms. Counterexample to sufficiency: a depth-2 one-dimensional brickwork circuit of generic two-qubit gates interleaved with T gates has full `su(2ⁿ)` DLA and `M₂ = Θ(n)`, yet bond-dimension-16 matrix-product-state simulation samples it exactly in polynomial time.

The correct cryptographic role of the invariants: a family whose certificate reports full DLA and large `M₂` is certified **not to be broken by the two known invariant-controlled simulators, in any encoding**. That is a meaningful sanity filter for a candidate hard family; it is not a reduction.

#### Re-encoding robustness is automatic

> **Proposition R (re-encoding robustness is free; proved).** *Let Π be any primitive whose security is defined against efficient adversaries, and let `C` be any re-encoding implementable by a polynomial-size circuit — all standard fermion-to-qubit encodings are related by polynomial-size Clifford circuits (JW ↔ parity and JW ↔ Bravyi-Kitaev by CNOT networks; ternary-tree by a Clifford computed from the Majorana symplectic map). If Π is secure when the adversary interacts with the encoding-E representation, it is secure when the adversary interacts with the encoding-E′ representation.* Proof: an adversary against E′ is simulated in E by applying `C†` before and `C` after each interaction (and `C` to any state/samples it receives). ∎

So the v4.x definition of a "gauge-robust PRU" (§7.3 of v4.4: security when the distinguisher queries `C U_k C†`) is implied by ordinary PRU security for **every** PRU — the v4.4 proof sketch itself never used any property of the circuit family — and the comparison table marking other constructions "✗ gauge-robust" was wrong. Gauge-robustness is withdrawn as a security novelty.

#### What survives: encoding-invariant certification and assumption statements

1. **The certificates live at the Majorana level.** The full-DLA certificate (§7.4.2) and its constructive version (§7.7) operate on Majorana index masks, before any fermion-to-qubit map; their verdicts and compiled circuits are encoding-independent.
2. **The assumptions are statements about the fermionic sampling problem.** The circuit family `𝒞_B` (§7.2) is defined by Majorana-monomial rotations and an occupation-number measurement. In Jordan-Wigner, parity and Bravyi-Kitaev encodings the occupation basis is a GF(2)-linear relabelling of the computational basis, so output distributions agree up to a bijection of outcomes; in ternary-tree encodings the occupation measurement is a Clifford-rotated measurement. Conjectures AH and XQUATH for `𝒞_B` therefore do not depend on the encoding in which an adversary chooses to work — which, by Proposition R, is the only sense in which they could.
3. **Encoding-invariant witnesses are the right certification targets.** Gauge-covariant quantities (Pauli weight) change under re-encoding (verified natively: maximum generator weight 2/3/4/4 in JW/BK/parity/ternary-tree for the same Hubbard circuit, §7.4.3) and cannot certify anything about the fermionic problem; `dim(𝔤)` and `M₂` can.
4. **Proposition (universal invariance of the DLA half; proved, unchanged from v4.3).** `dim(𝔤)` is invariant under conjugation by any unitary; `M₂` only under Cliffords (numerically: `dim 𝔤` stays 24 under a random dense unitary at `n=4`, while `M₂` of the reference state moves from 0 to 2.33 for a seeded Haar-random unitary, `--only legacy`).

#### Hardness assumptions (replacing the v4.x "Average-Case Gauge-Robust Hardness Assumption")

The v4.x assumption ("a random circuit is gauge-robustly hard w.h.p.") was defined through the invalid gauge-floor reading and is withdrawn. The repaired layer uses exactly two named assumptions, both of the standard form used throughout sampling-based quantum advantage and its cryptographic applications, stated for the family `𝒞_B` of §7.2:

> **Conjecture AH(𝒞_B) (approximate average-case hardness; = Khurana–Tomer Definition 5.1(2) for 𝒞_B, with the quantifiers KT's proof uses; restated in v5.5).** *Let `𝒞_B` use angles on a `2^{q(n)}`-point grid with `q(n) ≥ 4`, and depth `L(n) ≥ L*(n)` (Lemma W2). There are a polynomial `p(n) ≥ 6`, a PPT oracle machine `R`, a polynomial `t_R` and an `n₀` with the following property. For every oracle `O` satisfying `|O(C,x) − p_C(x)| ≤ p_C(x)/p(n)` on at least a `1/3 − 1/p(n)` fraction of pairs `(C ← 𝒞_B, x ← {0,1}ⁿ)` at every size `n ≥ n₀`, `R^O` decides a fixed PP-complete language.* (Hence `P^#P ⊆ BPP^O` for every such `O`. KT's proof of their Theorem 5.1 uses a single machine `R` of this kind; a per-oracle phrasing would not supply it.)

*Form of AH (corrected in v5.5).* AH asks for hardness against oracles that are accurate on only a constant fraction (`1/3 − 1/p`) of instances.
- This is the constant-fraction form used for IQP and Fermion Sampling: KT Definition 5.1, identical to MSY Definition 3.10.
- It is **stronger** than the `(1 − δ)`-fraction conjectures of random circuit sampling and BosonSampling, which only cover oracles that are accurate on almost all instances.
- With a stabilizer 3-design input, no larger fraction can be certified from moments alone: the first three moments `(1, 2, 6)` are consistent with `Pr[2ⁿp > 0] ≈ 1/2`.

> **Conjecture XQUATH(𝒞_B) (Aaronson–Gunn 2019, Definition 1, instantiated; quantifiers explicit since v5.5).** *Let `L ≥ 1` (continuous angles, or a `q ≥ 4` grid). For every PPT algorithm `A` and every constant `c > 0` there is `n₀` such that for all `n ≥ n₀`, `E[(p₀ − A(C))²] > E[(p₀ − 2^{−n})²] − c·2^{−3n}`, where `C ← 𝒞_B` and `p₀ = p_C(0ⁿ)`.* At `L = 0` the conjecture is false (Remark XQ, §7.2). The random output mask makes `𝒞_B` invariant under appended NOT gates. Aaronson–Gunn's reduction needs this property of the circuit distribution; it is not part of XQUATH itself.

Evidence for AH(𝒞_B) is listed with Theorem C2 (§7.2); caveats for XQUATH with Theorem C1.

### 7.2 Contribution 2 (repaired, v5.0): One-Way Puzzles from Certified Majorana Circuits

#### Definitions used (from the literature, verified against the sources)

- **One-way puzzle** (Khurana–Tomer, arXiv:2409.15248, Definition 4.2): a QPT algorithm `Samp(1ⁿ) → (s, k)` (classical puzzle and key) and a Boolean function `Ver(s, k)` with **no efficiency requirement**; correctness `Pr[Ver(s,k) = ⊤] = 1 − negl(n)`; security: for every QPT adversary `A` with quantum advice, `Pr[Ver(s, A(s)) = ⊤] = negl(n)`.
- **Distributional one-way puzzle** (KT Definition 4.3): for every QPT `A`, `SD({s,k}, {s, A(s)}) ≥ 1/p(n)`. These imply one-way puzzles (KT Theorem 4.3 = Chung–Goldin–Gray, CRYPTO 2024, Theorem 33).
- **Classically-secure one-way puzzle** (Morimae–Shirakawa–Yamakawa, STOC 2025): as above but security only against classical PPT adversaries (uniform model); by definition (MSY Definition 2.12), correctness is `1 − negl`, while security only requires the adversary's winning probability to stay below `1 − 1/poly`. No gap amplification is known in the classical setting. **IV-PoQ exist iff classically-secure one-way puzzles exist** (MSY Theorem 1.1).
- **KT Definition 5.1 (Uniform Approximation Hardness)**: a uniformly efficiently samplable family `𝒞` of circuits with polynomials `p, γ` such that (1) *anticoncentration*: `Pr_{C←𝒞, x←{0,1}ⁿ}[p_C(x) ≥ 1/(p(n)·2ⁿ)] ≥ 1/γ(n)`, and (2) *approximate hardness* as in Conjecture AH. **KT Theorem 5.1:** if `P^#P/qpoly ⊄ ioBQP/qpoly` and some family satisfies Definition 5.1, a family satisfying KT Definition 5.2 exists, and by KT Theorem 5.2 one-way puzzles exist (informally, KT Theorem 1.1: under Definition 5.1, one-way puzzles exist **iff** `P^#P ⊄ (io)BQP/qpoly`).

#### The certified Majorana sampling family `𝒞_B`

> **Definition (𝒞_B).** Public parameters: a Family-B instance accepted by the cost-bounded certificate (full DLA, and every compiler Pauli rotation compiles into at most `B(n) = 8n⁴` generator rotations; certified key generation, §7.4.2/§7.7), with signed Hermitian generators `h_1,…,h_m` (`m = C(n,3)+C(n,4)`), a depth `L`, and an angle precision (continuous, or a `2^q`-point grid with **q ≥ 4**; Theorems C1 and W2A use continuous angles, Theorem C2 a grid). The instance is a deterministic function of `n`: key generation tries a fixed seed schedule (§7.7). A circuit `C ← 𝒞_B` is described by: a uniformly random stabilizer state `|s⟩` (classical description: affine support, linear and quadratic phase forms — sampled exactly, `core/stabilizer.py`), i.i.d. uniform angles `θ_{ℓ,j}`, and a uniformly random mask `a ∈ {0,1}ⁿ`. It prepares `|s⟩`, applies `U(θ) = Π_{ℓ=1}^{L} Π_{j=1}^{m} e^{−iθ_{ℓ,j} h_j}`, then `X^a`, and measures in the occupation (Jordan-Wigner computational) basis.

The classical description is efficiently samplable; the circuit is QPT-evaluable (Clifford preparation of `|s⟩`, and each `e^{−iθh}` is an O(n)-gate Pauli rotation). The q ≥ 4 condition is not cosmetic: for q = 3 every gate `e^{−i(kπ/4)h}` is Clifford, so the whole circuit is classically simulable (corrected Lemma D3, §7.3); the implementation rejects q ≤ 3.

> **Proposition AC (exact anticoncentration; proved).** *For every certified instance, every `L`, and every fixed angle vector `θ`:*
> ```
> E_{s,a}[ 2ⁿ Σ_x p_C(x)² ]   = 2^{n+1}/(2ⁿ+1)             (< 2)
> E_{s,a}[ 2^{2n} Σ_x p_C(x)³ ] = 6·4ⁿ/((2ⁿ+1)(2ⁿ+2))        (< 6)
> ```
> *Consequently `Pr_{C←𝒞_B, x←{0,1}ⁿ}[p_C(x) ≥ 1/(2·2ⁿ)] ≥ 1/8`, i.e. KT Definition 5.1(1) holds with `p(n) = 2`, `γ(n) = 8`. More generally `Pr[p_C(x) ≥ 1/(p·2ⁿ)] ≥ (1 − 1/p)²/2`, which is at least `1/3` for `p ≥ 6`; so Definition 5.1(1) also holds with `γ = 3` whenever `p(n) ≥ 6`.*

*Proof.* Uniformly random stabilizer states form an exact complex-projective 3-design (Kueng–Gross 2015; Webb 2016; Zhu 2017; verified exactly in the test suite by enumerating all 6/60/1080 stabilizer states at `n = 1/2/3`). For fixed `V = X^a U(θ)`, `E_s[(V|s⟩⟨s|V†)^{⊗t}] = V^{⊗t} E_s[|s⟩⟨s|^{⊗t}] V^{†⊗t}`, which equals the Haar moment for `t ≤ 3` because the Haar moment (the normalised symmetric projector) commutes with `V^{⊗t}`. The two displayed quantities are linear functionals of the `t = 2, 3` moments, whose Haar values are standard. For the corollary apply Paley–Zygmund to `Y = 2ⁿ p_C(x)` with `x` uniform: `E[Y] = 1` and `E[Y²] = E[2ⁿ Σ_x p_C(x)²] < 2`, so `Pr[Y ≥ 1/2] ≥ (1/2)²/2 = 1/8`. With threshold `1/p`, the same inequality gives `(1 − 1/p)²/2`. ∎

Measured (sanity check, `collision_statistics`): `E[2ⁿΣp²] = 1.932 ± 0.022` vs 1.939 (`n=5`) and `1.960 ± 0.011` vs 1.969 (`n=6`); fraction of `(C,x)` with `p ≥ 1/(2·2ⁿ)` ≈ 0.61, far above the proved 1/8.

> **Proposition U (certified universality ⇒ worst-case #P-hardness; proved, §7.7).** *For every instance accepted by the cost-bounded certificate (§7.7), every Pauli rotation `e^{−iαP}` is an exact, explicitly computable product of generator rotations, and each Clifford+T gate compiles exactly into at most `9B(n)` generator rotations (`B(n) = 8n⁴`), with all angles in `{kπ/8}` (the q = 4 grid). Hence for every stabilizer input `|s⟩` and every Clifford+T circuit `V` with `g` gates there are angles `θ*` at depth `L ≤ 9B(n)(g + n² + 3n)` with `U(θ*)|s⟩ = V|0ⁿ⟩` up to a global phase. Computing `p_C(x)` exactly is therefore #P-hard over the support of `𝒞_B`, and approximating it within constant multiplicative error is #P-hard in the worst case (via `PostBQP = PP`, Aaronson 2005; Kuperberg 2015).*

#### Construction C1 — the k-circuit XHOG puzzle (classically-secure one-way puzzle / IV-PoQ)

```
Samp(1ⁿ):  sample C_1,…,C_k ← 𝒞_B independently; run each once: z_i ← C_i.
           Output puzzle s = (C_1,…,C_k) and key (z_1,…,z_k).
Ver(s, z): [unbounded] accept iff  (1/k) Σ_i 2ⁿ p_{C_i}(z_i) ≥ b      (default b = 3/2)
```

> **Theorem C1.** *Let `N = 2ⁿ`, `μ_n = 2N/(N+1)`, `ν_n = 6N²/((N+1)(N+2))` and `1 < b < μ_n`.*
> *(i) Correctness (proved): `Pr[Ver rejects an honest key] ≤ exp(−k(μ_n − b)²/(2ν_n))`. So `k ≥ K_n·λ ln 2`, with `K_n = 2ν_n/(μ_n − b)²`, gives error `≤ 2^{−λ}`. At `b = 3/2`, `K_n = 48N²(N+1)/((N+2)(N−3)²)`; it exceeds 48 for every `n` and decreases to 48 (`K_5 ≈ 56.7`, `K_8 ≈ 49.0`). The choice `k(n) = ⌈K_n·n ln 2⌉` gives correctness error `≤ 2^{−n}`.*
> *(ii) Classical security (reduction): if a PPT classical adversary has expected average score `S = E[(1/k)Σ_i 2ⁿ p_{C_i}(z_i)] ≥ 1 + ε`, for a constant `ε > 0` and infinitely many `n`, then XQUATH(𝒞_B) is false. Hence, under XQUATH(𝒞_B), for every PPT adversary and every constant `δ > 0`, the winning probability is below `1/b + δ` for all large `n`.*
> *Consequently, under XQUATH(𝒞_B) (`L ≥ 1`), Construction C1 is a classically-secure one-way puzzle with `(1 − negl)` correctness and soundness `1/b + o(1)` (`2/3 + o(1)` at `b = 3/2`). It is also directly an inefficient-verifier proof of quantumness: a PPT first verifier samples and sends `C_1,…,C_k`, the prover returns `z`, and an unbounded second verifier runs `Ver`; completeness is (i) and soundness is (ii). MSY Theorem 1.1 (IV-PoQ exist iff classically-secure one-way puzzles exist) gives the general equivalence.*

*Proof of (i).* The honest scores `X_i = 2ⁿ p_{C_i}(z_i)` are i.i.d. and nonnegative, with `E[X] = 2ⁿ E[Σ_x p²] = μ_n` and `E[X²] = 2^{2n} E[Σ_x p³] = ν_n` (Proposition AC). Maurer's inequality for sums of nonnegative independent variables (Maurer 2003), `Pr[Σ_i(E X_i − X_i) ≥ t] ≤ exp(−t²/(2 Σ_i E X_i²))`, with `t = k(μ_n − b)`, gives the bound. At `b = 3/2`, `μ_n − 3/2 = (N − 3)/(2(N + 1))`, which gives the stated `K_n`; and `K_n > 48` because `N²(N+1) − (N+2)(N−3)² = 5N² + 3N − 18 > 0`. ∎

*Proof of (ii)* (adapting Aaronson–Gunn Theorem 1 from "k samples of one circuit" to "one sample from each of k circuits", with an optimised estimator). Given the XQUATH challenge `C ← 𝒞_B` with target `p₀ = p_C(0ⁿ)`, the reduction:
- picks `j ← [k]` and `w ← {0,1}ⁿ`, and sets `C_j := X^w C` (a shift of the output mask);
- samples the other `C_i ← 𝒞_B` itself (descriptions are classical) and runs the adversary to obtain `z`;
- outputs `p̂ = c·2^{−n}` if `z_j = w` and `p̂ = 2^{−n}` otherwise, for a constant `c > 1`.

Because `𝒞_B` is invariant under mask shifts, `C_j ~ 𝒞_B`, and conditioned on the adversary's entire view `w` is uniform. Also `j` is hidden, since all positions are identically distributed. Therefore `Pr[z_j = w] = 2^{−n}` and `E[p₀·1{z_j = w}] = 2^{−n} E[p_{C_j}(z_j)]`, and a direct expansion gives
```
E[(p₀ − 2^{−n})²] − E[(p₀ − p̂)²] = (c − 1)(2S − c − 1)·2^{−3n}.
```
If `S ≥ 1 + ε`, the choice `c = 1 + ε` makes the improvement at least `ε²·2^{−3n}` for infinitely many `n`, contradicting XQUATH(𝒞_B). For the corollary: scores are nonnegative, so `S ≥ b·Pr[win]`, and `Pr[win] ≥ 1/b + δ` gives `S ≥ 1 + bδ`. Aaronson–Gunn fix `c = b`, which yields only the threshold `1/2 + 1/(2b)`. The identity holds exactly for every adversary and every `c`; the tests verify it by exhaustive enumeration (§11.3). ∎

Why `k` independent circuits instead of `k` samples of one circuit (as in XHOG): independence makes correctness follow from moments of order ≤ 3, which the stabilizer twirl fixes exactly. Concentration of the per-circuit collision probability would need control of fourth moments, which the twirl does not provide (stabilizer states are not a 4-design; verified: the 4th frame potential differs from Haar).

Measured (`n = 5…10`, 64 circuits each; table in §11.2): honest scores ≈ 2.0; uniform guessing ≈ 1.0. The natural classical attack — round every angle to the Clifford grid `{kπ/4}` and sample the resulting stabilizer circuit (Gottesman–Knill) — scores well below the threshold, and its score approaches 1 as `n` grows, because the rounding errors accumulate over `Θ(n⁴)` rotations per layer.

The puzzle threshold is the wrong yardstick for XQUATH, though. Feed the same spoofer into the best linear estimator of `p_C(0ⁿ)`. Its gain over the trivial estimator, in units of `2^{−3n}`, is `2ⁿ·E[ε]²/E[η]`, where `ε = 2ⁿΣpq − 1` and `η = 2ⁿΣq² − 1` (exact, `reproduce_v5_numerics.py --only xhog`):
- 3.9 and 1.4 at `n = 5, 6`, so the rounding spoofer violates XQUATH at those tiny sizes;
- 0.05 at `n = 7`;
- below the 64-circuit noise floor from `n = 8`, where the predicted `ε ≈ 0.95^M` is about `10⁻³`.

Caveats on XQUATH:
- *Gao et al.* Gao, Kalinowski, Chou, Lukin, Barak & Choi (PRX Quantum 5, 010334, 2024) give evidence against XQUATH ("our results appear to refute XQUATH, at least in some instances"). Their algorithm omits gates to split a circuit into small patches. They argue that it refutes XQUATH for local `D`-dimensional architectures with non-maximally-entangling two-qubit gates, up to the scrambling depth `~n^{1/D}` (for 1D, at least for a reasonable modification). `𝒞_B` is all-to-all: splitting it into patches would require omitting `Θ(n⁴L)` rotations, about 7/8 of each layer at a balanced cut (attack study below), so it lies outside that regime. XQUATH-type assumptions should still be presented as conjectures, with this caveat.
- *What XQUATH(𝒞_B) asks.* At the `2^{−3n}` scale it is a statement about single Pauli expectations (Remark XQ below).
- *Amplification.* MSY note that no amplification is known for classically-secure one-way puzzles. This is why Theorem C1 claims soundness `1/b + o(1)` rather than negligible soundness.

> **Remark XQ (XQUATH(𝒞_B) is a statement about single Pauli expectations).** *Write the output state as `X^a ψ` with `ψ = U(θ)|s⟩`, and `x_S = ⟨ψ|Z_S|ψ⟩`, so that `p₀ = 2^{−n} Σ_S (−1)^{S·a} x_S`. Expand any estimator over the uniform mask as `p̂ = 2^{−n} Σ_S (−1)^{S·a} y_S`, with `y_S` functions of `(s, θ)` and `y_∅ = 1` (which is optimal). Parseval over the mask gives*
> ```
> E[(p₀ − 2^{−n})²] − E[(p₀ − p̂)²] = 2^{−2n} E[ Σ_{S≠∅} (2 x_S y_S − y_S²) ].
> ```
> *Knowing a single `x_z` exactly (`y_z = x_z`, all other `y_S = 0`) therefore gains `2^{−2n}E[x_z²] = 2^{−2n}/(2ⁿ + 1) ≈ 2^{−3n}`, by the stabilizer 2-design. Hence:*
> - *at `L = 0`, `x_z = ⟨s|Z_z|s⟩` is a stabilizer expectation computable by Gottesman–Knill, and XQUATH(𝒞_B) is false; the conjecture is stated for `L ≥ 1`;*
> - *for `L ≥ 1`, XQUATH(𝒞_B) says that no PPT algorithm predicts the Heisenberg-evolved Z-string expectations `⟨s|U†Z_S U|s⟩` — each of typical size `2^{−n/2}` — well enough to explain an `Ω(2^{−n})` share of their total variance (about 1). Pauli- and Majorana-propagation methods are therefore the attack class XQUATH(𝒞_B) must withstand (Remark MP bounds their gain). Their known guarantees are additive errors of `1/poly`, far above the `2^{−n/2}` scale needed here, and assume locally scrambling layers (Angrisani et al. [99]).*
>
> *Puzzle security is less fragile than XQUATH. Samplers whose output distribution has low-degree Fourier support have negligible XHOG advantage (Proposition FS, attack study below), although samplers that post-process exact few-body correlators do better at small `n`. The identity and the `2^{−2n}/(2ⁿ+1)` gain are verified exactly in the tests.*

#### Construction C2 — the Khurana–Tomer next-bit puzzle (quantum-secure; corrected in v5.2 and v5.5)

Theorem C2 uses `𝒞_B` with angles on a `2^{q(n)}`-point grid, `q(n) ≥ 4`, and depth `L(n) ≥ L*(n)` (Lemma W2).
- *Why a grid.* KT's construction needs the point probabilities of whole circuit descriptions. With continuous angles every point has probability 0, and KT Definition 5.2 degenerates.
- *Average-case evidence for grids.* Theorem W2A's path leaves the grid. A `q`-bit grid is exactly the law of `q`-bit truncations of uniform angles, so Corollary W2A-R covers fine grids (`q(n)` of order `A(M)` bits) as far as its bit-model version holds (sketched there). For constant `q` the average-case evidence is open.

```
D_n (built from 𝒞_B in the proof of KT Theorem 5.1):
           ℓ ← [t(n)];  C ← 𝒞_B(ℓ);  y ← C (one measurement);  b ← {0,1};
           σ = (b, C, y) if b = 1, and σ = (b, C, 0^ℓ) if b = 0,
           encoded injectively and padded to a fixed length N(n).
Samp(1ⁿ):  σ ← D_n;  i ← {0,…,N(n)−1}.
           Output puzzle σ_1…σ_i and key σ_{i+1}.
```
This is KT Theorem 5.2's next-bit puzzle, applied to the distribution `D_n` that the proof of KT Theorem 5.1 constructs from a Definition-5.1 family (checked against the KT text, §5).
- `t(n)` is a polynomial fixed by that proof: `t(n) > t_R(t_M(n))`, with `t_R` from Conjecture AH and `t_M` from the hypothesis of Theorem C2.
- The mode bit `b` lets the hardness argument estimate both the probability of `C` and the joint probability of `(C, y)`.
- KT Theorem 5.2 assumes fixed-length samples. The padding to `N(n)` bits provides them, and KT's bounds hold with `N(n)` in place of `n`.
- Sizes below `n₀` — including `ℓ < 5`, where no certified instance exists — may use any fixed family, because Conjecture AH, as stated in §7.1, only constrains sizes `n ≥ n₀`.

Construction C2 itself is a `1/poly`-distributional one-way puzzle: its key is one bit, so a random guess already succeeds with probability about 1/2. KT Theorem 4.3 (= Chung–Goldin–Gray Theorem 33) amplifies it into a one-way puzzle. That amplification depends on the gap polynomial, and hence on AH's `p`.

*Correction (v5.2).* Versions 5.0–5.1 displayed a simpler *native* puzzle, which KT's theorems do not cover:
```
Samp(1ⁿ):  C ← 𝒞_B;  y ← C;  i ← {0,…,n−1}.
           Output puzzle (C, i, y_1…y_i) and key y_{i+1}.
```
KT Theorem 5.1 gives native approximation hardness (KT Definition 5.2) to the derived `D_n` above, not to the native law of `(C, y)`.
- *The native variant needs its own assumption.* It is a distributional one-way puzzle under **Conjecture NAH(𝒞_B)**: the law of `(C, y)`, with `C ← 𝒞_B` (grid angles) and `y ← C`, has native approximation hardness (KT Definition 5.2). NAH is plausible, but it is neither proved nor known to follow from AH.
- *Why NAH suffices.* KT's Claims 5.3–5.6, run over the `n` positions of `y`, turn a successful next-bit adversary into an estimate of `p_C(y)`. Multiplying by `Pr[C]` — explicitly computable for grid angles, a uniform mask and the stabilizer sampler's product of uniform choices — estimates the probability of `(C, y)`, contradicting NAH. NAH is sufficient; it is not known to be necessary.
- *In the code,* `NextBitPuzzle` implements the native variant for small-`n` demonstrations, and `kt_theorem51_sample` draws from `D_n`.
- Theorem C2's statement is unaffected.

> **Theorem C2.** *Let `𝒞_B` use a `2^{q(n)}`-point angle grid (`q(n) ≥ 4`) and depth `L(n) ≥ L*(n)`. Suppose Conjecture AH(𝒞_B) holds and `P^#P/qpoly ⊄ ioBQP/qpoly` (the hypothesis of KT Theorem 5.1). Then:*
> - *`𝒞_B` satisfies KT Definition 5.1 (anticoncentration by Proposition AC, with `γ = 3`);*
> - *one-way puzzles secure against QPT adversaries with quantum advice exist, obtained from Construction C2 by KT Theorem 4.3 (KT Theorems 5.1, 5.2, 4.3);*
> - *hence quantum bit commitments exist (Khurana–Tomer, STOC 2024).*

*Proof.*
- Conjecture AH supplies Definition 5.1(2), with its polynomial `p(n) ≥ 6` and `γ = 3`.
- Proposition AC gives Definition 5.1(1) with the same `p` and `γ = 3`, since `Pr[p_C(x) ≥ 1/(p·2ⁿ)] ≥ (1 − 1/p)²/2 ≥ 1/3`.
- The family is uniformly efficiently samplable: the instance is a deterministic function of `n` (§7.7), and stabilizer inputs, grid angles and masks are sampled exactly.
- The rest is KT Theorems 5.1, 5.2 and 4.3 and KT 2024. ∎

*Remark (NP-oracle adversaries).* KT §1.2 remarks informally that under `P^#P ⊄ ioBQP^NP` their constructions resist adversaries with an NP oracle; no theorem backs this. With advice, the matching hypothesis is `P^#P/qpoly ⊄ ioBQP^NP/qpoly`, and every reduction in the chain must relativize. Chung–Goldin–Gray also prove their amplification for non-uniform adversaries only. We therefore do not claim NP-oracle security.

Status and evidence for Conjecture AH(𝒞_B). AH has the constant-fraction form of the IQP and Fermion Sampling conjectures, which is stronger than the `(1 − δ)`-fraction form of random circuit sampling and BosonSampling (§7.1).

For `𝒞_B` the following ingredients are **proved**:
- worst-case `#P`-hardness on the family's support (Proposition U, for cost-certified instances);
- anticoncentration (Proposition AC);
- hiding (the mask shift maps `(C, x)` to `(C′, 0ⁿ)` with `C′ ~ 𝒞_B`);
- since v5.1 (item O2), average-case `#P`-hardness of exact computation on a `3/4 + 1/poly` fraction (Theorem W2A), and of computation to additive error `2^{−O(M log M)}` on a `1 − O(1/M)` fraction (Corollary W2A-R), for continuous angles; grids are discussed with Construction C2.

Two gaps to AH remain open, as for every sampling proposal:
- *accuracy:* AH asks for relative error `1/poly`, i.e. additive error about `2^{−n}/poly`;
- *success fraction:* AH covers oracles that are right on only a `1/3 − 1/p` fraction, while the reductions need a `3/4 + 1/poly` or a `1 − O(1/M)` fraction (Berlekamp–Welch decoding needs more than half of the answers correct).

An alternative quantum-advantage route: MSY Theorem 3.12 (the "quantum advantage assumption" plus `P^#P ⊄ ioBPP^NP` gives quantum advantage samplers, and hence IV-PoQ). Applied to `𝒞_B`, this gives a second route to IV-PoQ from Conjecture AH instead of XQUATH.

#### Average-case hardness of exact and near-exact computation (new, v5.1): Theorem W2A

*Notation.* Fix a certified instance with generators `h_1,…,h_m` (`n ≥ 5`) and a depth `L`, and list the `M = Lm` rotations in the order they are applied. A continuous-angle circuit is `C = (s, θ, a)`, with `θ ∈ [0, 2π)^M`, `U(θ) = Π_{j=1}^{M} e^{−iθ_j h_j}` and `p_C(x) = |⟨x|X^a U(θ)|s⟩|²`. `𝒟_L` is the law of `C ← 𝒞_B`, i.e. `s`, `θ` and `a` independent and uniform. Instances are described in Cayley coordinates `u_j = tan(θ_j/2) ∈ ℝ ∪ {∞}`; by Lemma W1, under `𝒟_L` the vector `u` is distributed as `Cauchy(0,1)^{⊗M}`, and the reduction below needs only field operations and comparisons.

> **Lemma W1 (Cayley form).** *For a Hermitian Pauli `h` and `u = tan(θ/2)` (`θ ≢ π mod 2π`), `e^{−iθh} = (I − iuh)(I + iuh)^{−1} = (I − iuh)²/(1 + u²)`. If `θ ~ U[0, 2π)`, then `u` is standard Cauchy.*

*Proof.* `h² = I` gives `(I − iuh)² = (1 − u²)I − 2iuh` and `(I + iuh)(I − iuh) = (1 + u²)I`. Moreover `cos θ = (1 − u²)/(1 + u²)` and `sin θ = 2u/(1 + u²)`. Finally, `θ/2` is uniform on `[0, π)`, and the tangent of an angle that is uniform on a half-period is standard Cauchy. ∎

The first identity says that each gate is the Cayley transform of `uh`. The reduction below interpolates these Cayley parameters linearly. Movassagh's Cayley path [88] instead multiplies the worst-case gate by a Cayley-scaled random gate, `θ_j(t) = θ*_j + 2 arctan(t·u^r_j)`. Its KL divergence does not depend on `u*`, and it has `D(0) = 1`. Either path works here.

> **Lemma W2 (embedding, via Proposition U).** *Let the instance pass the cost-bounded certificate (§7.7). Let `V` be an `n`-qubit Clifford+T circuit with `g` gates, `|s⟩` a stabilizer state and `a ∈ {0,1}ⁿ`. Let `C_s` be the `O(n²)`-gate Clifford circuit that prepares `|s⟩` exactly, including the global phase. Compiling the gate list `C_s^†, V, X^a` with the certified compiler gives angles `θ* ∈ {kπ/8}^M` (padded with zeros) such that `X^a U(θ*)|s⟩ = e^{iφ} V|0ⁿ⟩` whenever `L` is at least the packed depth `L_V(s, a) ≤ L*(n, g) := 9B(n)(g + n² + 3n)`, `B(n) = 8n⁴`. Reducing each `θ*_j` modulo `π` into `[−π/2, π/2)` changes `U(θ*)` only by a sign, and afterwards `|u*_j| = |tan(θ*_j/2)| ≤ 1`.*

*Proof.* Proposition U compiles every gate exactly (up to a phase) into at most `9B(n)` generator rotations with angles in `{kπ/8}`. A gate is a product of at most 9 rotations about `Z_q`, `X_q` or `Z_aZ_b`, and the cost-bounded certificate guarantees that each costs at most `B(n)`. `C_s` has at most `n² + 3n` gates, and each packed layer holds at least one rotation. Since `X^a X^a = I`, we get `X^a (X^a V C_s^†) C_s|0ⁿ⟩ = V|0ⁿ⟩`. The circuit `C_s` applies `H` to the pivot qubits of the reduced-echelon support basis, writes the phase form with `S`, `Z` and `CZ` (corrected for the mod-2 linear form), fans out with CNOTs, and applies `X` on the shift (`core/stabilizer.py: stabilizer_preparation_circuit`). It is verified exactly, global phase included, against the sampler's statevector for all 60 states at `n = 2` and for random states up to `n = 6`. ∎

> **Lemma W3 (rational path).** *Fix `s` and `a`, `u* ∈ [−1, 1]^M` and `u^r ∈ ℝ^M`. Let `u_j(t) = (1 − t)u*_j + t u^r_j` and `θ_j(t) = 2 arctan u_j(t)` (mod `2π`). Then for every `x`, `p_{(s,θ(t),a)}(x) = Q(t)/D(t)²`. Here `D(t) = Π_j (1 + u_j(t)²) ≥ 1` is known to the reduction, and `Q(t) = |⟨x⊕a| Π_j (I − iu_j(t)h_j)² |s⟩|²` is a real polynomial of degree `≤ 4M`.*

*Proof.* Lemma W1, gate by gate. The amplitude `A(t) = ⟨x⊕a| Π_j (I − iu_j(t)h_j)² |s⟩` is a polynomial of degree `≤ 2M`. For real `t`, `|A(t)|² = A(t)·Ā(t)`, where `Ā` is `A` with conjugated coefficients. ∎

> **Lemma W4 (closeness).** *If `u^r ~ Cauchy(0,1)^{⊗M}`, `|u*_j| ≤ 1` and `1/2 ≤ t ≤ 1`, then `TV(law θ(t), U[0, 2π)^M) ≤ (1 − t)M/√2`.*

*Proof.* The map `θ ↔ u` is a bijection off a null set, so it suffices to compare the laws of `u`. Here `u_j(t) ~ Cauchy((1 − t)u*_j, t)`. The Chyzak–Nielsen closed form [94],
```
KL(Cauchy(μ₁,γ₁) ‖ Cauchy(μ₂,γ₂)) = log( ((γ₁+γ₂)² + (μ₁−μ₂)²) / (4γ₁γ₂) ),
```
gives `KL_j = log(1 + (1 − t)²(1 + u*_j²)/(4t)) ≤ (1 − t)²/(2t) ≤ (1 − t)²`. Pinsker's inequality then gives `TV_j ≤ (1 − t)/√2`, and TV is subadditive over independent coordinates. ∎

The bound is nearly tight per gate. For a single gate at `1 − t = 10⁻³`, the exact TV (by quadrature) is `3.2·10⁻⁴` for `u* = 0` and `4.5·10⁻⁴` for `u* = 1`. The Pinsker values are `3.5·10⁻⁴` and `5.0·10⁻⁴`, and the bound gives `7.1·10⁻⁴`. Summing the KL divergence over the independent coordinates and applying Pinsker once gives the sharper `TV ≤ (1 − t)√(M/2)`. It would enlarge `Δ` by a factor `√M` and lower the leading constant of `A(M)` from 12 to about 10; we keep the simpler per-gate bound.

**Worst case.** For a 3-CNF formula `φ` on `k` variables, let `R_φ` be a reversible Toffoli circuit that writes `φ(x)` into an output qubit and returns its scratch qubits to `|0⟩`. Set `V_φ = (H^{⊗k} ⊗ X_out)·R_φ·(H^{⊗k} ⊗ I)`. Then `⟨0|V_φ|0⟩ = #φ/2^k ≥ 0`, so `p⋆ := |⟨0|V_φ|0⟩|² = (#φ)²/4^k` determines `#φ`. `V_φ` is a polynomial-size Clifford+T circuit: `Toffoli = H·CCZ·H`, and CCZ needs seven T gates and no ancilla (`core/stabilizer.py: ccz_gates`). After padding with idle qubits there is a polynomial `g(n)` such that computing `p⋆` for `n`-qubit circuits of size `≤ g(n)` is `#P`-hard, both exactly and to additive error `4^{−k}/4`, because the values lie on the grid `4^{−k}ℤ`. Write `L*(n) := L*(n, g(n)) = 9B(n)(g(n) + n² + 3n)`.

> **Theorem W2A (average-case `#P`-hardness of exact computation; proved, real-number model).** *Let `(I_n)` be instances accepted by the cost-bounded certificate and computable in `poly(n)` time. Let `L ≥ L*(n)`, `M = Lm`, and let `β = β(n) ≥ 4` be a polynomial. If a deterministic oracle `𝒪` satisfies `Pr_{C←𝒟_L}[𝒪(C) = p_C(0ⁿ)] ≥ 3/4 + 1/β` for all sufficiently large `n`, then `P^#P ⊆ BPP^𝒪`. (If the instances are given as advice instead, the conclusion is `P^#P ⊆ BPP^𝒪/poly`.) By hiding, the same holds for an oracle that is exact on a `3/4 + 1/β` fraction of pairs `(C, x)`. Model: as in [88], instances are real vectors — here in Cayley coordinates — and the reduction is a BSS machine (exact field operations and comparisons) on Boolean inputs.*

*Proof.* Given `V = V_φ`, run `T = ⌈β² ln(1/η)/2⌉` independent trials of the following:
1. Sample `s` and `a` uniformly and compute `θ*` (Lemma W2), reduced so that `|u*| ≤ 1`.
2. Sample `u^r ~ Cauchy(0,1)^{⊗M}`. Set `d = 4M`, `K = ⌈8βd⌉`, `e = ⌊(K − d − 1)/2⌋` and `Δ = 1/(2√2βM)`, and fix distinct points `t_1, …, t_K ∈ [1 − Δ, 1]`.
3. Query `𝒪` on `C_i = (s, θ(t_i), a)` and set `Q̃_i = 𝒪(C_i)·D(t_i)²`.
4. Decode `{(t_i, Q̃_i)}` with Berlekamp–Welch (degree `d`, at most `e` errors) and output `Q̂(0)/D(0)²`.

Return the value output by a strict majority of trials, and read off `#φ` from `p⋆ = (#φ)²/4^k`.

*Correctness:*
- *Each query is nearly random.* By Lemma W4, every `C_i` is within `MΔ/√2 = 1/(4β)` of `𝒟_L`. Hence `Pr[𝒪(C_i) ≠ p_{C_i}(0ⁿ)] ≤ 1/4 − 1/β + 1/(4β) = 1/4 − 3/(4β)`.
- *The correct values interpolate to `p⋆`.* By Lemma W3, the values `Q(t_i) = p_{C_i}(0ⁿ)·D(t_i)²` lie on one polynomial of degree `≤ d`. By Lemma W2, `Q(0)/D(0)² = p_{(s,θ*,a)}(0ⁿ) = p⋆`.
- *A single trial succeeds with probability above 1/2.* Berlekamp–Welch returns `Q` whenever at most `e` answers are wrong (`K ≥ d + 2e + 1`). By Markov's inequality, with `e + 1 ≥ (K − d)/2`,
  ```
  Pr[more than e wrong] ≤ (1/2 − 3/(2β))·K/(K − d) ≤ (1/2 − 3/(2β))·8β/(8β − 1) ≤ 1/2 − 1/β.
  ```
  The last step is exact: `(1/2 − 1/β) − (1/2 − 3/(2β))·8β/(8β − 1) = (7/2 + 1/β)/(8β − 1) > 0`. So each trial outputs `p⋆` with probability `≥ 1/2 + 1/β`, independently of the other trials.
- *Majority vote.* By Hoeffding's inequality, the strict majority equals `p⋆` except with probability `≤ η`. All other steps take time polynomial in `n`. ∎

> **Corollary W2A-R (robust version; proved in the real-number model, bit model sketched).** *In the setting of Theorem W2A, suppose `𝒪` satisfies `Pr_{C←𝒟_L}[ |𝒪(C) − p_C(0ⁿ)| ≤ ε ] ≥ 1 − 1/(8(4M + 1))` for some `ε ≤ 2^{−(A(M) + 2k + 2)}`, where*
> ```
> A(M) = log₂ Λ_{4M} + 2M·log₂(1 + (32M/π)²) + 4M·log₂(32√2·(4M + 1)·M)  ≤  12·M·log₂M + 47·M,
> Λ_d ≤ (2/π)·ln(d + 1) + 1   (Lebesgue constant of d + 1 Chebyshev nodes).
> ```
> *Then `P^#P ⊆ BPP^𝒪`. In words: average-case `#P`-hardness persists up to additive error `2^{−O(M log M)}`.*

*Proof.* The reduction uses `K = d + 1` Chebyshev nodes on `[1 − Δ′, 1]`, with `Δ′ = 1/(8√2KM)`, and no error correction.
- *Good event.* Let `G` be the event that all `K` answers are `ε`-accurate and every `|u^r_j| ≤ T := 32M/π`. By Lemma W4 and a union bound, `Pr[some answer is inaccurate] ≤ K(1/(8K) + MΔ′/√2) = 3/16`. Also `Pr[some |u^r_j| > T] ≤ M·(2/π)·arctan(1/T) ≤ 2M/(πT) = 1/16`. Hence `Pr[G] ≥ 3/4`.
- *Error at the nodes.* On `G`, `|u_j(t_i)| ≤ T`. Therefore `D(t_i)² ≤ (1 + T²)^{2M}` and `|Q̃_i − Q(t_i)| ≤ ε(1 + T²)^{2M}`. The interpolant `Q̂` through the nodes satisfies `sup_{[1−Δ′, 1]} |Q̂ − Q| ≤ Λ_d·ε(1 + T²)^{2M}`, where `Λ_d` is the Lebesgue constant of the Chebyshev nodes [96].
- *Extrapolation to `t = 0`.* `Q̂ − Q` has degree `≤ d`, so Chebyshev's extremal property [96] gives `|Q̂(0) − Q(0)| ≤ |T_d(2/Δ′ − 1)|·sup|Q̂ − Q| ≤ (4/Δ′)^d·Λ_d·ε(1 + T²)^{2M} = 2^{A(M)}·ε`. Paturi's lemma, used in the earlier robust versions of BFNV and Movassagh [88], would give `2^{O(M³)}` here.
- *Rounding.* Since `D(0) ≥ 1`, `|Q̂(0)/D(0)² − p⋆| ≤ 2^{A(M)}·ε ≤ 4^{−k}/4`, so rounding to `4^{−k}ℤ` returns `p⋆`.
- *Amplification.* The median of `O(log 1/η)` trials, each correct with probability `≥ 3/4`, is wrong with probability `≤ η`.
- *Bit model (sketch, not a proof).* A Turing-machine reduction cannot sample continuous Cauchy endpoints or compute exact truncations, so its queries follow a discrete law, and Lemma W4 does not apply verbatim. In the bit model the oracle receives `b`-bit truncations of the angles, with its guarantee stated against `p_C` of the untruncated circuit; since `|∂p/∂θ_j| ≤ 2`, an oracle that is `ε/2`-accurate on the truncated circuit meets it once `4πM·2^{−b} ≤ ε/2`. The standard repair runs as follows. Couple `ũ = tan(π(V − 1/2))`, with `V` on a `2^{−b′}` grid, to the continuous endpoint. On `G` the angles then move by at most `2π(1 + T²)2^{−b′}`. Each `θ_j(t_i)` has bounded density, so the probability that any of the `KM` angles crosses a truncation boundary is `O(KM(1 + T²)2^{b − b′})`, and `b′ = b + O(log KMT)` suffices. The oracle then answers the path polynomial built from `ũ` within `ε + 4πM(1 + T²)2^{−b′}`, while `Q(0)` and `D(0)` do not depend on the endpoint. Finally, use rational nodes with a Lebesgue-constant bound, and spend the unused part of the `4^{−k}/4` rounding slack on arithmetic error. Kondo–Mori–Movassagh [92] treat this level of detail the same way (they "ignore rounding issues"). ∎

**Where this sits:**
- *Relation to the literature.* Theorem W2A is the `𝒞_B` instance of the exact average-case hardness of random circuit sampling. Bouland–Fefferman–Nirkhe–Vazirani [88] prove the latter for Taylor-truncated discretizations of Haar gates, with success fraction 8/9. Movassagh [88] proves it for exact Haar circuits along a Cayley path, with the same `3/4 + 1/poly` fraction as Theorem W2A.
- *What is specific to `𝒞_B`.* The embedding (Lemma W2): worst-case instances enter every instance accepted by the cost-bounded certificate through the compiler, under stabilizer and mask randomization. The cost bound is needed, because without it compile costs are unbounded (up to `1.8·10⁶` rotations for one Pauli rotation at `n = 5`; §7.7). The closed-form Cauchy closeness (Lemma W4) is a convenience, not a new idea: random-angle paths already appear in Krovi [93] for random-phase IQP and QAOA circuits.
- *Robustness.* Corollary W2A-R is the `𝒞_B` case of Kondo–Mori–Movassagh [92], Theorem 1: additive error `2^{−Ω(m log m)}` on a `1 − O(1/m)` fraction under BPP reductions, proved the same way (a union bound over the nodes, then extrapolation). Bouland–Fefferman–Landau–Liu [91] tolerate a constant fraction `η < 1/4` with a robust Berlekamp–Welch decoder, under `BPP^NP` reductions. Krovi [93] obtains `2^{−O(m)}` with a constant failure fraction under BPP reductions, by robust regression (Kane–Karmalkar–Price). Whether Krovi's method transfers to `𝒞_B` is open; it would improve Corollary W2A-R in both respects.
- *Limitations.* In terms of `n`, `M = L·(C(n,3) + C(n,4)) = Θ(n⁴L)`. The tolerated error is therefore far smaller than the `2^{−O(n log² n)}` that Mathur–Kerenidis [80] prove for log-depth fermionic linear optics. The theorems cover continuous angles; for a `q`-bit grid the path leaves the grid, and the grid version is open. The distance to Conjecture AH (relative error `1/poly`, i.e. additive error `≈ 2^{−n}/poly`) remains open here, as for every other sampling proposal (O1).

**Measured** (`reproduce_v5_numerics.py --only w2a`; tests in `TestWorstToAverage`):
- *Embedding (Lemma W2).* The test circuit is the IQP-form circuit `V = H^{⊗4} D_f H^{⊗4}` for a cubic `f` over `F₂`. Here `D_f = diag((−1)^{f(x)})` uses 7-T CCZ gates, `⟨0|V|0⟩ = gap(f)/16` and `p⋆ = 1/16`. With random `(s, a)`, `X^a U(θ*)|s⟩ = e^{iφ} V|0⟩` holds to `6·10⁻¹⁵` at `n = 5…8`. The packed depth is 8.2k–11.1k layers at `n = 5, 6` and 2.8k–4.1k layers at `n = 7, 8`. That is `M = 1.2–5.1·10⁵` rotation slots, of which 5.6k–22k are nonzero; compilation gets cheaper as `n` grows (§7.7).
- *Exact end-to-end decoding.* Steps 2–4 were run in exact rational arithmetic on one full layer: `M = m = 15/35/70` at `n = 5/6/7`, so the degree is `60/140/280`. The targets are 12-bit dyadic approximations of `tan(θ*/2)` for `θ*` on the `q = 4` grid, so they lie off the grid. Queries are made in Cayley coordinates, and the nodes are equispaced on `[1/2, 1]` with `K = 4M + 2e + 1`, not the theorem's `⌈8βd⌉` points on `[1 − Δ, 1]`. The experiment therefore validates Lemma W3 and exact Berlekamp–Welch decoding on `𝒞_B` instances, not the reduction with the theorem's parameters. The oracle is exact except on a fixed pseudo-random set of instances of density 10–20%. Berlekamp–Welch over ℚ is implemented by decoding modulo `2⁶¹ − 1` to locate the agreement set, followed by exact interpolation and exact verification. Every trial recovered `p(0)` as the identical rational number:
  - `n = 5`: 10/10 trials, with 9–25 of 91 or 111 answers corrupted;
  - `n = 6`: 3/3 trials, with 16–20 of 201 corrupted;
  - `n = 7`: 1/1, with 40 of 381 corrupted.

  The recovered values agree with floating-point simulation to `10⁻¹⁶`.
- *Robust parameters.* At the measured `M`, `A(M)` (computed with the exact `|T_d|`) is `3.7·10⁷` bits at `n = 5` and `1.4·10⁸` bits at `n = 8`, within 2% of `12M log₂M + 47M`. With `β = 8`, the exact theorem uses `K = 3.8·10⁷` points at `n = 5` and has per-trial success probability `≥ 0.68`.

#### Why the v4.x single-output puzzle fails (kept for the record)

1. *Correctness:* re-running the honest key reproduces a single recorded outcome only with probability `Σ_x p(x)² ≈ 2/2ⁿ` (measured 0.078 at `n=5`, 0.031 at `n=6`).
2. *Trivial keys:* with `θ′` unconstrained, the all-zero-angle key (identity circuit) and the basis state `|m⟩` verify with probability 1.
3. *Multi-sample TV check:* polynomially many samples from anticoncentrated distributions over `2ⁿ` outcomes are almost surely distinct, so the empirical TV distance between the recorded and fresh samples is ≈ 1 even for the honest key.
4. *Security proof:* used the gauge floor as a lower bound (§7.1), and its "classical" simulator ran the quantum circuit.

#### Classical attack study (O6, started in v5.2; revised in v5.5 after an internal review)

**Figures of merit.**
- An attack is a classical algorithm that outputs a string `z ∼ q_C`. Its XHOG score is `E_{z∼q_C}[2ⁿ p_C(z)]`. The honest sampler scores about 2, uniform guessing exactly 1, and Construction C1 needs an average of at least `b = 3/2`.
- For an attack that prepares a pure approximation `ψ′` of the output state, the relevant figure is the fidelity `F = |⟨ψ′|ψ⟩|²`. How the attacker uses `ψ′` matters (v5.5):
  - *sampling* from `|ψ′|²` scores about `1 + F`;
  - *post-selection*, outputting the heaviest of `K` candidate strings under `|ψ′|²`, scores about `1 + F(H_K − 1)`, where `H_K` is the `K`-th harmonic number. This is the white-noise model: if `ψ′ = √F ψ + √(1−F) ψ_⊥` with Porter–Thomas amplitudes, then `E[2ⁿp | 2ⁿq = y] = 1 − F + Fy`, and the largest of `K` exponentials has mean `H_K`.
  - With `K = 2ⁿ`, `H_K ≈ n ln 2 + γ`, where `γ` is Euler's constant. So an exact simulator scores about `n ln 2 + γ`, not 2. Winning C1 on every circuit needs only `F ≈ 0.5/(n ln 2 + γ − 1)`: 0.098 at `n = 8` and 0.012 at `n = 60`.
- The best linear estimator of `p_C(0ⁿ)` built from `ψ′` improves the mean squared error by about `F²·Var(p) ≈ F²·2^{−2n}`. An efficient attack would therefore start to falsify XQUATH(𝒞_B) at `F ≳ 2^{−n/2}`.

**Attack classes and their decay laws.** All laws were checked against statevector emulations at `n = 6–14` with `L = 1`. Over the 14 settings with predicted `F ≥ 0.05`, the mean relative deviation is 3.4% and the maximum 14%. Below `F ≈ 2^{−n}`, the measurements sit at the random-overlap floor.

| Attack | Classical cost | Fidelity law |
|---|---|---|
| Clifford rounding: every angle to the nearest `kπ/4`, then Gottesman–Knill | `poly(n)` | `F ≈ Π_j cos²δ_j`, with `δ_j` the rounding offsets; `E[cos²δ] = 0.950`, a factor `2^{−0.074}` per rotation on average; the typical rate is `E log₂cos²δ = −0.075` bits per rotation |
| Near-Clifford: keep the gates with the largest `|δ_j|` exact, round the rest | sum over Cliffords, `Π_{kept} ξ(R(2θ_j))` with `ξ(R(φ)) = (cos(φ/2) + tan(π/8)·sin(φ/2))²` [97] | the same law, over the rounded gates only |
| Pauli-path truncation: keep the paths with `≤ w` sine factors | `Σ_{k≤w} C(M, k)` paths | `F ≈ Pr[Σ_j Bernoulli(sin²θ_j) ≤ w]`; `F ≈ 1/2` needs `w ≈ M/2` |
| Gate omission at a qubit cut, then exact simulation of the rest (*omission*) or a product of the two patch marginals (*patching*) [78] | `2^{size of the larger patch}` | `F ≈ Π_{omitted} cos²θ_j`: `2^{−#omitted}` on average, `2^{−2·#omitted}` typically (`E log₂cos²θ = −2`). In Jordan–Wigner the balanced cut keeps only `[C(n/2,3) + 2·C(n/2,4)]/[C(n,3) + C(n,4)] ≈ 1/8` of the rotations, because degree-3 supports reach qubit 0 (formula checked against the generator supports) |
| Low-degree samplers: output distribution with Fourier support on sets of size `≤ k` | any | Proposition FS below: advantage `≤ n^k 2^{−n/2}` |
| Full-support samplers built from few-body correlators, e.g. the *sign sampler* (`z_i = 1` iff `⟨Z_i⟩ < 0`) or the argmax of the degree-`≤ k` Fourier truncation (v5.5) | needs exact `k`-body correlators, which are themselves hard (Remark XQ) | outside Proposition FS: they beat its bound at small `n`, with an excess that decays (table below); no asymptotic bound is proved |
| Post-selection on any attack: output the heaviest candidate under the attacker's own `|ψ′|²` (v5.5) | that of the attack, plus locating the heaviest string (up to `2ⁿ` amplitude evaluations; granted for free in the emulations) | `≈ 1 + F(H_K − 1)` |
| Majorana propagation [103] and Pauli propagation [99]: Heisenberg evolution of `Z_S`, truncated by monomial length, Pauli weight or coefficient size (v5.5) | polynomial in the number of kept terms | Remark MP below: XQUATH gain `≤` captured Heisenberg weight `× 2^{−2n}/(2ⁿ+1)`; one layer already makes the captured weight Haar-like at `n ≥ 8` |
| Near-Gaussian simulators (fermionic linear optics plus magic) [100]: round every angle to the nearest multiple of `π/2` — the only Gaussian points of a degree-3/4 rotation, a subset of its Clifford points `kπ/4` — or expand each gate as `cos θ·I − i sin θ·γ_S` | `Π_j (1 + |sin 2θ_j|)` for the two-term expansion: 0.683 bits per rotation, against 0.153 for the stabilizer extent. The random stabilizer input adds its own Gaussian extent | Gaussian rounding: `F ≈ Π_j cos²δ_j` with offsets up to `π/4`; `E[cos²δ] = 1/2 + 1/π = 0.818`, a factor `2^{−0.29}` per rotation on average (typical rate `−0.317` bits), about four times Clifford rounding's loss |
| Exact statevector simulation | about `M·2^{n+3}` operations and `2^{n+4}` bytes | `F = 1` |

Tensor networks give no known improvement over statevector simulation here.
- Every balanced qubit cut is crossed by at least 7/8 of the rotations, and each crossing rotation (`cos θ·I − i sin θ·P_A ⊗ P_B`) contributes a bond of dimension 2. Spatial splittings, including Schrödinger–Feynman, therefore cost `2^{Θ(M)}`.
- A contraction-order search was run on the exact amplitude network. The network makes each rotation a single hyperedge and absorbs diagonal factors into the wires, and it is verified against the statevector. The search used cotengra's hyper-optimiser [102] with 4 greedy trials per network (`max_repeats = 4`); the partition-based `labels` method did worse in trial runs. The best orders found have width 11/13/20 and log₂ cost 16.0/20.2/28.7 at `n = 6/8/10`. Contracting the same network in circuit order (statevector simulation) gives width 7/9/11 and log₂ cost 15.4/19.3/22.9. So the generic optimiser falls further behind as `n` grows. A longer search during the v5.5 internal review agreed: 128 greedy and greedy-plus-labels trials with subtree reconfiguration found widths 13 and 18 at `n = 8, 10`, still above circuit order. This is evidence, not a lower bound: we know of no method that contracts these all-to-all networks with width below `n` [101].

> **Proposition FS (samplers with fixed low-degree Fourier support fail; proved).** *Let `𝒮` be a family of nonempty subsets of `[n]`, fixed in advance. Let `q_C` be the output distribution of any sampler, of unbounded power and depending arbitrarily on `C`, whose Fourier coefficients `q̂_C(S) = E_{x∼q_C}[(−1)^{S·x}]` vanish outside `𝒮 ∪ {∅}`. Then `E_{C←𝒞_B} E_{z∼q_C}[2ⁿ p_C(z)] ≤ 1 + |𝒮|/√(2ⁿ + 1)`. For degree-`≤ k` samplers, `|𝒮| ≤ n^k`, so the XHOG advantage is at most `n^k 2^{−n/2}`.*

*Proof.* Let `p̂_C(S) = Σ_x p_C(x)(−1)^{S·x} = ⟨Z_S⟩`, the expectation of `Z_S` in the output state.
- Fourier inversion gives the exact identity `2ⁿ Σ_x q_C(x) p_C(x) = Σ_S q̂_C(S) p̂_C(S)`.
- The `S = ∅` term equals 1, and `|q̂_C| ≤ 1`. So the score minus 1 is at most `Σ_{S∈𝒮} |p̂_C(S)|`.
- Fix the angles and the mask, and set `O = V†Z_S V`, which is traceless with `O² = I`. Since stabilizer states form a 2-design, `E_s[p̂_C(S)²] = (Tr(O)² + Tr(O²))/(2ⁿ(2ⁿ + 1)) = 1/(2ⁿ + 1)`.
- Jensen's inequality, `E|X| ≤ √(E X²)`, completes the proof. ∎

The identity and `E_s[p̂(S)²] = 1/(2ⁿ+1)` are verified exactly in the tests: all 1080 stabilizer states at `n = 3`, with a Haar-random `V`.

> **Corollary FS-R (robust version; proved, v5.5).** *Suppose the sampler's output distribution satisfies `‖q_C − g_C‖₁ ≤ η` for some function `g_C` with Fourier support in `𝒮 ∪ {∅}`, `ĝ_C(∅) = 1` and `|ĝ_C| ≤ 1` (`g_C` need not be a distribution). Then `E[score] ≤ 1 + |𝒮|/√(2ⁿ+1) + η·(6·2ⁿ)^{1/3}`.*

*Proof.*
- The score of `q_C` differs from `2ⁿΣ_x g_C(x)p_C(x) = Σ_S ĝ_C(S)p̂_C(S)` by at most `η·2ⁿ max_x p_C(x)`.
- The first term obeys the bound of Proposition FS, whose proof used only `|ĝ| ≤ 1`.
- By Jensen and the exact third moment of Proposition AC, `E[2ⁿ max_x p] ≤ (E Σ_x (2ⁿp(x))³)^{1/3} = (6·2^{3n}/((2ⁿ+1)(2ⁿ+2)))^{1/3} < (6·2ⁿ)^{1/3}`. ∎

The corollary is useful only when `η ≪ 2^{−n/3}`.

*Scope of Proposition FS (corrected in v5.5).* The proof covers only samplers whose **output distribution** has Fourier support in a fixed `𝒮`. v5.2–v5.4 said "samplers built from few-body correlation functions"; that was false.
- *What it covers.*
  - The bound does not depend on depth.
  - It covers degree-`≤ k` mixtures such as the low-degree samplers emulated below.
  - Through Corollary FS-R, it covers samplers within small `ℓ₁` distance of a low-degree function.
  - The low-weight Pauli-path algorithm of Aharonov–Gao–Landau–Liu–Vazirani [98] is covered only in this robust sense. Its truncated function `q̄` "is not necessarily a distribution", and samples are drawn from a distribution `ℓ₁`-close to it (BMS17, their Lemma 10). Corollary FS-R needs that distance to be `≪ 2^{−n/3}`.
- *What it does not cover.*
  - *Samplers that post-process few-body information.* These have full Fourier support. The sign sampler (`z_i = 1` iff `⟨Z_i⟩ < 0`) uses only the `n` one-body correlators. Yet it scores 2.05 ± 0.03 at `n = 6` and 1.56 ± 0.04 at `n = 8`, against the singleton bounds 1.74 and 1.50. The argmax of the exact degree-2 truncation scores 3.58 at `n = 6` and 2.01 at `n = 12` (table below).
  - *Mechanism.* The low-degree part of `p` at the chosen string still obeys the FS bound. The excess is high-degree mass, correlated with the signs of the low-degree coefficients through the third moment `E_s[p̂(S)p̂(T)p̂(S△T)] = 2/((2ⁿ+1)(2ⁿ+2)) > 0`. This follows from a 3-design computation: only the two 3-cycles contribute, because `Z_S Z_T Z_{S△T} = I`. It is checked exactly over all 1080 stabilizer states at `n = 3`, for any `V` and mask. A second-moment argument cannot see it.
  - *Status.* The excess decays quickly with `n` (table below). These samplers also presuppose exact correlators, which XQUATH(𝒞_B) says cannot be predicted (Remark XQ). But no asymptotic bound is proved for samplers that are arbitrary functions of the `𝒮`-coefficients. This is open, under O6.
  - *Pauli propagation [99].* It also estimates high-weight observables such as marginal projectors, which give full-support samplers. Its proved guarantees assume locally scrambling layers, which 𝒞_B's fixed-generator layers are not. Remark MP treats propagation methods directly.
  - At `L = 0` the output is a stabilizer state, which Gottesman–Knill samples exactly.

> **Remark MP (Majorana and Pauli propagation against XQUATH; v5.5).** *Fix the angles and the mask, and expand `O_S = U†Z_S U = Σ_Q c_Q(S)·Q` over Pauli strings (equivalently, Majorana monomials), with `Σ_Q c_Q(S)² = 1`. In the notation of Remark XQ, let an attacker predict `x_S = ⟨s|O_S|s⟩` by `y_S = ⟨s|A_S|s⟩`. Here `A_S` is any operator supported on a set `V_S` of strings, chosen from `(θ, a)` without looking at `s`. Three methods have this form:*
> - *Majorana propagation [103], truncated by monomial length;*
> - *Pauli propagation [99], truncated by weight or by coefficient size;*
> - *length truncation in the Schrödinger picture, since `⟨s|Q|s⟩ = 0` unless `±Q` stabilises `s`.*
>
> *Then*
> ```
> E_s[2 x_S y_S − y_S²] ≤ w_S/(2ⁿ + 1),    w_S = Σ_{Q∈V_S} c_Q(S)²,
> ```
> *with equality at `A_S = Π_{V_S} O_S`. Such an attack therefore gains at most `2^{−2n}(2ⁿ+1)^{−1} Σ_{S≠∅} w_S` in the XQUATH mean squared error. Falsifying XQUATH(𝒞_B) this way requires capturing a total Heisenberg weight `Σ_S w_S = Ω(1)`.*

*Proof.*
- For a state 2-design, `E_s[⟨s|A|s⟩⟨s|B|s⟩] = (Tr(AB) + Tr A·Tr B)/(2ⁿ(2ⁿ+1))`.
- An identity component in `A_S` only adds `−a₀²`, so take `A_S = Σ_{Q∈V_S} a_Q Q`, traceless.
- Then `E_s[x_S y_S] = Σ a_Q c_Q/(2ⁿ+1)` and `E_s[y_S²] = Σ a_Q²/(2ⁿ+1)`.
- Completing the square, `2⟨a, c⟩ − ‖a‖² ≤ ‖Π_{V_S}c‖² = w_S`. ∎

This is checked exactly over all 1080 stabilizer states at `n = 3`, for random sets `V` (`TestProofChecks`).

*How much weight can be captured.* The table gives the exact weight of `O_S` for a single-qubit `S` after one layer (`L = 1`; `reproduce_v5_numerics.py --only attacks`; 40/20/6 instances). It is compared with a Haar-random `V†Z_S V`: exact class counts, and top-`K` by sampling. "Top `K`" is the largest weight that any adaptively chosen set of `K` strings can capture, so it bounds every truncation rule that keeps `K` terms.

| `n` (`M`) | Majorana length `≤ 2 / 4 / 6` | Haar | Pauli weight `≤ 1 / 2 / 3` | Haar | top `K = n² / n³ / n⁴` | Haar |
|---|---|---|---|---|---|---|
| 6 (35) | 0.020 / 0.188 / 0.616 | 0.019 / 0.194 / 0.613 | 0.0049 / 0.037 / 0.162 | 0.0044 / 0.037 / 0.169 | 0.33 / 0.63 / 0.94 | 0.076 / 0.29 / 0.80 |
| 8 (126) | 0.0021 / 0.039 / 0.227 | 0.0021 / 0.038 / 0.227 | 3.9e-4 / 4.3e-3 / 0.027 | 3.7e-4 / 4.2e-3 / 0.027 | 0.0125 / 0.070 / 0.325 | 0.0124 / 0.069 / 0.325 |
| 10 (330) | 1.9e-4 / 5.9e-3 / 0.058 | 2.0e-4 / 5.9e-3 / 0.058 | 3.1e-5 / 4.1e-4 / 3.4e-3 | 2.9e-5 / 4.1e-4 / 3.5e-3 | 1.6e-3 / 0.012 / 0.081 | 1.6e-3 / 0.012 / 0.081 |

*How to read it:*
- From `n = 8` on, a single layer makes every single-qubit Heisenberg operator Haar-like at the level these attacks see. The weight on short Majorana monomials, the weight on low-weight Paulis, and even the best adaptive `K`-sparse capture all match the Haar values to within a few percent.
- For a Haar-like `O_S`, any `K = poly(n)` kept strings capture `w_S = O(K·n/4ⁿ)`. Summed over the `2ⁿ` correlators, the gain is `2^{−3n}·poly(n)·2^{−n}`, far below the `2^{−3n}` scale.
- At `n = 6` the operators are still sparse: 36 strings capture 0.33, against 0.08 for Haar. This is consistent with XQUATH(𝒞_B) failing at tiny sizes (Remark XQ).
- *Why this should persist.*
  - Every non-identity string anticommutes with at least 7, 24 and 54 of the `M` = 35, 126 and 330 generators of one layer at `n = 6, 8, 10`. That is `Θ(n³)`: the generators containing one particular Majorana.
  - On average, each such uniform-angle rotation moves half of a monomial's weight to a product monomial (`E cos²2θ = 1/2`).
  - That product is longer unless the overlap is at least two Majoranas. Only `O(ℓ³n)` of the `Θ(n⁴)` generators have such an overlap with a monomial of length `ℓ`.
- This is evidence at `n ≤ 10` plus a heuristic, not a proof for all `n`.

**Emulated XHOG scores** (continuous angles, `L = 1`; `reproduce_v5_numerics.py --only attacks`; means over 12/12/8/6/4 instances). These are scores of *sampling* attackers; post-selection is in the next table. The log₂ classical cost is given in brackets.

| `n` (`M`) | honest | Clifford rounding [poly] | near-Clifford, half kept | near-Clifford, ¾ kept | path, `w = M/2` | omission / patching | degree-2 sampler (implemented) | exact simulation [log₂ ops] |
|---|---|---|---|---|---|---|---|---|
| 6 (35) | 2.09 | 1.16 | 1.83 [3.6] | 2.05 [4.9] | 1.55 [34] | 1.02 / 1.00 | 1.31 | [14.1] |
| 8 (126) | 1.99 | 1.00 | 1.41 [13.2] | 1.90 [17.6] | 1.43 [125] | 1.00 / 1.00 | 1.14 | [18.0] |
| 10 (330) | 1.95 | 1.00 | 1.11 [34.7] | 1.70 [46.5] | 1.48 [329] | 1.00 / 1.00 | 1.06 | [21.4] |
| 12 (715) | 2.00 | 1.00 | 1.00 [75.4] | 1.55 [101] | — | 1.00 / 1.00 | 1.02 | [24.5] |
| 14 (1365) | 2.00 | 1.00 | 1.00 [143] | 1.34 [191] | — | 1.01 / 1.00 | 1.01 | [27.4] |

*How to read it:*
- Clifford rounding stays far below the threshold for every `n ≥ 6`: 1.16 at `n = 6`, about 1.00 beyond. At `n = 6` its fidelity (0.19) does exceed the XQUATH level `2^{−3}`; XQUATH(𝒞_B) is an asymptotic statement, and it fails at such tiny sizes.
- A *sampling* attacker using near-Clifford passes 1.5 only when between half and three-quarters of the gates are kept exact. That costs log₂ 13–18 at `n = 8`, 35–47 at `n = 10` and 75–101 at `n = 12`, and more than three-quarters (above 191) at `n = 14`. A *post-selecting* attacker needs far less (next table): half kept already gives 4.30, 2.87 and 1.79 at `n = 6, 8, 10`.
- *Units.* The costs in brackets count stabilizer terms. Each term costs about `M·n²` further operations (`2^{13}` at `n = 8`), and norm estimation a further `δ^{−2}` [97, Eq. (14)].
  - So near-Clifford at `n = 8` costs about `2^{26}`–`2^{31}` operations, against `2^{18}` for exact simulation.
  - Counting these per-term costs, exact simulation is the cheapest known attack from `n = 8` on, and the gap grows with `M = Θ(n⁴L)` (next tables).
  - v5.2–v5.4 compared mixed units and said "from `n ≈ 9`".
- Omission and patching never exceed 1.02.
- *Low-degree samplers.*
  - The implemented degree-2 sampler (`u + λ(g − u)`) stays at `1 + O(n²/2ⁿ)`, but it is not optimal.
  - The LP optimum over *all* distributions with Fourier support on sets of size `≤ 2` is 1.60, 1.35, 1.19 and 1.10 at `n = 6, 8, 10, 12`. Its excess shrinks by a factor of about 0.55 per two qubits, close to the `2^{−n/2}` rate of Proposition FS. So the bound's exponential rate cannot be improved, although its polynomial prefactor is loose.
  - Exact single-qubit marginals give `1 + n/(2ⁿ+1)`. That follows from `E[p̂(S)²] = 1/(2ⁿ+1)`, not from Proposition FS: a product of marginals has full Fourier support.

**Post-selection and full-support samplers (v5.5).**
- *Sources.* Argmax scores are for the same emulated attacks (12/12/8/6/4 instances). Full-support samplers use 3000/1500/400/100 instances at `n = 6/8/10/12`, with the LP on the first 200/200/100/50.
- Bounds and predictions are in brackets. `H_{2ⁿ}` is also the exact Haar value: for Haar states, `E[2ⁿ max_x p] = H_{2ⁿ}`.

| `n` | exact simulation + argmax [`H_{2ⁿ}`] | near-Clifford ¼ / ½ / ¾ kept: sampling → argmax | path `w = M/2`: sampling → argmax | sign sampler [FS bound, singletons] | argmax of degree-2 truncation [FS bound, `k = 2`] | degree-2 sampler: implemented / LP optimum |
|---|---|---|---|---|---|---|
| 6 | 4.69 [4.74] | 1.43 → 3.01 / 1.83 → 4.30 / 2.05 → 4.53 | 1.55 → 3.07 | 2.05 ± 0.03 [1.74] | 3.58 [3.60] | 1.28 / 1.60 |
| 8 | 6.13 [6.12] | 1.05 → 1.14 / 1.41 → 2.87 / 1.90 → 5.40 | 1.43 → 2.89 | 1.56 ± 0.04 [1.50] | 3.09 [3.25] | 1.14 / 1.35 |
| 10 | 7.66 [7.51] | 1.00 → 1.32 / 1.11 → 1.79 / 1.70 → 5.51 | 1.48 → 4.37 | 1.32 ± 0.07 [1.31] | 2.30 [2.72] | 1.05 / 1.19 |
| 12 | 8.69 [8.90] | — / 1.00 → 1.10 / 1.55 → 5.53 | — | 1.05 ± 0.10 [1.19] | 2.01 [2.22] | 1.02 / 1.10 |
| 14 | 10.0 [10.3] | — / 1.00 → 0.19 / 1.34 → 2.38 | — | — | — | — |

*How to read it:*
- An exact simulator that post-selects scores within 2.5% of `H_{2ⁿ} ≈ n ln 2 + γ` at every `n`.
- *Post-selection lifts every approximate attack.*
  - Over the 14 settings with `F ≥ 0.05`, the argmax scores agree with `1 + F(H_{2ⁿ} − 1)` to within 1.3 standard errors in 13.
  - The exception is `n = 14` with ¾ kept: 2.4 ± 0.5 against 4.2, from 4 instances.
  - These scores favour the attacker, because locating the heaviest of all `2ⁿ` strings under `|ψ′|²` is granted for free.
- *Full-support samplers.* The sign sampler and the degree-2 truncation argmax are the samplers of the FS scope paragraph.
  - Both beat the low-degree samplers by a wide margin, and the sign sampler beats the singleton FS bound at `n = 6, 8`.
  - Their excess decays with `n`, but at `n = 12` the degree-2 argmax still scores 2.0.
  - They presuppose exact 2-body correlators, which are not efficiently computable for 𝒞_B (Remark XQ, Remark MP).

**Costs at cryptographic sizes.** Analytic, from i.i.d. uniform angles, `L = 1`, all costs in log₂:

| `n` | `M` | exact statevector (ops / bytes) | near-Clifford to `F = 1/2` | near-Clifford to `F = 2^{−n/2}` (XQUATH level) | near-Clifford, `q = 4` grid, to `F = 1/2` | near-Gaussian two-term expansion | path truncation to `F = 1/2` | omission at the balanced cut (log₂ F) | honest CNOTs per layer (JW / ternary tree) |
|---|---|---|---|---|---|---|---|---|---|
| 20 | 5,985 | 35.5 / 24 | 890 | 813 | 664 | 4,090 | 5,985 | -5,445 | 1.2·10^5 / 8.1·10^4 |
| 30 | 31,465 | 47.9 / 34 | 4,774 | 4,577 | 3,586 | 21,462 | 31,465 | -28,280 | 8.6·10^5 / 5.0·10^5 |
| 40 | 101,270 | 59.6 / 44 | 15,452 | 15,080 | 11,555 | 69,205 | 101,270 | -90,440 | 3.6·10^6 / 1.8·10^6 |
| 50 | 249,900 | 70.9 / 54 | 38,108 | 37,501 | 28,547 | 170,589 | 249,898 | -222,300 | 1.1·10^7 / 4.9·10^6 |
| 60 | 521,855 | 82.0 / 64 | 79,801 | 78,909 | 59,603 | 356,198 | 521,855 | -462,985 | 2.7·10^7 / 1.1·10^7 |
| 80 | 1,663,740 | 103.7 / 84 | 254,648 | 253,010 | 189,938 | 1,135,221 | 1,663,740 | -1,471,080 | 1.1·10^8 / 3.8·10^7 |
| 100 | 4,082,925 | 125.0 / 104 | 624,935 | 622,321 | 466,124 | 2,786,521 | 4,082,924 | -3,602,725 | 3.4·10^8 / 9.9·10^7 |

Near-Clifford attacks cost about `0.15·M` bits whether the target is score 1.5 or the XQUATH level (about `0.11·M` on the `q = 4` grid), and the natural near-Gaussian expansion costs about `0.68·M`. Path truncation costs about `M` bits, and omission loses about `0.9·M` bits of fidelity. All three are `2^{Θ(n⁴L)}`, against `2^{n + O(log n)}` for exact simulation. (The Jordan–Wigner CNOT counts were corrected in v5.5: the degree-3 mean weight is `(n+1)/2 + 1`, not `(n+1)/2 + 2`; this changes only the `n = 30` entry at the precision shown.)

**Cost of breaking Construction C1 (v5.5).**
- Construction C1 uses `k` circuits, with `k` from the Maurer rule of Theorem C1(i): `k = 2130` at `λ = 64` and `4259` at `λ = 128`.
- A sampling simulator must simulate half of them.
- A post-selecting simulator outputs `argmax_x p_C(x)` on a fraction `f = (b − 1)/(n ln 2 + γ − 1)` of them and guesses uniformly on the rest.
- Costs are log₂ operations, with statevector simulation of each circuit.

| `n` | `f` | sampling, half of `k` (`λ = 64`) | post-selection, `⌈fk⌉` circuits (`λ = 64`) | post-selection (`λ = 128`) | near-Clifford to `F = f` (stabilizer terms; post-selecting) |
|---|---|---|---|---|---|
| 20 | 0.037 | 45.6 | 41.9 | 42.9 | 851 |
| 30 | 0.025 | 58.0 | 53.7 | 54.7 | 4,692 |
| 40 | 0.018 | 69.7 | 64.9 | 65.9 | 15,321 |
| 50 | 0.015 | 81.0 | 75.9 | 76.9 | 37,918 |
| 60 | 0.012 | 92.0 | **86.7** | 87.7 | 79,546 |
| 80 | 0.0091 | 113.7 | **108.0** | 109.0 | 254,248 |
| 100 | 0.0073 | 135.0 | 129.0 | **129.9** | 624,369 |

Post-selection lowers the near-Clifford rounding budget only from 1 bit to `log₂(1/f)`, about 5–7 bits, so those costs barely move.

**Concrete sizes, against known attacks (revised in v5.5).**
- *Best attack.* The best known classical attack is exact simulation with post-selection.
- *No memory–time trade-off is known.* Every rotation is a hyperedge spanning about `0.43n`–`0.45n` qubits in Jordan–Wigner, and no contraction order below width `n + 1` was found. v5.2–v5.4 claimed that tensor-network slicing trades memory for time; that was unsupported.
- *Cost at `n = 60`.* One circuit costs `2^{82}` operations and 16 EiB of memory. Construction C1 falls once 26 of its `k = 2130` circuits (`λ = 64`) are simulated. That is about `2^{86.7}` operations, not the `2^{92}` that v5.2–v5.4 gave for a sampling simulator. At `n = 80` it is `2^{108}`.
- *Recommendation.* Both figures are below the 112–128-bit levels standard for cryptographic parameters. 128-bit security at `λ = 128` needs `n ≈ 100` (`2^{129.9}`). We therefore recommend `n ≥ 100` with `L = 1` for 128-bit security against known attacks; `n = 60` gives about 87 bits.
- These are empirical estimates, not security proofs.

**Practicality caveat.** 𝒞_B is not a near-term design.
- One layer has `Θ(n⁴)` high-weight rotations. At `n = 60` that is about `2.7·10⁷` CNOTs in Jordan–Wigner, or `1.1·10⁷` with the ternary-tree encoding. At the recommended `n = 100` it is `3.4·10⁸` or `9.9·10⁷`.
- The encoding gauge is visible here. The encoding changes the honest cost by a factor of about 2.5, and leaves the classical hardness unchanged (Proposition R).
- Sparse certified layers with `poly(n) ≪ n⁴` rotations, which might bring the family toward the near-term regime, are open item O9.

**Second pass (v5.3): near-Gaussian simulators, the `q = 4` grid, and tensor networks.** Generated by `reproduce_v5_numerics.py --only attacks`; the tensor-network part needs `cotengra`.
- *Near-Gaussian.* Gaussian rounding was emulated at `n = 6–10`. Its scores are 1.00, 0.96, 1.01, with fidelity already at the `2^{−n}` floor; Clifford rounding at `n = 6` still keeps `F ≈ 0.2`. The reason is structural. Each rotation's Gaussian points (`kπ/2`) are a subset of its Clifford points (`kπ/4`), so a gate's Gaussian rounding offset is never smaller than its Clifford offset. Under the per-gate fidelity law, Gaussian rounding therefore cannot improve on Clifford rounding. The natural two-term expansion costs about 4.5 times more bits per gate than the stabilizer extent. It is at least as large gate by gate, automatically, since `{I, γ_S}` is itself a Clifford decomposition of the gate. *Caveat:* we do not know the optimal Gaussian extent of a degree-4 rotation in closed form, so the cost figure is for the natural decomposition.
- *`q = 4` grid* (angles `2πk/16`). Half the rotations are exactly Clifford and half are T-like, with offset `π/8`. The rounding offsets are exactly `0` or `π/8` (tested), and the fidelity law becomes `F ≈ cos²(π/8)^{#rounded T-like}`: with half the T-like gates rounded at `n = 6`, measured 0.270 against predicted 0.241. Keeping every T-like gate exact gives the exact state at a cost of `log₂(1/cos²(π/8)) = 0.228` bits per T-like gate, i.e. about `0.114·M` bits. That is 37 bits at `n = 10` against 21 for statevector simulation; costs at cryptographic sizes are in the table below. Theorem W2A does not cover this grid (§7.2).
  - *Exact simulation is about one bit cheaper on this grid.* The Clifford half of the rotations (`±I`, Pauli gates and `π/4` rotations) can be conjugated to the end of the circuit, where they form one Clifford circuit. That leaves only the `≈ M/2` T-like rotations to simulate.
  | `n` (`M`) | T-like gates | rounding: score, `F` (predicted) | half of T kept: score, `F` (predicted), cost | all T kept: score, cost |
  |---|---|---|---|---|
  | 6 (35) | 17.9 | 1.16, 0.103 (0.0649) | 1.34, 0.27 (0.241), 2.0 | 2.04, 4.1 |
  | 8 (126) | 63.3 | 1.04, 0.00329 (7.53e-05) | 1.03, 0.00887 (0.00726), 7.2 | 2.01, 14.5 |
  | 10 (330) | 160.0 | 1.00, 0.000983 (2.53e-11) | 1.01, 0.00146 (3.85e-06), 18.2 | 1.97, 36.6 |
  | 12 (715) | 357.3 | 0.99, 0.000337 (2.74e-24) | 1.00, 0.000297 (1.06e-12), 40.8 | 2.01, 81.6 |
- *Tensor networks.* See the contraction-order search under the attack table: the best orders found are wider than circuit-order contraction at every size tried, and the gap grows with `n`.
- *Noise (no attack needed).* The honest sampler needs `F ≈ 1/2` to pass the 1.5 threshold. With a per-rotation error rate `ε`, an implementation keeps fidelity about `e^{−εM}`, which requires `ε ≲ 0.7/M`, i.e. `≈ 10⁻⁶` at `n = 60`. This is a logical error rate, so honest operation needs error correction. Noise-aware classical attacks (e.g. Aharonov et al. [98] at constant noise) become relevant only for a future near-term variant (O9).
- *Still open.*
  - No near-term variant exists yet (O9), so noise-aware classical attacks have nothing to target.
  - O6 stays open-ended: new simulation algorithms must be checked as they appear.
  - The v5.5 internal review found three attack families missing from v5.2–v5.4, all added in v5.5: post-selection, full-support samplers built from few-body correlators, and Majorana/Pauli propagation against XQUATH.
  - A proved bound for full-support samplers that are functions of few-body correlators is open.

#### Security parameter estimates

The v4.x table of required `dim(𝔤)`/`M₂` and "`n ≈ 256` for 128-bit quantum security" is withdrawn: it was derived from the invalid gauge-floor reading and the underived `Ω(2^{n/2})` inversion bound. Concrete parameters for Constructions C1/C2 follow the practice of sampling-based advantage: the instance size must exceed the reach of the best known classical simulators of `𝒞_B`, and `k = Θ(λ)` circuits give `2^{−λ}` correctness error (Theorem C1(i)). The attack study above (O6, v5.2–v5.5) finds exact simulation with post-selection to be the best known attack from `n = 8` on. Breaking Construction C1 then costs about `2^{86.7}` operations at `n = 60` and `2^{108}` at `n = 80` (`λ = 64`), and `2^{129.9}` at `n = 100` (`λ = 128`). We recommend `n ≥ 100` with `L = 1` for 128-bit security against known attacks. The honest cost is fault-tolerant-scale (O9).

### 7.3 Contribution 3 (revised, v5.0): Pseudorandom Unitaries (Conjecture) and Design/Anticoncentration Theory

#### Status of the PRU construction

`U_k = U(θ_k)` with `θ_k` derived from a quantum-secure PRF (implemented as `GaugeRobustPRU`). Two facts fix its status:

- **An approximate 2-design is not a PRU.** The Clifford group is a unitary 3-design yet efficiently distinguishable from Haar with few queries; pseudorandomness against polynomially many queries needs computational assumptions, not low moments.
- **PRUs already exist from quantum-secure one-way functions.** Metger, Poremba, Sinha & Yuen (FOCS 2024) give non-adaptive PRUs; Ma & Huang (arXiv:2410.10116) give adaptive and strong PRUs; Schuster, Haferkamp & Huang (arXiv:2407.07754) reach `poly(log n)` depth in 1D and `poly(log log n)` with all-to-all connectivity. The PRF used here already assumes one-way functions, so a PRF-keyed Family-B PRU cannot be an existence result.

> **Conjecture PRU(𝒞_B).** For depth `L = poly(n)`, the PRF-keyed (or truly-random long-key) Family-B circuit is a non-adaptive PRU.

The long-key variant (angles taken directly from a uniformly random `mLq`-bit key, with no PRF) would be a MicroCrypt-style candidate not relying on one-way functions. Gauge-robust PRU security (v4.x Definition) is withdrawn by Proposition R. PRUs are no longer a contribution claim of the paper; they appear as a conjecture in the discussion.

#### Design theory (corrected statements)

- **Theorem D1 (scope corrected).** The exact second-moment reduction to the Pauli-mixing Markov chain holds for the **unit-phase** ensemble (rotation angles i.i.d. uniform, or on a grid `{2πk/N}` with `N ∤ 2, 4`). Earlier versions applied it to the package's Gaussian-coupling circuits (`φ = θ·J_S`), for which `E[cos 2φ] ≠ 0` mixes the diagonal and off-diagonal sectors; it does not apply there. The cryptographic family `𝒞_B` and `apply_unit_phase_layers` implement the unit-phase ensemble; `_compute_unitary` keeps the Gaussian (Trotterised-SYK) convention for physics studies only.

> **Theorem D1′ (collision identity; new, proved).** *For the unit-phase ensemble started in `|0ⁿ⟩`,*
> ```
> E_θ[ 2ⁿ Σ_x p_θ(x)² ]  =  E_b[ 2^{dim(Λ ∩ W_b Λ)} ]  =  E_b[ 2^{n − rank X(W_b|_Λ)} ],
> ```
> *where `Λ ⊂ F₂^{2n}` is the Z-type Lagrangian (stabilizer group of `|0ⁿ⟩`), `b` is a uniformly random coin vector, `W_b = Π_j T_{g_j}^{b_j}` is the product (in circuit order) of the symplectic transvections `T_g(v) = v + ⟨v,g⟩g` of the generators, and `X(·)` is the X-block.*

*Proof.* Expand `|0⟩⟨0| = 2^{−n}Σ_{P∈Λ}P` and `Σ_x |xx⟩⟨xx| = 2^{−n}Σ_{Q∈Λ} Q⊗Q`. Averaging one rotation with uniform phase sends a diagonal pair `P⊗P` to itself if `[P,g] = 0`, and to `½(P⊗P + R⊗R)` with `R ∝ gP` otherwise. It sends an off-diagonal pair `A⊗B` (`A ≠ B`) either to zero (exactly one of `A, B` anticommutes with `g`), to itself, or to `½(A⊗B + gA⊗gB)`, which is still off-diagonal. Off-diagonal pairs therefore never return to the diagonal, and they contribute nothing to `Σ_Q Tr(QA)Tr(QB)`. The diagonal sector is the Markov chain "`v ↦ v + g` with probability ½ when `⟨v,g⟩ = 1`", i.e. the random transvection `T_g^{b}` with a fresh fair coin. Coupling all starting vectors through the same coins gives `E[2ⁿZ] = Σ_{v∈Λ} Pr[W_b v ∈ Λ] = E_b|Λ ∩ W_b^{−1}Λ|`. ∎

*Verification:* exact chain and exhaustive coin enumeration agree to machine precision (`n = 4, 5`; difference 0.0), and a statevector Monte Carlo of the continuous-angle ensemble agrees within one standard error (`validation/anticoncentration.py`, tests `TestCollisionIdentity`).

*Consequences.* (1) The off-diagonal "residual (ii)" of v4.4's D4′ is irrelevant for anticoncentration. (2) The average collision probability of **any** uniform-phase Pauli-rotation ensemble is classically estimable in `poly(n)` time per sample, by Gaussian elimination over GF(2) instead of statevector simulation. This is a reusable tool, since uniform-phase Pauli-rotation ensembles include QAOA-type circuits with random angles and Haah–Liu–Tan-type designs. (3) Stated with Clifford angles: uniform phases have the same second moment as random `{0, π/4, π/2, 3π/4}` rotations, which are Clifford. Second-moment information is therefore blind to magic, which is exactly why the next item matters.

- **Lemma D3 (corrected).** Grid moments equal the continuous ones whenever `N ∤ 2` and `N ∤ 4`. But for the 3-bit grid (`N = 8`, angles `kπ/4`) **every gate is Clifford**, so the "zero discretization loss" ensemble is classically simulable (verified: `M₂ = 0` exactly for every 3-bit draw at `n = 5`, versus `M₂ ≈ 3.0–3.2` for 4-bit draws). Key-derived angles need **q ≥ 4** (enforced in code).
- **Theorem D2 (corrected).** Itô–Kawada convergence to Haar needs the support to generate a dense subgroup. This fails for the Clifford-only `q = 3` grid and holds for continuous angles or `q ≥ 4` (non-Clifford angles together with certified universality, Proposition U).
- **D4′ downgraded to a conditional statement.** Lemma P is proved and correct, and is properly a bound on the **singular-value** gap of the non-normal one-layer chain. The Haah–Liu–Tan anchor (CMP 406, 309 (2025): spectral gap `Ω(1/t)` for uniformly random Pauli rotations) is correctly cited. **Lemma C (comparison with detours) is unproven**, so the polynomial-depth bound is now open item O5, not a theorem. Measured one-layer diagnostics (seed 1; `scripts/reproduce_v5_numerics.py --only spectrum`):

| `n` | `m` | `\|λ₂\|` | eigenvalue gap | singular-value gap | averaged-chain gap | Lemma-P bound |
|---|---|---|---|---|---|---|
| 5 | 15 | 0.5289 | 0.471 | 0.400 | 0.0255 | 2.1×10⁻⁴ |
| 6 | 35 | 0.01319 | 0.987 | 0.921 | 0.0842 | 3.0×10⁻⁴ |

#### Native anticoncentration (no stabilizer twirl): Conjecture AC-native and evidence

> **Conjecture AC-native.** *For certified Family-B instances, `E_θ[2ⁿΣ_x p_θ(x)²] ≤ c·2^{n+1}/(2ⁿ+1)` for an absolute constant `c` after `L = O(1)` layers of the unit-phase ensemble started in `|0ⁿ⟩`.*

The crypto theorems do **not** depend on this (they use the stabilizer twirl), but it is the physically natural statement. Exact values from the chain (seed 1, ratio to Haar `2^{n+1}/(2ⁿ+1)`):

| `n` | `L = 1` | `L = 2` |
|---|---|---|
| 4 (DLA not full) | 2.025 | 1.446 |
| 5 | 1.047 | 0.998 |
| 6 | 0.9975 | 1.000007 |
| 7 | 1.0004 | — |

Monte Carlo via Theorem D1′ (classical, far beyond statevector sizes; seed 2026, `scripts/reproduce_v5_numerics.py`):

| `n` | rotations per layer `m` | samples | `L = 1`: `E[2^k]` | `L = 2`: `E[2^k]` | `Pr(k = 0 / 1 / 2 / 3)` at `L = 1` |
|---|---|---|---|---|---|
| 8 | 126 | 400 | 1.96 ± 0.07 | 2.12 ± 0.08 | 0.435 / 0.428 / 0.113 / 0.023 |
| 12 | 715 | 400 | 1.91 ± 0.06 | 2.07 ± 0.08 | 0.433 / 0.428 / 0.125 / 0.015 |
| 16 | 2,380 | 400 | 2.06 ± 0.07 | 1.91 ± 0.07 | 0.383 / 0.448 / 0.145 / 0.025 |
| 20 | 5,985 | 300 | 2.15 ± 0.09 | 2.05 ± 0.10 | 0.373 / 0.430 / 0.163 / 0.033 |
| 24 | 12,650 | 300 | 1.90 ± 0.07 | 2.08 ± 0.10 | 0.450 / 0.403 / 0.133 / 0.013 |
| 32 | 40,920 | 200 | 2.04 ± 0.10 | 1.82 ± 0.07 | 0.380 / 0.460 / 0.135 / 0.025 |
| 40 | 101,270 | 120 | 2.21 ± 0.17 | — | 0.392 / 0.408 / 0.167 / 0.025 |
| 48 | 211,876 | 80 | 1.99 ± 0.13 | — | 0.363 / 0.488 / 0.138 / 0.013 |
| uniformly random Lagrangian (`n → ∞`) | — | — | 2 | 2 | 0.419 / 0.419 / 0.140 / 0.020 |

Here `k = dim(Λ ∩ W_bΛ)`, so `E[2^k] = E[2ⁿΣ_x p(x)²]` by Theorem D1′; the Haar value is `2^{n+1}/(2ⁿ+1) → 2`. The last row is the exact limiting law `Pr(k) = 2^{−k(k+1)/2} / (Π_{i=1}^{k}(1 − 2^{−i}) · Π_{i≥1}(1 + 2^{−i}))`, the intersection statistics of a uniformly random stabilizer state.

After **one layer**, at every size from 8 to 48 qubits, the collision moment agrees with the Haar value within statistical error. The largest deviation is 2.6σ, at `n = 32`, `L = 2`, and it lies on the favourable side. The distribution of `k` is consistent with the uniformly-random-Lagrangian law. This is strong evidence for Conjecture AC-native with `c ≈ 1` at `L = 1`. The same statement for states of this size would be far out of reach for statevector simulation.

### 7.4 Contribution 4: Explicit Circuit Family Construction and Symmetry Classification

This contribution is the most substantially revised part of this document. The earlier version asserted `dim(𝔤) = su(2ⁿ)` for the Fermi-Hubbard family as a conjecture and treated the random k-local family as a routine "generic Hamiltonian" construction. Both claims are now replaced with exact statements, each backed by a proof of the relevant symmetry and an exact numerical computation.

#### 7.4.1 Family A: Fermi-Hubbard Hamiltonian Variational Ansatz — Proved Symmetry-Restricted

**Definition:**

The 1D Fermi-Hubbard model on `L` sites with open boundary conditions:
```
H_FH = -t Σᵢ Σ_{σ∈{↑,↓}} (c†_{i,σ} c_{i+1,σ} + h.c.) + U Σᵢ n_{i,↑} n_{i,↓}
```

The Hamiltonian variational ansatz (HVA) circuit uses this Hamiltonian to define the circuit generators, one Trotter factor per hopping bond and per interaction site, each with its own variational parameter:
```
U_FH(θ) = Π_{l=1}^{L_depth} Π_i [ e^{-iθ_{l,i,hop} H_{hop}(i,i+1)} ] · Π_i [ e^{-iθ_{l,i,int} H_{int}(i)} ]
```
where `H_hop(i,i+1) = c†_{i,σ}c_{i+1,σ} + h.c.` (a Hermitian sum of four Majorana bilinears) and `H_int(i) = n_{i,↑}n_{i,↓}` (a Hermitian sum of Majorana quadrilinears) are the **grouped generators** — each is a single indivisible unit for the purposes of the DLA, since all of its constituent Pauli terms share one parameter.

**Proposition (Charge Conservation, proved):** *Let `N↑ = Σᵢ n_{i,↑}` and `N↓ = Σᵢ n_{i,↓}` be the total spin-up and spin-down particle-number operators. Every grouped generator `H_hop(i,i+1)` and `H_int(i)` commutes with both `N↑` and `N↓`.*

*Proof sketch:* `H_hop` moves one fermion of a fixed spin species between adjacent sites, preserving the count of each species separately; `H_int` is diagonal in the occupation-number basis and therefore commutes with any number operator. Verified as a runtime consistency check (not merely asserted) at `n=4,6` via direct matrix computation: `[H_k, N↑] = [H_k, N↓] = 0` for every generator `H_k`, to numerical precision `10^{-9}`.

**Corollary (Symmetry Bound, proved; justification corrected in v5.0):** *Every generator commutes with `N↑` and `N↓`, so the generated Lie algebra `𝔤` lies in their joint commutant: the operators that are block-diagonal over the joint sectors `(N↑,N↓) = (a,b)`, of dimension `d_ab = C(L,a)·C(L,b)`. This commutant has real dimension `Σ_{a,b} d_ab² = (Σ_a C(L,a)²)² = C(2L,L)²` (Vandermonde's identity) and contains the identity. `𝔤` does not contain the identity (verified: removing the identity components of the interaction generators leaves `dim 𝔤` unchanged at `n = 4, 6`), so `𝔤` is a proper subspace and:* (Versions ≤ 4.4 attributed the bound to a single "largest sector of dimension `C(2L,L)`"; that argument was wrong, but the number is right.)
```
dim(𝔤) ≤ C(2L, L)² − 1
```

By Stirling's approximation, `C(2L,L) ~ 4^L/√(πL)`, so this bound scales as `~4^n/(πL)` (with `n=2L`) — **still exponential in `n`**, but a `Θ(1/L)` (vanishing, but only polynomially so) fraction of `su(2ⁿ) − 1 = 4ⁿ−1`.

| `L` (sites) | `n = 2L` (qubits) | `su(2ⁿ)−1` (full) | Symmetry bound `C(2L,L)²−1` | Bound / full |
|---|---|---|---|---|
| 2 | 4 | 255 | 35 | 0.137 |
| 3 | 6 | 4,095 | 399 | 0.097 |
| 4 | 8 | 65,535 | 4,899 | 0.075 |
| 5 | 10 | 1,048,575 | 63,503 | 0.061 |
| 6 | 12 | 16,777,215 | 853,775 | 0.051 |

**Exact DLA computation (this document, new algorithm — §7.6):** Because the generators are *grouped* (sums of several Pauli terms sharing one parameter), computing the true `dim(𝔤)` requires a Lie closure over these sums as indivisible units, not over their individual Pauli-term summands. An earlier analysis pass computed the latter (individual-term) quantity and reported `dim(𝔤)=60` at `n=4` — a number that *exceeds* the proved symmetry bound of `35`, which is itself conclusive evidence that it was measuring the wrong quantity (the individual-term closure ignores which terms are forced to move together, and reaches a larger, unphysical algebra). Using the corrected grouped-generator closure:

| `n` (qubits) | Exact `dim(𝔤)` | Symmetry bound | Ratio to bound | Method |
|---|---|---|---|---|
| 4 | **24** | 35 | 0.686 | Exact (cross-validated three ways: sparse grouped closure, dense closure of materialized generator matrices, charge-sector decomposition — identical) |
| 6 | **343** | 399 | 0.860 | Exact (sparse grouped closure; independently reproduced by the charge-sector method in 0.4 s) |
| 8 | **4,658** | 4,899 | **0.951** | **Exact (v4.3, charge-sector decomposition — see below)**; supersedes the earlier time-capped lower bound `≥ 4257` |

The `n=8` value became computable exactly via a new **charge-sector decomposition** (implemented as `FermiHubbardHVA.compute_dla_dimension_charge_sector`, validated against both exact smaller sizes): since every grouped generator is block-diagonal over the joint `(N↑, N↓)` charge sectors (the proved conservation law), each algebra element is fully described by its sector blocks — a vector of length `C(2L,L)² = 4,900` at `L=4` instead of the dense `4⁸ = 65,536` — and all brackets are computed blockwise on small dense matrices with batched Gram-Schmidt. Runtime: 175 s for the exact `n=8` value (the previous sparse grouped closure was capped at a lower bound after 20+ minutes). The closure also needs only brackets against the *generators* (closure under generator-adjoints suffices, by `ad_{[x,y]} = [ad_x, ad_y]`), which bounds the work by `(final dimension) × (number of generators)` brackets.

Gauge invariance of the corrected value was independently re-verified via exact dense Clifford conjugation of the true generator matrices (not the individual-Pauli decomposition): `dim(𝔤)=24` at `n=4` under Jordan-Wigner, Bravyi-Kitaev, parity, and ternary-tree encodings, identically.

**Cryptographic consequence (revised, v5.0):** Family A's `dim(𝔤)` never equals `su(2ⁿ)`, so Family A is not universal on the full space. Its v4.x role as a "classical-hardness witness" rested on the invalid gauge-floor reading (§7.1) and is withdrawn. The exact sequence `24, 343, 4658` (`n = 4, 6, 8`), whose ratio to the proved bound rises `0.686 → 0.860 → 0.951`, remains a clean symmetry-classification result: the DLA is empirically a `(1−o(1))` fraction of an exponentially growing bound. Whether Hubbard-HVA sampling satisfies KT Definition 5.1 within its exponentially large charge sectors is open (item O8).

**Why Fermi-Hubbard HVA (unchanged from earlier version):**
- Physically motivated: used extensively in quantum chemistry and condensed matter simulation
- Well-studied: the DLA structure of Hubbard-type circuits has been analyzed in the VQA literature (Wiersema et al. 2024; Ragone et al. 2024) — those papers study exactly this kind of symmetry-classification question, which this document's charge-conservation proposition is a specific instance of
- Fermionic problem: directly in the scope of the encoding gauge framework

#### 7.4.2 Family B: Random Majorana ("SYK-type") Hamiltonians — Proved to Reach Full `su(2ⁿ)` with Mixed Degree

**Definition:**

For a set of Majorana degrees `𝒦 ⊆ {3,4,5,...}` (default: `𝒦 = {3,4}`) and `n` fermionic modes, draw independent random monomials of each degree `k ∈ 𝒦`:
```
H = Σ_{k ∈ 𝒦} Σ_{S ⊆ [n], |S|=k} J_S O_S
```
where `J_S ←$ Gaussian(0, 1/√C(n,k))` and `O_S = γ_{a_1}···γ_{a_k}` is a Majorana monomial on modes in `S` (each mode contributing `γ_{2j}` or `γ_{2j+1}` at random). Unlike Family A, **each monomial `O_S` is its own generator with its own circuit parameter** — there is no grouping, and the individual-Pauli-term closure used elsewhere in this document is the physically correct one for this family.

**Proposition (Parity Confinement of a Single Degree, proved):** *Fermion parity `Π = Z^{⊗n}` (in the Jordan-Wigner representation) anticommutes with every individual Majorana operator `γ_a`. A degree-`k` monomial `O_S = γ_{a_1}···γ_{a_k}` therefore satisfies `Π O_S Π = (-1)^k O_S`, i.e. `O_S` commutes with `Π` iff `k` is even.*

*Consequence:* for `k` even, every generator commutes with `Π`, so the DLA is confined to the joint eigenspaces of `Π` — the algebra `su(2ⁿ⁻¹) ⊕ su(2ⁿ⁻¹)` (parity-preserving unitaries), of dimension `2·(2ⁿ⁻¹)² − 2`, **exactly half of `su(2ⁿ)−1` asymptotically**.

**Exact verification (single degree, this document):**

| `n` | `k` | Parity of `k` | Exact `dim(𝔤)` | `2(2ⁿ⁻¹)²−2` | `su(2ⁿ)−1` | Ratio |
|---|---|---|---|---|---|---|
| 6 | 4 | even | **2,046** | **2,046** (exact match) | 4,095 | 0.500 |
| 6 | 3 | odd | 2,080 | — (odd case not of this form) | 4,095 | 0.508 |

The `k=4` (even) result is an **exact** match to the parity-preserving subalgebra dimension, confirming the proposition precisely. The `k=3` (odd) result is close to, but not identical to, the even-`k` value; a full characterization of the odd-only confinement is not derived in this document and is flagged as a minor open question (the qualitative conclusion — a single degree, of either parity, is confined to roughly half of `su(2ⁿ)` — is what matters for the cryptographic argument, and holds in both tested cases).

**Proposition/Empirical Result (Mixed Degree Reaches Full `su(2ⁿ)`):** *Including monomials of both an odd and an even Majorana degree (e.g. `𝒦={3,4}`) breaks the parity superselection of the single-degree case, since the generator set no longer commutes with `Π` as a whole.*

**Exact verification (mixed degree, this document — the central new numerical result):**

| `n` | Degrees `𝒦` | `#` generators | Exact `dim(𝔤)` | `su(2ⁿ)−1` | Match? |
|---|---|---|---|---|---|
| 4 | {3,4} | 5 | instance-dependent, sub-maximal (observed 8–24) | 255 | No (too few generators at this size — see note) |
| 5 | {3,4} | 15 | **1,023** | 1,023 | **Exact** |
| 6 | {3,4} | 35 | **4,095** | 4,095 | **Exact** |
| 7 | {3,4} | 70 | **16,383** | 16,383 | **Exact** |
| 8 | {3,4} | 126 | **65,535** | 65,535 | **Exact** |

Four independent, exact confirmations (`n=5,6,7,8`), each obtained by constructing the full generator set (`C(n,3)+C(n,4)` monomials, drawn with independent random Majorana-type assignments) and running the exact sparse Lie closure (§7.6) to convergence, verified against `4ⁿ−1`. At `n=4` the closure never reaches the full `255`: this is a finite-size edge effect (only `C(4,3)+C(4,4)=5` generators exist at this size, too few to guarantee saturation), and — because with so few generators the result depends on the random Majorana-flavor draw — the exact value is *instance-dependent* (seeds 0–19 give dimensions `9`–`24`, and the validation default seed 42 gives `8`; reproducible via `scripts/reproduce_v5_numerics.py --only legacy`). Crucially, the per-instance certificate of §7.4.2 correctly **declines to certify every one** of these sub-maximal `n=4` instances (verified across 20 seeds) — a direct check of the certificate's soundness at a size where it *should* reject. No specific `n=4` value is therefore load-bearing; the full-`su(2ⁿ)` claim is stated as holding *from `n=5` onward*, which is what has been checked and, from `n=5` up, certified per instance.

**Status of this claim (resolved in certified form, v4.2):** the claim is now supported by a **complete deterministic theorem plus an efficient per-instance certificate**, implemented and tested in the reference code. The structure of the resolution, and why it takes this specific "certified" form rather than a blanket theorem, is as follows.

**Impossibility remark (why a flavor-independent theorem cannot exist).** A theorem of the form "*every* Majorana-flavor assignment yields the full `su(2ⁿ)`" is provably false. Counterexample: if every monomial happens to select flavor `γ_{2j}` on every mode it touches, then every generator's Majorana index set lies inside the `n`-element set of even-indexed Majoranas; symmetric differences (the bracket operation at the index-set level) never leave that set, so the closure has at most `2ⁿ − 1` elements — exponentially confined (numerically verified: dimension `30` instead of `1023` at `n=5`; regression-tested in `test_all.py::TestDLACertificate`). Hence any honest resolution must be per-instance (certification) or probabilistic (genericity) — the construction's discrete flavor randomness genuinely admits bad draws, and this is now an explicit, tested fact rather than an overlooked possibility.

**Lemma A (deterministic certificate criterion — proved).** *Work at the level of Majorana index sets: a monomial is a nonempty subset `A ⊆ [2n]`; monomials with degrees `d₁, d₂` and overlap `m = |A∩B|` anticommute iff `d₁d₂ − m` is odd, in which case their bracket is (up to phase) the monomial on the symmetric difference `A△B`. Let `T` be any collection of such subsets closed under taking symmetric differences of anticommuting pairs. If `T` contains all `2n` singletons and at least one 3-element set, then `T` contains every nonempty subset of `[2n]`; equivalently, the corresponding Lie algebra has dimension `4ⁿ − 1 = dim su(2ⁿ)`.*

*Proof.* Two elementary moves: **(M1)** for `A` of odd degree and `x ∉ A`: `d·1 − 0 = d` is odd, so `{x}, A` anticommute and `A ∪ {x} ∈ T`; **(M2)** for `A` of even degree and `y ∈ A`: `d − 1` is odd, so `A \ {y} ∈ T`. Then: (1) *all 2-sets:* distinct singletons `{a},{b}` anticommute (`1·1−0=1` odd) giving `{a,b}`. (2) *all 3-sets:* from the given 3-set `A₀`, the composite move M1-then-M2 replaces any element by any non-element while staying at degree 3; such replacements act transitively on 3-subsets. (3) *all 4-sets:* any 4-set is `(3-set) ∪ {x}` via M1. (4) *induction on degree `d`:* for even `d`, any `d`-set is `((d−1)-set) ∪ {x}` via M1 (all `(d−1)`-sets present by induction). For odd `d ≥ 5` and target `C` with `|C| = d`: pick `t ∉ C` (exists since `d < 2n` for odd `d`), let `D = (d−2 chosen elements of C) ∪ {t}` (degree `d−1`, even — in `T` by induction) and `B = (the remaining 2 elements of C) ∪ {t}` (a 3-set — in `T` by step 2). Then `|D∩B| = 1` and `(d−1)·3 − 1 = 3d − 4` is odd for odd `d`, so `D, B` anticommute and `D△B = C ∈ T`. ∎

Verified numerically as an independent check (exact: closure of `{all singles} ∪ {one triple}` = `1023` at `n=5`, `4095` at `n=6`; regression-tested).

**Relation to the Pauli Lie-algebra classification (v5.0).** Aguilar, Cichy, Eisert & Bittel (arXiv:2408.00081) classify all Pauli-generated Lie algebras, so deciding fullness for Majorana monomials is covered by their theory in principle. Lemma A and the certificate below are an explicit, **constructive** special case: they output bracket chains, which §7.7 turns into exact compilations.

**The certificate (implemented: `RandomKLocalFermionHamiltonian.certify_full_dla`).** Rather than proving each random instance good, the instance is *checked*, in polynomial time, by explicitly harvesting the `2n` singles via short bracket chains: (1) *first singles* — a degree-3 generator whose three Majorana factors all appear in a degree-4 generator brackets with it (`3·4−3 = 9` odd) to yield the quad's fourth index, a single; (2) *spreading* — a single `x` inside a quad `Q` gives the 3-set `Q\{x}`; a 3-set sharing exactly two indices with a triple generator (`9−2 = 7` odd) gives a 2-set ("edge"); edges compose transitively; and a single spreads across any edge containing it; (3) *fallback* — if the fast harvest stalls (observed only at `n=5`, where merely `C(5,4)=5` quads exist), a degree-truncated closure (discarding all bracket results above a fixed small degree cap — polynomial for fixed cap) widens the search. Every harvested element is produced by a genuine bracket chain from the actual generators, so the certificate is **sound**: *acceptance implies `dim(𝔤) = 4ⁿ−1` unconditionally, by Lemma A* — no probabilistic assumption enters the claim made about any accepted instance. Certified key generation (`generate_certified`) resamples flavors until acceptance.

**Keygen-efficiency lemmas (probabilistic — these govern only how often resampling occurs, never the correctness of an accepted key):**

- *First-single lemma (proved).* Partition the modes into `⌊n/4⌋` disjoint 4-subsets. Within each, the quad generator and its 4 sub-triple generators draw flavors independently; each sub-triple matches the quad's flavors on its 3 modes with probability `(1/2)³ = 1/8`, so the block yields no first single with probability `(7/8)⁴`, and — the blocks being disjoint, hence independent — no block yields one with probability at most `(7/8)^{4⌊n/4⌋} ≈ 0.586^{⌊n/4⌋} = e^{−Ω(n)}`. (This deliberately undercounts: only disjoint blocks are used.)
- *Spreading lemma (proved, v4.3 — with exact constants, numerically corroborated).* **Claim:** with probability `1 − 2n²(15/16)^{C(n−2,2)} = 1 − e^{−Ω(n²)}` over the flavor draws, *every* pair of Majorana vertices `u = (m_u, f_u)`, `v = (m_v, f_v)` on distinct modes is joined by a **direct** degree-2 edge in the Lie closure. **Proof:** fix such a pair and any helper mode pair `{a,b} ⊆ [n]∖{m_u, m_v}`. The two triple generators on `S₁ = {m_u, a, b}` and `S₂ = {m_v, a, b}` share exactly the two Majorana indices at `a` and `b` — hence anticommute (`3·3−2 = 7` odd) and bracket to the degree-2 monomial `{u, v}` — precisely when `A_{S₁}` picks flavor `f_u` at `m_u`, `A_{S₂}` picks `f_v` at `m_v`, and the two agree at `a` and at `b`: probability exactly `(1/2)⁴ = 1/16`. Distinct helper pairs involve disjoint generator pairs, so the `C(n−2,2)` events are mutually independent, giving `P(no direct edge for this pair) = (15/16)^{C(n−2,2)}`; a union bound over the `< 2n²` vertex pairs completes the claim. Same-mode vertex pairs connect through any third vertex, and a single Majorana spreads along any edge containing it (`1·2−1 = 1` odd), so combined with the first-single lemma, **all `2n` singles are harvested with probability `1 − e^{−Ω(n)}`** — Lemma A then certifies fullness. **Numerical corroboration:** measured direct-edge coverage `34%` at `n=6` and `62%` at `n=8` (20 seeds each; `--only legacy`) versus the formula's predictions `1−(15/16)⁶ = 32.1%` and `1−(15/16)^{15} = 62.0%` — agreement to within sampling error at both sizes. (Note the proof uses only *triple* generators for edges; quads enter only through the first-single lemma. The certificate implementation harvests these generator-generator edges directly, bucketed by shared index pair.) With this proof, **every probability lemma governing keygen efficiency is now fully proved** — nothing about certified key generation remains at sketch level.
- *Supporting group-level lemma (proved).* At the coarser group-theoretic level (`F₂`-span of the Majorana index vectors, ignoring which brackets vanish): for any nonzero functional `w ∈ F₂^{2n}`, if `w` distinguishes the two flavors at some mode `j`, every one of the `C(n−1,2) + C(n−1,3)` monomials touching `j` is orthogonal to `w` independently with probability `1/2`; if `w` is flavor-blind at every mode it reduces to a functional on mode-subsets, which cannot annihilate all 3-subset indicators unless zero (3-subset indicators span `F₂ⁿ` for `n ≥ 5`). A union bound over the `4ⁿ − 1` nonzero functionals gives `P(span ≠ F₂^{2n}) ≤ 4ⁿ · 2^{−C(n−1,2)−C(n−1,3)} = 2^{−Ω(n³)}`.

**Empirical acceptance behavior (re-verified in v5.0, `--only legacy`):** All 12 random instances tested (`n = 5, 6`, seeds 0–5) are accepted, all by the fast harvest. Since the v4.3 upgrade that harvests generator–generator edges directly, the truncated-closure fallback is no longer needed at these sizes; under the v4.2 harvest, 2 of the 12 needed it. All four original exact closure computations (`n=5,6,7,8`) are consistent (all reached full dimension). Over seeds 0–39 (v5.5): the full-DLA certificate accepts 34/40 at `n = 5` and 40/40 at `n = 6, 7, 8`; the cost-bounded certificate (§7.7) accepts 30/40 at `n = 5` and 40/40 at `n = 6–8`. (The code's earlier remark that every tested instance was accepted immediately referred to seeds 0–5 only.)

**Combined assessment (updated, v4.3):** this item is now **fully closed, at both levels**. Per instance: every deployed key carries an unconditional mathematical proof of full `su(2ⁿ)` (Lemma A + its passed certificate). Generically: with the spreading lemma now proved (above), the complete chain — first-single lemma (`e^{−Ω(n)}` failure) + spreading lemma (`e^{−Ω(n²)}` failure) + Lemma A — establishes the pure-mathematics statement **"for all `n ≥ 5`, a random flavor assignment reaches full `su(2ⁿ)` with probability `1 − e^{−Ω(n)}`" as a theorem**, no longer a conjecture with a gap. The only remaining curiosity-grade open question is a structural characterization of the (provably nonempty, exponentially rare) bad-assignment set — of independent Lie-theoretic interest but with no bearing on any claim in this document.

**Cryptographic consequence (revised, v5.0):** Family B (mixed degree) is the family the repaired crypto layer is built on. Certified instances are universal at polynomial depth (Proposition U, §7.7), and with a random stabilizer input they form the sampling family `𝒞_B` of §7.2.

**Why Random Majorana / SYK-type (updated from earlier version):**
- Average-case hardness support: random instances are not special, so the hardness assumption for a random key is well-motivated; the *exact, not merely typical,* saturation of `su(2ⁿ)` at every tested size is stronger support than the earlier version had
- Direct connection to the Sachdev-Ye-Kitaev (SYK) model literature, itself connected to quantum chaos, random circuit sampling hardness, and (via holography) quantum gravity — giving the hardness assumption additional physical grounding beyond the earlier "generic Hamiltonian" framing
- Mixing Majorana degree is a **structural requirement**, not a free design choice: a single-degree family (of either parity) is proved/observed confined to roughly half of `su(2ⁿ)` and must not be used where the full algebra is required

#### 7.4.3 Re-Verification of Gauge Invariance — Natively, in Four Correct Encodings (v5.0)

Earlier versions conjugated one fixed (Jordan-Wigner) generator set by the CNOT network attributed to each encoding. That check is invariant by construction, and the code's "Bravyi-Kitaev" encoding violated the CAR while its parity and ternary-tree encodings were identical to Jordan-Wigner. In v5.0 all four encodings are correct:
- Jordan-Wigner;
- parity and Fenwick-tree Bravyi-Kitaev, defined by exact, sign-tracked conjugation through their CNOT networks;
- ternary tree, built from root-to-leg paths.

All four are CAR-checked for `n ≤ 10` and certified Clifford-equivalent by an explicit symplectic map. The circuits are now **rebuilt natively** in each encoding: generators come from that encoding's own Majoranas, and the reference state is re-prepared as the same occupation state. Equality of the invariants is therefore a genuine check.

| Circuit | JW | BK | Parity | Ternary tree |
|---|---|---|---|---|
| Family A (`n=4`, `L=2`): `dim 𝔤` | 24 | 24 | 24 | 24 |
| Family A: `M₂` of the output (same parameters) | 0.946781453938 | identical to `10⁻¹²` | identical | identical |
| Family A: max generator Pauli weight (gauge-*covariant*) | 2 | 3 | 4 | 4 |
| Family B (`n=5`): `dim 𝔤` | 1023 | 1023 | 1023 | 1023 |

(Regression tests: `TestNativeGaugeInvariance`, `TestEncodings`.)

#### Unifying the Two Families (revised, v5.0)

- **Family A (Hubbard HVA):** physical grounding and the cleanest exact symmetry-classification result (charge-sector bound, exact DLA through `n=8`). It has no cryptographic role in v5.0; item O8 asks whether it could have one within its sectors.
- **Family B (mixed-degree random Majorana):** the certified, universal family on which `𝒞_B` and both one-way puzzles are built.

### 7.5 Contribution 5 (reframed, v5.0): Positioning in MicroCrypt — Independence from OWFs and LWE

#### What can honestly be said

Versions 4.3–4.4 presented a "no symmetry-respecting reduction" proposition from Assumption G to LWE (via Landazuri–Seitz bounds on representations of `Sp(2n, F₂)`) and two oracle constructions as "specified". On re-examination the proposition is not a theorem. Nothing forces a reduction to induce a homomorphism between the two symmetry groups, and the draft argument stops mid-sentence ("dimension exponential in... more precisely"). The oracle constructions were sketches whose verification was never carried out. Both are withdrawn as claims; the representation-theoretic contrast between `Sp(2n, F₂)` and lattice basis changes is kept only as informal motivation.

The repaired layer is positioned the way the literature positions every sampling-based primitive:

1. **Not based on one-way functions.** Constructions C1 and C2 use no PRF or OWF. They live in MicroCrypt: Kretschmer (TQC 2021) and Kretschmer–Qian–Tal (STOC 2025) show, relative to oracles, that such quantum primitives can exist even when classical one-way functions (hence LWE-based cryptography) do not.
2. **NP-oracle adversaries (not claimed; corrected in v5.5).** Khurana–Tomer (§1.2) remark informally that under `P^#P ⊄ ioBQP^NP` their constructions remain secure against adversaries with an NP oracle, but no theorem backs this (Remark after Theorem C2). If it were established — with `P^#P/qpoly ⊄ ioBQP^NP/qpoly` and relativizing reductions — then, since search-LWE is an NP search problem, an adversary that breaks LWE outright would not by itself break Construction C2. Until then, "separation from LWE" means only that no implication from LWE is known (item 3).
3. **No known implication from LWE.** LWE hardness is not known to imply Conjecture AH(𝒞_B) or XQUATH(𝒞_B); the assumptions concern different objects (average-case `#P`-hardness of approximating output probabilities, versus distinguishing noisy linear equations).
4. **Stabilizer decoding (Lu, Poremba, Quek & Ramkumar 2026).** That is a classical-evaluation (PQC) assumption about decoding random stabilizer codes, structurally unrelated to output-probability hardness of non-Clifford circuits; no reduction in either direction is known.

#### What is not claimed

No unconditional separation (it would separate complexity classes), no oracle separation specific to `𝒞_B`, and no "symmetry-respecting reduction" theorem. An oracle separation specific to `𝒞_B` (for example, relative to an LWE-breaking oracle) would follow the Kretschmer-style templates. It is listed as optional future work (item O7).

### 7.6 Contribution 6: A Sparse Lie-Closure Algorithm for Grouped Generators

This contribution is new in this version and is a direct methodological byproduct of correctly computing Family A's DLA (§7.4.1).

**The problem:** The single-Pauli sparse Lie-closure algorithm of the encoding gauge paper (packed-integer representation, closure via XOR and popcount-parity commutation testing) is exact and highly efficient, but only applies when every generator is a *single* Pauli string. Fermi-Hubbard HVA's generators are *sums* of several Pauli terms sharing one circuit parameter; treating each summand as an independent generator (as an earlier analysis pass did) computes the closure of a strictly larger, unphysical set, and can — as observed here — produce a dimension that exceeds a proved upper bound on the true quantity.

**The algorithm:** Represent each grouped generator as a sparse real vector in the (orthogonal) Pauli basis: `{(x,z) → coefficient}`. The Lie bracket of two such vectors, `{A,B} := i(AB−BA)`, is computed by pairwise combination of their Pauli-term summands: terms that commute contribute nothing; terms that anticommute contribute a signed Pauli term to the result (the sign obtained from the same validated Pauli-multiplication table used elsewhere in this framework), with coefficients from colliding terms summed. Basis membership (linear independence of a new candidate vector against the current basis) is tested by Gram-Schmidt orthogonalization using the Pauli-basis inner product (exact, since distinct Pauli strings are orthogonal), rather than the set-membership test valid only for single-Pauli generators.

**Validation:** The algorithm's output was cross-checked against a dense closure of the same generators (materialized as `2ⁿ×2ⁿ` matrices) at `n=4`, where both are tractable: both methods give `dim(𝔤)=24`, exactly. The sparse algorithm computed this in well under a second; the equivalent dense computation, while feasible at this size, does not scale — this is what makes exact computation at `n=6` (`dim(𝔤)=343`, taking on the order of a minute) practical at all. At `n=8` this sparse closure was capped at a lower bound `≥ 4257`; the exact value `4658` was later obtained with the charge-sector method (§7.4.1).

**Relationship to prior work:** This is a direct generalization of the sparse Pauli Lie-closure technique already used in the encoding gauge paper, extended from single generators to grouped (multi-term) generators via Gram-Schmidt orthogonalization in the Pauli basis. It is offered as a reusable tool for any future DLA computation on ansätze with multi-term, shared-parameter generators — a common circuit-design pattern (Trotterized Hamiltonian evolution) well beyond the two families studied here.

### 7.7 Contribution 7 (extended, v5.0): Constructive DLA Certification — Certified Keygen and Certified Universality

This contribution distils §7.4.2 into a reusable construction pattern, and v5.0 makes it **constructive**.

**The principle (unchanged).** A cryptographic construction that relies on a circuit family reaching a target Lie algebra faces a gap between the generic claim ("a random instance reaches `su(2ⁿ)`") and the deployed instance. Certified key generation closes it per instance and in polynomial time: sample, run the sound certificate (Lemma A: harvest the `2n` single Majoranas through explicit bracket chains), and resample on rejection.

**New in v5.0: the certificate is a compiler.** For anticommuting Hermitian Paulis `A, B`, `e^{−iπ/4 A} B e^{+iπ/4 A} = iBA = s·R` with `s = ±1`, where `R` is the Pauli of the monomial `A △ B`. Hence

```
e^{−iαR} = e^{−iπ/4·A} · e^{−i(αs)·B} · e^{+iπ/4·A},     cost(R) = 2·cost(A) + cost(B).
```

Recording, for every harvested element, the pair it was bracketed from turns every bracket chain of the certificate into an exact gate sequence. Lemma A's constructive proof extends this from the `2n` singles to **every** Majorana monomial, and so to every Pauli rotation (`RandomKLocalFermionHamiltonian.compile_majorana_rotation`, `compile_pauli_rotation`, `layered_angles`, `certify_universality`).

> **Proposition U (certified poly-depth universality; proved).** *If an instance passes the certificate, then (i) every rotation `e^{−iαP}` (any Pauli string `P`) is an exact, explicitly computable product of the instance's generator rotations, with every conjugating angle equal to `±π/4`; (ii) with the conjugator chosen as the cheaper parent, the cost of a monomial of degree `d` is `O(d)` times the cost of the singles; (iii) the gate set `{X₀, Z_j, X_jX_{j+1}, Y_jY_{j+1}, Z_jZ_{j+1}}` (Jordan-Wigner reading; monomials of degree ≤ 4) is compiled at cost `O(1)` whenever the harvest uses direct generator-generator edges, which holds with probability `1 − e^{−Ω(n²)}` by the spreading lemma; (iv) the **cost-bounded certificate** (v5.5) additionally computes, at key generation, the exact compile cost of every compiler Pauli rotation (`Z_q`, `X_q`, `Z_aZ_b`), and accepts only if all are at most `B(n) = 8n⁴`. For every instance it accepts, Clifford+T circuits of size `s` compile exactly into at most `9B(n)·s` generator rotations with all angles in `{kπ/8}`. The family is therefore universal at polynomial depth, and its output probabilities are #P-hard in the worst case.*

*Why the cost bound is needed (v5.5, found by an internal review).*
- Part (i) proves that a compilation exists, not that it is short. The cost recursion `cost(r) = 2·cost(conj) + cost(other)` grows like `3^{derivation depth}`, and nothing bounds the depth of an accepted harvest.
- Over seeds 0–39 (`reproduce_v5_numerics.py`, `universality_cost_survey`), the worst compile cost among `Z_q`, `X_q`, `Z_aZ_b` has median 963 at `n = 5`, but reaches 20,821–1,764,513 on four certified seeds. At `n = 6, 7, 8` it is at most 1125, 707 and 481.
- The cost-bounded certificate accepts 30/40 seeds at `n = 5` and 40/40 at `n = 6–8`, and it keeps every seed behind the published numbers (`n = 5–14`).
- Key generation tries the fixed seed schedule `seed, seed + 1, …`, so the accepted instance is a deterministic function of `n` and the seed.

We have no proof that a cost-certified instance exists at every `n` with probability tending to 1. Parts (ii)–(iii) suggest it, and the bound never binds at `n ≥ 6` in our data.

*Proof.* (i) Induction along the recorded recipes, using the identity above with the sign `s` computed from the actual Pauli product. (ii)–(iii) follow from the cost recursion and the explicit derivations of Lemma A, which use singles as conjugators. (iv) SWAP routing plus the Euler decomposition `H ∝ e^{−iπ/4 Z} e^{−iπ/4 X} e^{−iπ/4 Z}` on qubit 0, and `CZ ∝ e^{iπ/4 Z_j} e^{iπ/4 Z_k} e^{−iπ/4 Z_jZ_k}`. ∎

*Verification (test suite):* compiled sequences reproduce `cos α·I − i sin α·P` to `≈10⁻¹⁴` for all singles, bilinears, quartics, the full-parity monomial, and arbitrary Pauli rotations (e.g. `X` on the last qubit, `Z…Z`, `XYZ…`) at `n = 5, 6`. Packed layers reproduce the same unitary through the fast statevector simulator. Compilation costs (generator rotations per gate; certified instances, seed 1; `scripts/reproduce_v5_numerics.py --only universality`):

| `n` | max cost of a single Majorana | max cost over the universal gate set | mean cost over the gate set |
|---|---|---|---|
| 5 | 31 | 253 | 48.7 |
| 6 | 25 | 207 | 32.8 |
| 7 | 13 | 83 | 16.9 |
| 8 | 9 | 53 | 10.8 |
| 9 | 3 | 41 | 10.1 |
| 10 | 3 | 41 | 9.7 |
| 11 | 3 | 41 | 9.6 |
| 12 | 3 | 35 | 9.2 |

Costs **decrease** with `n`: from `n = 9` on, every single Majorana is a "first single" (a direct triple–quad bracket, cost 3), as the first-single and spreading lemmas predict.

**What it buys.**
- *Unconditional per-key guarantees.* Every accepted key carries a proof of full DLA **and** an explicit universality compiler; no genericity assumption enters any statement about a deployed key.
- *Worst-case hardness for free.* Proposition U supplies the worst-case `#P`-hardness that sampling-based conjectures (Conjecture AH) are built on, for the specific deployed instance.
- *Detection of bad instances.* A flavor-independent fullness theorem is impossible (the all-same-flavor counterexample), so certified keygen discards such draws.

**Relation to the Pauli Lie-algebra classification.** Aguilar, Cichy, Eisert & Bittel (arXiv:2408.00081, 2024) classify **all** Lie algebras generated by Pauli strings. They give six Clifford-inequivalent families, efficiently computable criteria for universality, and state that an explicit algorithm is left to future work. Deciding whether a set of Majorana monomials generates `su(2ⁿ)` is therefore covered in principle by their theory. Our certificate is a special-purpose, explicit and **constructive** criterion: it outputs bracket chains and exact compilations, which their classification does not. Its novelty is in that constructive output, in its use at key generation, and in the probabilistic keygen-efficiency lemmas — not in decidability. The paper must cite and position against this work.

---

## 8. Literature Pre-Emption Analysis

### 8.1 Search Methodology

A systematic literature search was conducted across the following axes:

**Search engines:** Google Scholar, arXiv (quant-ph, cs.CR, cs.IT), IACR ePrint, Semantic Scholar

**Search terms:**
- "gauge invariant quantum hardness"
- "fermion qubit encoding quantum cryptography"
- "dynamical Lie algebra cryptographic hardness"
- "non-stabilizerness one-way function"
- "magic state quantum cryptography hardness"
- "Clifford group quantum one-way function"
- "encoding gauge cryptography"
- "VQA classical hardness security reduction"
- "pseudorandom unitary gauge invariant"
- "quantum cryptography quantum resource theory"
- "quantum-computable one-way function fermionic"
- "representation-independent quantum hardness"
- "symplectic group quantum cryptography assumption"
- "stabilizer Rényi entropy cryptographic hardness"
- "symmetry restricted dynamical Lie algebra" (new)
- "SYK model pseudorandom unitary" (new)
- "particle number conservation variational quantum circuit expressivity" (new)
- "one-way puzzles quantum advantage" (new, v5.0)
- "fermion sampling anticoncentration" (new, v5.0)
- "Pauli Lie algebra classification" (new, v5.0)
- "pseudorandom unitaries from one-way functions" (new, v5.0)
- "XQUATH linear cross-entropy spoofing" (new, v5.0)

**Date range:** All available literature, with particular attention to 2022–2026.

**Result:** Zero papers found that bridge the encoding gauge framework (or any fermion-to-qubit encoding theory) with quantum cryptographic construction. Zero papers use `dim(𝔤)` or `M₂` as cryptographic hardness witnesses in a security reduction. Zero papers connect the symmetry classification of DLAs (an established topic in the VQA expressivity literature, e.g. Wiersema et al. 2024, Ragone et al. 2024) to cryptographic hardness or to which circuit families can support a full-space 2-design. **(v5.0)** The extended search found the frameworks and competitors listed as Works 16–21. The repaired paper must position against them; in particular Fermion Sampling (Work 19) and the Pauli Lie-algebra classification (Work 20).

### 8.2 Closest Existing Works and Separation Analysis

#### Work 1: Kretschmer, Qian & Tal (STOC 2025) — "Quantum-Computable One-Way Functions Without One-Way Functions"

| Aspect | Kretschmer et al. (2025) | Proposed paper |
|---|---|---|
| **Core contribution** | Proves QC-OWFs can exist without classical OWFs | Two one-way puzzles on the certified Majorana family `𝒞_B` (§7.2): classical security ⇐ XQUATH (Theorem C1), quantum security ⇐ Conjecture AH + `P^#P ⊄ (io)BQP/qpoly` (Theorem C2); QC-OWF left as a possible future strengthening |
| **Hardness source** | Abstract quantum complexity, via oracle relativization | Concrete: certified worst-case `#P`-hardness (Proposition U), average-case hardness of exact and near-exact computation (Theorem W2A), and the named assumptions XQUATH and AH; `dim(𝔤)` and `M₂` serve only as necessary-condition filters (§3.3) |
| **Physical basis** | None | Fermionic VQAs, Hamiltonians, encoding gauge |
| **Gauge/encoding** | Not addressed | Central theorem |
| **Gauge-robustness** | Not defined | Not claimed (automatic for every primitive secure against efficient adversaries; Proposition R) |
| **Explicit construction** | Oracle-based — no concrete circuit family, no reusable reduction template | Explicit Hamiltonian families, symmetry-classified |
| **Role in proposed paper (revised, v4.0)** | **Related work** — an important existence result for a *stronger* primitive, whose proof technique (oracle relativization) was found, on inspection (see §1 Version 4.0 correction), not to transfer to a concrete-circuit setting | **Not the load-bearing framework** — superseded for this purpose by Khurana-Tomer (Work 6, below); left as a candidate for a future, independently-proved strengthening |

**Verdict:** Does not pre-empt, and — per the Version 4.0 correction (§1) — is no longer used as the paper's primary one-wayness framework, since its proof technique does not adapt to a concrete circuit family. It remains cited as related work establishing that QC-OWFs (a strictly stronger primitive than the one-way puzzle actually constructed here) can exist without classical OWFs.

#### Work 2: Lu, Poremba, Quek & Ramkumar (arXiv 2025/2026) — "Post-Quantum Cryptography from Quantum Stabilizer Decoding"

| Aspect | Lu et al. (2026) | Proposed paper |
|---|---|---|
| **Core object** | Random quantum stabilizer codes | Fermionic VQA circuits with large invariant resources |
| **Hardness assumption** | Decoding random stabilizer codes | XQUATH(𝒞_B) for classical security; Conjecture AH(𝒞_B) + `P^#P ⊄ (io)BQP/qpoly` for quantum security (§7.2) |
| **Algebraic structure** | Stabilizer group / code theory | Dynamical Lie algebra + Clifford gauge group |
| **Representation** | Fixed — no encoding orbit considered | Encoding-independent by design |
| **Physical motivation** | Abstract codes | Fermionic Hamiltonians, chemistry, SYK-type models |
| **Gauge invariance** | Not addressed | Central theorem |
| **Security category** | PQC (classical eval) | Quantum cryptography (quantum eval) |
| **Separation from LPN** | Proved | Not claimed: §7.5 records only that no implication from LWE is known; an oracle separation is optional future work (O7) |

**Verdict:** Does not pre-empt. Shares the broad theme of quantum-native hardness but uses completely different mathematical structures (code theory vs. Lie algebra theory), different physical settings, and different security categories (PQC vs. quantum cryptography). Their separation-from-LPN methodology (symplectic structure) is a possible template for the optional separation O7 (§7.5).

#### Work 3: Gu, Leone, Ghosh, Eisert, Yelin & Quek (PRL 2024) — "Pseudomagic Quantum States"

| Aspect | Gu et al. (2024) | Proposed paper |
|---|---|---|
| **Core object** | Quantum states indistinguishable from high-magic states | Certified Majorana random circuits (`𝒞_B`) and their output distributions |
| **Magic usage** | As a property of output states for state-level indistinguishability | Only as a necessary-condition filter (Proposition 1, §3.3); no security reduction uses it |
| **Cryptographic primitive** | Pseudorandom quantum states (PRS) | One-way puzzles (PRUs only as Conjecture PRU, §7.3) |
| **Encoding/gauge** | Not addressed | Central theorem |
| **VQA connection** | None | Direct — HVA circuits, fermionic Hamiltonians |
| **Security reduction** | From PRS existence assumption | From XQUATH (Theorem C1); from Conjecture AH + `P^#P ⊄ (io)BQP/qpoly` (Theorem C2) |
| **Gauge-robustness** | Not defined | Not claimed (automatic; Proposition R) |

**Verdict:** Does not pre-empt. Gu et al. use magic for state-level indistinguishability; here `M₂` is only a necessary-condition filter (§3.3), and security rests on the sampling hardness of `𝒞_B` (Theorems C1, C2). The VQA connection and the encoding-gauge framework are absent in Gu et al.

#### Work 4: Ananth, Qian & Yuen (CRYPTO 2022) — "Cryptography from Pseudorandom Quantum States"

| Aspect | Ananth et al. (2022) | Proposed paper |
|---|---|---|
| **Starting point** | Existence of PRSs (assumed) | Sampling hardness of `𝒞_B`: certified worst-case `#P`-hardness and proved anticoncentration, plus the named assumptions XQUATH and AH |
| **Primitives** | Bit commitment, encryption | One-way puzzles, quantum bit commitments, inefficient-verifier proofs of quantumness (PRUs only as a conjecture) |
| **Hardness basis** | Classical OWFs | Output-probability hardness of `𝒞_B`; no one-way functions (§7.5) |
| **Gauge/encoding** | Not addressed | Central theorem |
| **Fermionic/VQA** | None | Direct |

**Verdict:** Does not pre-empt. Different hardness basis, different primitives, no gauge content.

#### Work 5: Ji, Liu & Song (CRYPTO 2018) — "Pseudorandom Quantum States"

The foundational PRS/PRU paper. Defines these primitives and shows OWFs imply PRSs. Does not address gauge invariance, encoding orbits, fermionic problems, or VQA circuits. The proposed paper states PRU security for its family only as a conjecture (Conjecture PRU, §7.3).

**Verdict:** Does not pre-empt. Foundational reference only.

#### Work 6: Khurana & Tomer (arXiv:2409.15248, STOC 2025) — "Founding Quantum Cryptography on Quantum Advantage, or, Towards Cryptography from #P-Hardness" — **Primary Framework Reference (Revised, v4.0)**

This paper's role is upgraded in Version 4.0: it is now the **primary framework reference for Contribution 2** (§4.2, §7.2), replacing Kretschmer-Qian-Tal (Work 1, above) in that role, following the literature-review finding (§1, Version 4.0 correction) that Kretschmer-Qian-Tal's proof technique is oracle-relativized and does not transfer to a concrete circuit construction, whereas Khurana-Tomer give a concrete, unrelativized, standard-model reduction from `P^#P ⊄ (io)BQP/qpoly` to one-way puzzles and quantum bit commitments, for any sampling family satisfying their Definition 5.1 (anticoncentration plus average-case hardness of approximating output probabilities, as conjectured for random circuits, BosonSampling and IQP).

| Aspect | Khurana & Tomer (2025) | Proposed paper |
|---|---|---|
| **Hardness source** | `P^#P`-hardness of approximating output probabilities of random quantum circuits / BosonSampling / RCS / IQP | The same paradigm on `𝒞_B`: certified worst-case `#P`-hardness (Proposition U), average-case hardness of exact and near-exact computation (Theorem W2A), and Conjecture AH for the approximation regime |
| **Circuit type** | General quantum circuits (random sampling ensembles: RCS, BosonSampling, IQP) | Certified random Majorana circuits `𝒞_B` (Family B); the Hubbard HVA (Family A) has no cryptographic role (§7.4.1) |
| **Gauge/encoding** | Not addressed | Central theorem (Lemma 1) |
| **Physical motivation** | Abstract sampling ensembles | Fermionic Hamiltonians, chemistry, SYK/holography |
| **Gauge-robustness** | Not defined | Not claimed (automatic; Proposition R) |
| **Worst-case-to-average-case reduction** | Not proved there: average-case approximation hardness is a hypothesis (their Definition 5.1); for RCS, BosonSampling and IQP it is the standard advantage conjecture | Proved for exact and `2^{−O(M log M)}`-approximate computation (Theorem W2A, Corollary W2A-R); the approximation regime that Khurana–Tomer need is Conjecture AH (O1, §11.1) |
| **Template** | "Quantum advantage (`P^#P`-hardness) → one-way puzzles/commitments" | Same template, instantiated on `𝒞_B` with anticoncentration proved (Proposition AC) and worst-case hardness certified per instance (Proposition U); quantum security ⇐ Conjecture AH + `P^#P ⊄ (io)BQP/qpoly` (Theorem C2) |

**Verdict:** Does not pre-empt. Provides the *load-bearing reduction template* this paper now adopts (§4.2), rather than a competing construction: Khurana-Tomer's ensembles (RCS, BosonSampling, IQP) are generic sampling problems with no gauge structure and no fermionic/VQA physical motivation, while this paper's contribution is to instantiate their template on a certified, symmetry-classified fermionic family (`𝒞_B`), with anticoncentration proved and worst-case hardness certified for each deployed instance.

#### Work 7: Kretschmer (TQC 2021) — "Quantum Pseudorandomness and Classical Complexity"

Constructs an oracle where PRSs exist but classical OWFs do not. It is the methodological template for an oracle separation specific to `𝒞_B`, which §7.5 lists as optional future work (O7). Does not address encoding gauge or gauge-invariant resources.

**Verdict:** Does not pre-empt. Provides the oracle separation methodology.

#### Work 8: Morimae & Yamakawa (CRYPTO 2022, 2024) — Quantum Commitments and One-Wayness

The 2022 paper shows quantum commitments and signatures exist without classical OWFs (from quantum one-wayness). The 2024 paper explores quantum advantage from OWFs. Neither addresses VQA encoding, gauge theory, or invariant resources.

**Verdict:** Does not pre-empt. Provides useful context for the quantum crypto landscape.

#### Work 9: Bansal, Mok, Bharti, Koh & Haug (PRX Quantum 2025) — "Pseudorandom Density Matrices"

Extends the PRS framework to mixed states. Uses stabilizer formalism but not in the context of encoding gauge or VQA circuits. No hardness grounding in DLA dimension.

**Verdict:** Does not pre-empt.

#### Work 10: Larocca et al. (Nature Communications 2024) / Ragone et al. (Nature Communications 2024) / Wiersema et al. (npj Quantum Information 2024) — DLA Theory and Symmetry Classification

These papers (from the VQA community) establish the DLA dimension as the key quantity controlling barren plateaus and expressivity, and — in Wiersema et al. specifically — classify DLAs of 2-local spin systems by symmetry and topology. They are the closest VQA-side references to the proposed paper, and are now (Version 3.0) even more directly relevant: the charge-conservation argument in §7.4.1 is precisely the kind of symmetry classification these papers perform, applied here to a cryptographic end rather than a trainability end. They do not make any cryptographic claims — they are purely about trainability and classical simulation of VQAs.

**Verdict:** Does not pre-empt. These papers are the VQA foundation that the proposed paper builds upon cryptographically, and specifically methodologically for the symmetry-classification argument of §7.4.1. They confirm that `dim(𝔤)` is the right resource to study, and that its value is generically governed by symmetry — a fact the proposed paper is the first to connect to cryptographic hardness.

#### Work 11: Shafin & Tomal (2024) — "Quantum Token Obfuscation via Superposition"

The authors' own prior work. Uses heuristic security arguments (entropy quality scores, adversarial robustness) without formal security reductions. Does not use the encoding gauge framework, gauge-invariant resources, or any Lie-algebraic structure. The proposed paper is a substantial formal upgrade.

**Verdict:** Prior work by the authors. Does not pre-empt. Provides motivation and establishes prior engagement with quantum cryptography.

#### Work 12: Brandão, Harrow & Horodecki (CMP 2016) — "Local Random Quantum Circuits are Approximate Polynomial Designs"

Proves that random local circuits achieve approximate t-designs at polynomial depth. It is background for the design-depth question of Contribution 3, which for Family B is open: Theorem D4′ is conditional on the unproven Lemma C (item O5, §7.3). A 2-design does not give a PRU (§7.3). Not a cryptographic paper.

**Verdict:** Does not pre-empt. Background for the design theory of §7.3; the PRU itself is only a conjecture (Conjecture PRU).

#### Work 13: Sachdev & Ye (1993); Kitaev (2015, KITP) — The SYK Model

The original references for the random Majorana Hamiltonian ("SYK") model, now explicitly invoked in this document's naming of Family B. Studied for quantum chaos, holography, and (more recently) random circuit complexity — not for cryptography.

**Verdict:** Does not pre-empt. Provides the physical origin and naming convention for Family B; to our knowledge, the proposed paper is the first to use this model class (in its mixed-Majorana-degree form) as a certified sampling family for cryptography (§7.2).

#### Work 14: Fefferman, Ghosh, Sinha & Yuen (arXiv:2504.15343, 2025) — "The Hardness of Learning Quantum Circuits and its Cryptographic Applications"

Constructs one-way state generators (OWSGs), quantum bit commitments, and digital signatures from a "computational no-learning"/"no-cloning" hardness conjecture on the output states of random 1D brickwork circuits at depth `O(log²n)`, via a concrete (non-oracle) protocol: classical key = circuit description, quantum output = the circuit's output state, verification applies the inverse circuit and checks for the all-zero outcome. Structurally close to what a state-based (rather than distribution/puzzle-based) version of our construction would look like — found during the same literature dive that identified Khurana-Tomer (Work 6) as the primary framework.

**Verdict:** Does not pre-empt. Different circuit ensemble (generic 1D brickwork vs. our certified Majorana family `𝒞_B`), and — unlike Khurana-Tomer's route — their hardness source is a freshly invented conjecture specific to their own ensemble rather than an established complexity assumption, which is why this paper does not adopt it as primary (§4.2). Retained as corroborating evidence that state/circuit-learning hardness is a fruitful direction for VQA-circuit-based cryptography, and as a fallback template should Conjecture AH (O1, §11.1) be refuted.

#### Work 15: Hiroka, Hsieh & Morimae (arXiv:2507.01292, 2025) — "Hardness of Quantum Distribution Learning and Quantum Cryptography"

Proves a constructive, black-box equivalence: one-way puzzles exist **if and only if** proper quantum distribution learning is hard on average. It offers a second possible route to one-way-puzzle security for `𝒞_B`, through the average-case hardness of learning its output distributions, independent of the `P^#P`/anticoncentration route of Khurana–Tomer.

**Verdict:** Does not pre-empt. A distinct, independently-discovered equivalence theorem in the same MicroCrypt landscape. It is not adopted as the primary route because the Khurana–Tomer route is further developed for `𝒞_B` (anticoncentration and near-exact average-case hardness are proved), whereas this route would need a new average-case learning-hardness assumption for `𝒞_B`. Retained as a second candidate path and cross-check on the overall direction (both routes converge on "distribution/circuit-learning hardness begets one-way puzzles").

#### Work 16 (new, v5.0): Morimae, Shirakawa & Yamakawa (arXiv:2410.00499, STOC 2025) — "Cryptographic Characterization of Quantum Advantage"

Proves that inefficient-verifier proofs of quantumness (IV-PoQ) exist **iff** classically-secure one-way puzzles exist. In their definition Samp is QPT, Ver is unbounded, adversaries are uniform PPT, correctness is `1 − negl`, and the gap is inverse-polynomial; they note that no amplification is known in the classical setting. They also show that the "quantum advantage assumption" (average-case `#P`-hardness plus anticoncentration) together with `P^#P ⊄ ioBPP^NP` yields quantum advantage samplers.

**Verdict:** Framework, not competitor. Construction C1 is an explicit classically-secure one-way puzzle in their sense, on a certified fermionic family, with **proved** correctness.

#### Work 17 (new, v5.0): Aaronson & Chen (CCC 2017) and Aaronson & Gunn (arXiv:1910.12085) — HOG/QUATH and XHOG/XQUATH

QUATH and XQUATH are the standard assumptions for classical hardness of heavy-output and linear cross-entropy tasks; Aaronson–Gunn Theorem 1 gives the XHOG threshold `1/2 + 1/(2b)`. Theorem C1 adapts their reduction from "k samples of one circuit" to "one sample from each of k circuits". That change is what makes correctness provable under the stabilizer twirl; optimising the reduction's estimator also sharpens the threshold to `1/b` (v5.5).

**Caveat:** Gao, Kalinowski, Chou, Lukin, Barak & Choi (PRX Quantum 5, 010334, 2024) "appear to refute XQUATH, at least in some instances": geometrically local 1D/2D circuits at fixed depth, attacked by gate omission and patching. `𝒞_B` is all-to-all with `Θ(n⁴)` rotations per layer, so it is outside that regime.

#### Work 18 (new, v5.0): Chung, Goldin & Gray (CRYPTO 2024) — "On Central Primitives for Quantum Cryptography with Classical Communication"

Shows that one-way puzzles are equivalent to distributional one-way puzzles (used as KT Theorem 4.3 to amplify the next-bit puzzle), and gives combiners, amplification, and a universal construction.

**Verdict:** Framework reference.

#### Work 19 (new, v5.0): Oszmaniec, Dangniam, Morales & Zimborás (PRX Quantum 3, 020328, 2022) — "Fermion Sampling"; Mathur & Kerenidis (arXiv:2609.40100, 2026) — "Logarithmic-Depth Fermion Sampling"

- **Fermion Sampling:** fermionic linear optics (passive `U(d)` or active `SO(2d)`) acting on products of four-mode magic states. It proves anticoncentration (Paley–Zygmund, without a 2-design) and robust average-case hardness of near-exact computation; multiplicative-approximation hardness remains a conjecture.
- **Mathur–Kerenidis (September 2026):** log-depth passive FLO with collision-level anticoncentration and average-case `#P`-hardness of estimation to additive error `2^{−O(n log² n)}`.

**Verdict: the closest competitors for the repaired framing.**
- Fermion Sampling also satisfies KT Definition 5.1(1). Combined with KT it would also yield one-way puzzles from a fermionic family, so "first fermionic instantiation of KT" must **not** be claimed.
- On *average-case hardness*, `𝒞_B` now has the same kind of result (v5.1): exact (Theorem W2A) and additive `2^{−O(M log M)}` (Corollary W2A-R). Quantitatively those works remain stronger in `n`, because `M = Θ(n⁴L)` rotations make the tolerated error far smaller than Mathur–Kerenidis's `2^{−O(n log² n)}`.
- `𝒞_B` differs in three ways: it is a non-Gaussian *circuit* family (Majorana monomials of degree 3–4) rather than Gaussian optics plus magic inputs; every instance is **certified** universal with an explicit compiler; and its anticoncentration is exact via the stabilizer twirl, with an efficiently computable untwirled version (Theorem D1′).

The paper must position against both works explicitly.

#### Work 20 (new, v5.0): Aguilar, Cichy, Eisert & Bittel (arXiv:2408.00081, 2024) — "Full Classification of Pauli Lie Algebras"

Classifies all Lie algebras generated by Pauli strings into six Clifford-inequivalent families, with efficiently computable universality criteria; the explicit algorithm is left to future work.

**Verdict:** Pre-empts any claim that deciding full `su(2ⁿ)` for Pauli generators is new. Lemma A and the certificate are special-purpose, explicit and **constructive** (they yield compilations, §7.7). The novelty claim is restricted to constructivity, certified keygen, and the probabilistic lemmas.

#### Work 21 (new, v5.0): PRUs from one-way functions — Metger, Poremba, Sinha & Yuen (FOCS 2024); Ma & Huang (arXiv:2410.10116); Schuster, Haferkamp & Huang (arXiv:2407.07754)

- **Metger–Poremba–Sinha–Yuen:** linear-depth `t`-designs and non-adaptive PRUs (random Clifford × binary phase × permutation).
- **Ma–Huang:** adaptive and strong PRUs from quantum-secure one-way functions.
- **Schuster–Haferkamp–Huang:** designs in `log n` depth and PRUs in `poly(log n)` (1D) or `poly(log log n)` (all-to-all) depth.

**Verdict:** These establish PRU existence from one-way functions, which a PRF-keyed Family-B PRU already assumes. The v4.x PRU contribution is therefore downgraded to Conjecture PRU (§7.3).

### 8.3 Non-Overlap Summary Table (revised, v5.0)

| Work | Fermionic circuit family? | Certified per instance? | Proven anticoncentration? | Cryptographic primitive? | Worst-case (average-case) hardness for deployed instance? |
|---|---|---|---|---|---|
| Khurana–Tomer (2025) | ✗ (generic framework) | ✗ | n/a (hypothesis) | ✓ OWPuzz, commitments (framework) | n/a |
| Morimae–Shirakawa–Yamakawa (2025) | ✗ (generic) | ✗ | n/a | ✓ IV-PoQ ⇔ classically-secure OWPuzz | n/a |
| Aaronson–Gunn (2019) | ✗ (RCS) | ✗ | ✗ | XHOG hardness (from XQUATH) | ✗ |
| Fermion Sampling (2022) | ✓ (FLO + magic inputs) | ✗ | ✓ | ✗ (advantage only) | ✓ (family level; average-case near-exact) |
| Mathur–Kerenidis (2026) | ✓ (passive FLO, log depth) | ✗ | ✓ | ✗ | ✓ (average-case, additive `2^{−O(n log² n)}`) |
| Aguilar–Cichy–Eisert–Bittel (2024) | ✗ (Pauli Lie algebras) | classification, non-constructive | n/a | ✗ | n/a |
| PRU constructions (MPSY / Ma–Huang / SHH) | ✗ | ✗ | n/a | ✓ PRUs from OWFs | n/a |
| Kretschmer–Qian–Tal (2025) | ✗ | ✗ | ✗ | ✓ QC-OWF (oracle world) | ✗ |
| Lu et al. (2026) | ✗ | ✗ | ✗ | ✓ PQC from stabilizer decoding | ✗ |
| Larocca / Ragone / Wiersema (2024) | partial (DLA theory) | ✗ | ✗ | ✗ | ✗ |
| **Proposed paper (v5.1)** | **✓ (SYK-type Majorana circuits)** | **✓ (constructive certificate)** | **✓ (exact, stabilizer twirl) + computable untwirled** | **✓ C1 (classical, ⇐ XQUATH), C2 (quantum, ⇐ AH)** | **✓ (Proposition U; average-case exact / `2^{−O(M log M)}`, Theorem W2A)** |

### 8.4 Final Novelty Verdict (revised, v5.0)

> **Defensible novelty.**
> (1) A certified, physically motivated (SYK-type) circuit family for sampling-based cryptography. Each deployed key carries a constructive proof of universality and hence worst-case `#P`-hardness.
> (2) Exact anticoncentration via the stabilizer twirl, together with the collision identity for uniform-phase Pauli-rotation ensembles. The identity is a reusable, efficiently computable diagnostic.
> (3) A classically-secure one-way puzzle (IV-PoQ) with **proved** correctness, and a reduction to XQUATH adapted to independent circuits.
> (4) The exact symmetry classification of Hubbard and Majorana families, including the exact `n=8` Hubbard DLA from a new charge-sector algorithm.
> (5) Average-case hardness of exact and near-exact computation for every cost-certified instance (Theorem W2A, Corollary W2A-R). The reduction follows Movassagh and Kondo–Mori–Movassagh. What is specific is the embedding of worst-case instances through the compiler, under stabilizer and mask randomization. This removes the qualitative hardness gap to Fermion Sampling.
>
> **Not novel, and must not be claimed:** the KT/MSY frameworks themselves; deciding full `su(2ⁿ)` for Pauli generators (Aguilar et al.); "first fermionic quantum-advantage family" (Fermion Sampling); PRU existence (Ma–Huang et al.); "gauge-robustness" as a security property (automatic, Proposition R); the Cayley-path / Berlekamp–Welch / extrapolation method itself (Movassagh; BFNV; Kondo–Mori–Movassagh; random-angle paths in Krovi).

The idea remains novel in its combination and certification angle, but it is **incremental relative to the KT/MSY frameworks** — an instantiation with new tools, not a new paradigm.

---

## 9. What Is Novel (revised, v5.0)

Versions 3.0–4.4 claimed novelty at six "levels", including a "new security property" (gauge-robustness) and "representation independence as a cryptographic design principle". Both were artifacts of the errors corrected in v5.0 (Proposition R), and those levels are withdrawn. The defensible novelty is narrower and concrete:

1. **Constructive certification as a cryptographic discipline.** Certified key generation, with a certificate that is also an exact compiler with bounded compile costs (Proposition U; cost bound added in v5.5), gives every deployed key a proof of universality and worst-case `#P`-hardness. Pauli Lie-algebra classification (Aguilar et al.) decides universality; it does not compile and is not used at keygen.
2. **Exact anticoncentration by stabilizer twirling, and the collision identity.** Proposition AC removes the anticoncentration hypothesis from KT Definition 5.1 for this family. Theorem D1′ turns anticoncentration of uniform-phase Pauli-rotation ensembles into an efficiently computable Lagrangian-intersection statistic. This is a tool of independent interest (QAOA-type circuits with random angles, Pauli-rotation designs).
3. **A classically-secure one-way puzzle with proved correctness** (Theorem C1). Correctness of XEB/XHOG-style proofs of quantumness usually rests on Porter–Thomas heuristics; here it is a theorem.
4. **Symmetry classification with exact data** — the Hubbard charge-sector bound and exact DLA values through `n=8`, single-degree parity confinement, and mixed-degree fullness — framed as a design constraint for sampling-based cryptography.
5. **Average-case hardness for every cost-certified instance** (Theorem W2A, Corollary W2A-R; v5.1, revised v5.5). The method is Movassagh's and Kondo–Mori–Movassagh's; random-angle paths also appear in Krovi. New here: worst-case instances are embedded into every instance accepted by the cost-bounded certificate, through the compiler, under stabilizer and mask randomization.

## 10. Why This Is Impactful (revised, v5.0)

- **For quantum cryptography:** a concrete, certified, physically motivated instantiation of the quantum-advantage-to-cryptography paradigm, with every assumption named and of standard form. It contributes to the effort to identify trustworthy instantiations of MicroCrypt primitives.
- **For quantum advantage:** proved correctness of a cross-entropy proof of quantumness (via twirling), and a classical algorithm for exact second-moment anticoncentration of Pauli-rotation ensembles. Both are directly usable in benchmarking.
- **For VQA/DLA theory:** a worked example of symmetry classification deciding a downstream property (universality, hence hardness), plus algorithms for grouped-generator DLAs.
- **For the authors' program:** the encoding-gauge results feed in honestly — as encoding-invariant certification and correct multi-encoding verification — rather than as an overstated security property.

## 11. Status of Results and Verification (revised, v5.0)

### 11.1 Mathematical Status

**Proved (in this document and the code):**

| Result | Where |
|---|---|
| Symmetry classification (charge-sector bound; parity confinement; mixed-degree fullness via Lemma A + certificate; genericity lemmas) | §7.4 |
| Exact Hubbard DLA `24/343/4658` (`n = 4/6/8`) | §7.4.1, §7.6 |
| Proposition R (re-encoding robustness is automatic) | §7.1 |
| Proposition AC (exact anticoncentration of `𝒞_B`) | §7.2 |
| Proposition U (cost-bounded certified universality ⇒ worst-case `#P`-hardness; cost bound added in v5.5) | §7.7 |
| Theorem C1(i) (XHOG correctness) and C1(ii) (reduction to XQUATH) | §7.2 |
| Theorem C2 (KT instantiation; conditional on AH + complexity hypothesis) | §7.2 |
| Theorem W2A (average-case `#P`-hardness of exact computation) and Corollary W2A-R (additive error `2^{−O(M log M)}`; real-number model, bit model sketched), v5.1, revised v5.5 | §7.2 |
| Remark XQ (at the `2^{−3n}` scale XQUATH(𝒞_B) concerns single Pauli expectations; it is false at `L = 0`), v5.5 | §7.2 |
| Proposition FS (fixed low-degree Fourier support), v5.2; Corollary FS-R and Remark MP, v5.5 | §7.2 |
| Theorem D1′ (collision identity); Lemma P; corrected D1/D2/D3 | §7.3 |

**Open items:**

| # | Item | Nature | Difficulty |
|---|---|---|---|
| O1 | Conjecture AH(𝒞_B) | Standard-form conjecture (same status as RCS/BosonSampling/Fermion Sampling conjectures); not expected to be proved | — |
| O2 | Average-case `#P`-hardness of **exact/near-exact** computation for continuous-angle `𝒞_B` (worst-to-average reduction) | **Closed in v5.1:** Theorem W2A (exact, `3/4 + 1/poly` fraction) and Corollary W2A-R (additive `2^{−O(M log M)}`, `1 − O(1/M)` fraction), §7.2 | Done. Optional strengthenings: constant-fraction robustness via a robust Berlekamp–Welch decoder (`BPP^NP`, as in BFLL); Krovi-type `2^{−O(M)}`; the discrete `q`-bit grid |
| O3 | XQUATH(𝒞_B) | Standard-form conjecture with known counterexamples in other regimes (Gao et al.) | — |
| O4 | Conjecture AC-native (untwirled anticoncentration at `O(1)` layers) | Conjecture with strong numerics (exact `n ≤ 7`; Monte Carlo to `n = 48` via Theorem D1′) | Medium–high (random-transvection mixing) |
| O5 | Lemma C (comparison with detours) → polynomial-depth gap (D4′) | Unproven; not needed for the crypto theorems | Medium–high |
| O6 | Classical attacks on `𝒞_B` beyond Clifford rounding (Pauli-path, tensor networks, light-cone/patching variants) | **First full pass done (v5.2–v5.3, §7.2); revised in v5.5 after an internal review.** Attacks covered: near-Clifford (continuous and `q = 4`), near-Gaussian, Pauli-path, omission/patching, low-degree (Proposition FS, Corollary FS-R), full-support samplers built from few-body correlators, post-selection, and Majorana/Pauli propagation (Remark MP); a tensor-network contraction-order search; decay laws validated; costs to `n = 100`. Exact simulation with post-selection is the best known attack, and 128-bit security needs `n ≈ 100` | Open-ended: check new simulators as they appear; prove a bound for full-support samplers built from few-body correlators; noise-aware attacks once a near-term variant exists (O9) |
| O9 | Near-term variant: sparse certified layers with `poly(n) ≪ n⁴` rotations (one full layer is `≈ 10⁷` CNOTs at `n = 60`) that keep Theorems C1/W2A and the attack margins | Open (new in v5.2) | Medium |
| O7 | Oracle separation specific to `𝒞_B` | Optional | Medium (cryptographer) |
| O8 | Family A within-sector universality (could Hubbard sampling satisfy KT Definition 5.1?) | Open | Medium |

### 11.2 Computational Status (v5.0)

New and verified in code (`gauge_robust_crypto`, 105 tests passing):
- **Fast statevector kernels** (`core/pauli_fast.py`): O(2ⁿ) per Pauli rotation instead of dense `2ⁿ×2ⁿ` unitaries.
- **Exact uniform stabilizer sampler** (`core/stabilizer.py`): verified bijective, with exact 2- and 3-design frame potentials and a non-Haar 4th moment at `n ≤ 3`.
- **Correct encodings:** JW, parity and Fenwick-tree BK are derived by exact signed conjugation; ternary tree is built by tree paths. All are CAR-checked for `n ≤ 10`, the symplectic equivalence is verified, and occupation states are prepared in every encoding.
- **Native gauge checks:** Hubbard `n=4` gives `dim 𝔤 = 24` with `M₂` identical to `10⁻¹²` in all four encodings, while the maximum generator weight is 2/3/4/4. Family B `n=5` gives 1023 in all four encodings.
- **Constructive certificate and compiler**, with exact compilation to `≈10⁻¹⁴`. Costs are in the table of §7.7.
- **Anticoncentration diagnostics** (`validation/anticoncentration.py`): exact chain, coin enumeration, transvection Monte Carlo, and chain spectrum. This reproduces the v4.x chain-gap numbers, which previously had no code, and adds singular-value gaps.
- **Crypto layer** (`crypto/puzzles.py`): `CertifiedSamplingFamily` (rejects `q ≤ 3`), `XHOGPuzzle`, `NextBitPuzzle`, `collision_statistics`.

**XHOG experiment** (64 independent circuits per `n`, `L = 1`, b = 3/2 threshold; mean score ± standard error):

| `n` | `m` | exact honest mean `μ_n` | honest sampler | Clifford-rounding attack | uniform guessing |
|---|---|---|---|---|---|
| 5 | 15 | 1.939 | 1.83 ± 0.13 | 1.25 ± 0.11 | 0.97 ± 0.13 |
| 6 | 35 | 1.969 | 2.13 ± 0.20 | 1.08 ± 0.12 | 1.04 ± 0.12 |
| 7 | 70 | 1.984 | 1.91 ± 0.17 | 1.08 ± 0.15 | 1.07 ± 0.11 |
| 8 | 126 | 1.992 | 2.23 ± 0.20 | 0.85 ± 0.10 | 0.99 ± 0.11 |
| 9 | 210 | 1.996 | 1.90 ± 0.16 | 1.09 ± 0.10 | 1.11 ± 0.13 |
| 10 | 330 | 1.998 | 1.85 ± 0.15 | 1.07 ± 0.13 | 1.00 ± 0.13 |

Entries are per-circuit mean scores `2ⁿ p_C(z)` ± standard error over 64 circuits (`scripts/reproduce_v5_numerics.py --only xhog`). The verifier thresholds the mean over `k = Θ(n)` circuits (`k(n) = ⌈K_n·n ln 2⌉` for `2^{−n}` correctness error: about `39n` at `n = 5`, tending to `33n`), so the separation between honest (≈ 2) and classical baselines (≈ 1) becomes decisive.

The honest sampler scores ≈ 2 = `μ_n`. Uniform guessing scores ≈ 1. The Clifford-rounding attack — round every angle to `{kπ/4}` and sample the resulting stabilizer circuit classically — falls to the uniform level from `n = 6` on, because rounding errors compound over `Θ(n⁴)` rotations.

Still valuable (not load-bearing): the exact Hubbard DLA at `n=10` (sector method); chain spectra at `n=7,8` (sparse eigensolvers); larger-`n` XHOG and attack studies using the fast kernels (`n ≈ 20` is feasible).

### 11.3 Internal Audit of Theorems C1, C2 and W2A (v5.2)

**What this is, and what it is not.** Version 5.2 records an *internal* adversarial audit of Theorems C1, C2 and W2A, and version 5.4 adds machine checks (below):
- every step was re-derived;
- each claim about another paper was checked against its text: KT §5 verbatim, Aaronson–Gunn Definition 1 and Theorem 1, and BBCCGH Proposition 1 and Figure 1.

Neither replaces an independent reader; that role falls to the readers of the preprint and to referees.

| Item | Verdict | Finding / action |
|---|---|---|
| C1(i), correctness | ✓ | The moments come from Proposition AC, and Maurer's inequality is applied correctly. The constant `k ≈ 48λ ln 2` at `b = 3/2` was re-derived — but only asymptotically; the exact `K_n > 48` was supplied by the v5.5 internal review. |
| C1(ii), reduction to XQUATH | ✓ (minor) | The MSE identity was re-derived. `w` is uniform given the adversary's view, and the position `j` is hidden, so `E[p₀·1{z_j = w}] = 2^{−n}E[p_{C_j}(z_j)]`. Minor: align the asymptotic quantifiers of XQUATH (infinitely often vs. almost everywhere) with MSY's definition of classical security — routine. |
| C2, statement | ✓ | KT Definition 5.1 checked verbatim. The same polynomial `p(n)` appears in parts (1) and (2), and the proof in §7.2 handles this. Theorems 5.1, 5.2 and 4.3 compose as cited. |
| C2, explicit construction | ✗ → fixed | The displayed native puzzle is not the puzzle that KT Theorems 5.1 and 5.2 prove secure: Theorem 5.1 builds a size-mixture, mode-bit distribution. Construction C2 is restated accordingly; the native variant now needs Conjecture NAH (§7.2); the code docstrings are corrected, and `kt_theorem51_sample` is added. |
| C2, implementability | minor | Continuous angles must be given as `b`-bit numbers, and the QPT sampler implements them to precision `2^{−poly(n)}` (Solovay–Kitaev). The resulting `2^{−poly}` statistical error is absorbed by KT's definitions. This must be stated in the paper. |
| W2A, exact version | ✓ (model) | All steps re-derived. The real-arithmetic model is that of BFNV and Movassagh. It can be phrased with the Cayley coordinates `u_j` as the instance description, so that the reduction uses field operations only. |
| W2A-R, robust version | ✓ | The union bound, Cauchy tail, Lebesgue constant and Chebyshev extremal bound were re-derived. The oracle's guarantee is stated on truncated inputs, so Lemma W4 applies to the queries. |
| Proposition FS (new) | ✓ (scope ✗ → fixed in v5.5) | Proved from the 2-design property. Both the identity and the second moments are verified exactly in the tests. The stated scope was too broad; the v5.5 internal review found this. |

**Residual risks (to flag for referees):**
1. Theorem C1 inherits XQUATH's known fragility (Gao et al.), although the attack study finds no efficient attack near the XQUATH level for `n ≥ 10`.
2. Conjecture AH is unproved, as it is for every sampling proposal.
3. Theorem W2A rests on the real-RAM idealisation; Corollary W2A-R is the bit-model statement.
4. *Concrete security (v5.5).* `n = 60` gives only about 87 bits against known attacks, and 128-bit security needs `n ≈ 100`. Full-support samplers built from few-body correlators have no proved bound.

#### Verification strategy and machine checks (v5.4)

Verification rests on three layers, strongest first.
1. **Machine checks.** Every proof step that can be stated as an equality, an inequality or a finite computation is checked by code in `tests/test_all.py`, so a reader can verify it by running it.
2. **Refereed building blocks.** Where a theorem composes published, refereed results — C2 composes KT Theorems 5.1, 5.2 and 4.3; C1(ii) adapts Aaronson–Gunn Theorem 1; W2A follows the BFNV/Movassagh template — the new work is checking hypotheses, and those checks are machine checks.
3. **Independent review.** The new proofs — the C1(ii) adaptation, Theorem W2A, Proposition FS with Corollary FS-R, and Remark MP — are flagged for readers and referees, together with the checks below.

| Proof step | How it is checked | Test |
|---|---|---|
| Proposition AC: exact 2nd and 3rd moments | exact enumeration of all stabilizer states at `n ≤ 3` | `TestFastPauliAndStabilizer` |
| C1(i): moments and the Maurer bound | moments from Proposition AC; honest scores ≈ `μ_n` | `TestPuzzles` |
| **C1(ii): the MSE identity, including both hiding claims** (`w` uniform given the view; position `j` hidden) | **exact enumeration** over every challenge, position, shift and output of an *arbitrary* randomised adversary, on mask-invariant families (`n = 2, 3`; `k = 2, 3`), to `10⁻¹²`. This holds for every estimator scale `c ∈ {1.25, 1.5, 2, 3}`. A negative control without the output shift fails | `TestProofChecks` |
| C2: hypotheses (KT Definition 5.1) | Proposition AC (exact) and a verbatim comparison with KT §5 | `TestFastPauliAndStabilizer`; §7.2 |
| C2: conclusion | KT Theorems 5.1, 5.2 and 4.3 (STOC 2025, refereed) — cited, not re-proved | — |
| Remark XQ: Parseval identity and the single-Pauli gain | exact over all masks; `E_s` exact over all 1080 stabilizer states | `TestProofChecks` |
| Proposition U: cost-bounded certificate | a known expensive certified instance is rejected; each compiled gate costs `≤ 9B(n)` | `TestCostBoundedCertificate` |
| Proposition U and Lemma W2: embedding | exact compilation, with statevector agreement to `10⁻¹⁴`; stabilizer preparation exact, global phase included, for all 60 states at `n = 2` | `TestCertifiedUniversality`, `TestWorstToAverage` |
| Lemmas W1 and W3 | Cayley identity; degree `≤ 4M` checked by exact finite differences | `TestWorstToAverage` |
| Lemma W4 | closed-form Cauchy KL against quadrature; the inequality chain on a grid | `TestWorstToAverage`, `TestProofChecks` |
| W2A: Markov step | exact rational identity, gap `= (7/2 + 1/β)/(8β − 1) > 0` | `TestProofChecks` |
| W2A: decoding | exact end-to-end recovery of `p(0)` through a corrupted oracle (`n = 5–7`) | `TestWorstToAverage` |
| W2A-R: constants | parameter bounds for `M = 1…10⁶` | `TestWorstToAverage` |
| Proposition FS | Fourier identity; `E_s[p̂(S)²] = 1/(2ⁿ+1)` exactly over all 1080 stabilizer states | `TestAttacks` |
| Scope of Proposition FS: the third moment `E_s[p̂(S)p̂(T)p̂(S△T)] = 2/((2ⁿ+1)(2ⁿ+2))`; Corollary FS-R's Jensen step | exact over all 1080 stabilizer states at `n = 3`, for any `V` and mask | `TestProofChecks` |
| Remark MP: subspace-surrogate gain `≤ w_V/(2ⁿ+1)`, with equality at the projection | exact over all 1080 stabilizer states at `n = 3`, for random sets `V` | `TestProofChecks` |
| Attack-study code: Jordan–Wigner mean weight; Majorana-length table (a bijection onto all Pauli strings); post-selection cost table; LP optimum `≥` implemented sampler; the sign sampler beating the FS singleton bound at `n = 6` | exact against the generator supports; seeded emulation | `TestAttacks` |

**Not machine-checked** — this is where independent checking is most valuable:
- reasoning beyond the finite checks above: the asymptotic quantifiers of C1(ii) against MSY's definition, the real-number model of W2A, and the bit-model version of W2A-R, which is only sketched;
- the cited theorems themselves (KT, Aaronson–Gunn, Maurer, BBCCGH, Chyzak–Nielsen, Rivlin), taken from refereed sources;
- the reversible-circuit encoding of the `#SAT` worst case, which is standard; only the IQP test instance is executed.

## 12. Glossary of Key Terms (revised, v5.0)

| Term | Definition |
|---|---|
| **Encoding gauge** | The Clifford-equivalence class of fermion-to-qubit encodings (JW, parity, Bravyi-Kitaev, ternary tree; all CAR-verified in the code) |
| **Gauge-invariant / -covariant** | Unchanged (`dim 𝔤`, `M₂`) / changed (Pauli weight) under re-encoding |
| **Gauge floor (Proposition 1)** | `cost* ≤ min(poly(dim 𝔤), 2^{O(M₂)})` for the known simulators — a **necessary-condition filter** for classical hardness, not a lower bound |
| **Proposition R** | Security against efficient adversaries is automatically robust to efficient re-encodings; "gauge-robustness" is not an extra property |
| **Dynamical Lie algebra (DLA)** | The real Lie algebra generated by the ansatz generators (grouped generators for Hubbard HVA, single Paulis for Family B) |
| **Symmetry-restricted DLA** | A DLA confined to a proper subalgebra by physical symmetries (charge conservation; fermion parity) |
| **Certified key generation / constructive certificate** | Sample a Family-B instance, accept only if the Lemma-A certificate harvests all `2n` single Majoranas; the recorded bracket chains compile every Pauli rotation exactly (Proposition U) |
| **`𝒞_B`** | Certified Majorana sampling family: random stabilizer input → `L` layers of unit-phase rotations about the certified generators (angles continuous or on a `q ≥ 4`-bit grid) → random X-mask → occupation measurement |
| **Stabilizer twirl** | Using a uniformly random stabilizer input; random stabilizer states form an exact 3-design, which fixes the 2nd and 3rd output moments exactly |
| **Collision identity (Theorem D1′)** | `E[2ⁿΣp²] = E[2^{dim(Λ ∩ W_bΛ)}]` for uniform-phase Pauli-rotation ensembles (random transvection products) |
| **Pauli-mixing chain** | The diagonal-sector Markov chain on nonidentity Paulis induced by one circuit layer (equivalently, random transvections) |
| **One-way puzzle (OWPuzz)** | QPT `Samp → (puzzle, key)`, Boolean `Ver` (possibly inefficient); hard to find any valid key given the puzzle (Khurana–Tomer) |
| **Distributional OWPuzz** | Hard to sample keys statistically close to the true conditional distribution; equivalent to OWPuzz (CGG24) |
| **Classically-secure OWPuzz / IV-PoQ** | OWPuzz secure against PPT adversaries; equivalent to inefficient-verifier proofs of quantumness (MSY) |
| **KT Definition 5.1** | Anticoncentration plus average-case approximate `#P`-hardness for a samplable circuit family; together with `P^#P ⊄ (io)BQP/qpoly` it gives OWPuzzs |
| **Conjecture AH(𝒞_B)** | KT Definition 5.1(2) for `𝒞_B` |
| **XHOG / XQUATH** | Linear-XEB heavy-output task / the Aaronson–Gunn assumption making it classically hard |
| **Construction C1 / C2** | k-circuit XHOG puzzle (classical security) / KT next-bit puzzle (quantum security) |
| **Proposition AC / U** | Exact anticoncentration of `𝒞_B` / cost-bounded certified universality ⇒ worst-case `#P`-hardness |
| **Cost-bounded certificate** | The full-DLA certificate plus an exact check, at key generation, that every compiler Pauli rotation (`Z_q`, `X_q`, `Z_aZ_b`) costs at most `B(n) = 8n⁴` generator rotations |
| **Remark XQ** | At the `2^{−3n}` scale, XQUATH(𝒞_B) is broken by predicting a single Heisenberg-evolved Z-string expectation; it is false at `L = 0` |
| **Cayley path** | `e^{−iθh} = (I − iuh)(I + iuh)^{−1}` with `u = tan(θ/2)` (Cauchy-distributed for uniform `θ`). Interpolating `u` linearly from a worst-case instance to a random one gives output probabilities `Q(t)/D(t)²` with `Q` of degree `≤ 4M` |
| **Proposition FS** | Any sampler whose output distribution has Fourier support on a fixed family `𝒮` of sets has expected XHOG score `≤ 1 + |𝒮|/√(2ⁿ+1)` on `𝒞_B` (via the stabilizer 2-design). Corollary FS-R extends this to samplers `ℓ₁`-close to such a function. It does not cover full-support post-processing of few-body correlators |
| **Remark MP** | Any XQUATH predictor that evaluates, on the stabilizer input, an operator supported on a set of Pauli strings or Majorana monomials (truncated Majorana or Pauli propagation) gains at most the captured Heisenberg weight `× 2^{−2n}/(2ⁿ+1)` per correlator |
| **Post-selection** | Outputting the heaviest candidate under one's own approximation `|ψ′|²`. It scores `≈ 1 + F(H_K − 1)` instead of `1 + F`; an exact simulator scores `≈ n ln 2 + γ` |
| **Stabilizer extent `ξ`** | Minimum `‖c‖₁²` over stabilizer decompositions; for the gate `e^{−iθP}`, `ξ = (cos(φ/2) + tan(π/8)·sin(φ/2))²` with `φ = 2θ mod π/2`. Sets the cost of near-Clifford simulation |
| **Conjecture NAH(𝒞_B)** | KT Definition 5.2 (native approximation hardness) for the native law of `(C, y)`. Needed only by the simplified native next-bit puzzle |
| **Theorem W2A / Corollary W2A-R** | Average-case `#P`-hardness of computing `𝒞_B` output probabilities exactly (`3/4 + 1/poly` fraction) / to additive error `2^{−O(M log M)}` (`1 − O(1/M)` fraction): the `𝒞_B` instances of Movassagh's and Kondo–Mori–Movassagh's results |
| **Clifford-grid pitfall** | Angles `{kπ/4}` give only Clifford gates (classically simulable) although second moments match; hence `q ≥ 4` |
| **PRU** | Keyed unitary family indistinguishable from Haar; exists from OWFs (Ma–Huang); Family-B PRU is Conjecture PRU |
| **Approximate unitary t-design** | First `t` moments close to Haar; **not** sufficient for pseudorandomness |
| **Non-stabilizerness `M₂`** | `−log₂[2^{−n}Σ_P⟨P⟩⁴]`; Haar-typical value `log₂((2ⁿ+3)/4)` |
| **SYK-type / random Majorana circuit** | Rotations about random Majorana monomials (here degrees 3 and 4, random flavors) |
| **MicroCrypt** | Quantum cryptography plausibly existing without classical one-way functions (OWPuzzs, commitments, PRS/PRU-type primitives) |

---

## 13. References and Cited Literature

### From the Encoding Gauge Paper

1. A. Peruzzo et al., "A variational eigenvalue solver on a photonic quantum processor," *Nat. Commun.* **5**, 4213 (2014)
2. J. Tilly et al., "The variational quantum eigensolver: a review of methods and best practices," *Phys. Rep.* **986**, 1 (2022)
3. J. R. McClean et al., "Barren plateaus in quantum neural network training landscapes," *Nat. Commun.* **9**, 4812 (2018)
4. M. Cerezo et al., "Cost function dependent barren plateaus in shallow parametrized quantum circuits," *Nat. Commun.* **12**, 1791 (2021)
5. Z. Holmes et al., "Connecting ansatz expressibility to gradient magnitudes and barren plateaus," *PRX Quantum* **3**, 010313 (2022)
6. S. Wang et al., "Noise-induced barren plateaus in variational quantum algorithms," *Nat. Commun.* **12**, 6961 (2021)
7. E. R. Anschuetz and B. T. Kiani, "Quantum variational algorithms are swamped with traps," *Nat. Commun.* **13**, 7760 (2022)
8. M. Larocca et al., "Barren plateaus in variational quantum computing," *Nat. Rev. Phys.* **7**, 174 (2025)
9. M. Cerezo et al., "Does provable absence of barren plateaus imply classical simulability?," arXiv:2312.09121 (2023)
10. E. Gil-Fuster et al., "On the relation between trainability and dequantization of variational quantum learning models," arXiv:2406.07072 (2024)
11. P. Jordan and E. Wigner, "Über das Paulische Äquivalenzverbot," *Z. Phys.* **47**, 631 (1928)
12. S. B. Bravyi and A. Yu. Kitaev, "Fermionic quantum computation," *Ann. Phys.* **298**, 210 (2002)
13. J. T. Seeley et al., "The Bravyi-Kitaev transformation for quantum computation of electronic structure," *J. Chem. Phys.* **137**, 224109 (2012)
14. Z. Jiang et al., "Optimal fermion-to-qubit mapping via ternary trees," *Quantum* **4**, 276 (2020)
15. M. Steudtner and S. Wehner, "Fermion-to-qubit mappings with varying resource requirements," *New J. Phys.* **20**, 063010 (2018)
16. Y.-A. Chen and Y. Xu, "Equivalence between fermion-to-qubit mappings in two spatial dimensions," *PRX Quantum* **4**, 010326 (2023)
17. A. Tranter et al., "A comparison of the Bravyi-Kitaev and Jordan-Wigner transformations," *J. Chem. Theory Comput.* **14**, 5617 (2018)
18. F. Verstraete and J. I. Cirac, "Mapping local Hamiltonians of fermions to local Hamiltonians of spins," *J. Stat. Mech.* **2005**, P09012 (2005)
19. C. Derby et al., "Compact fermion to qubit mappings," *Phys. Rev. B* **104**, 035118 (2021)
20. A. Angrisani et al., "Classically estimating observables of noiseless quantum circuits," arXiv:2409.01706 (2024)
21. M. S. Rudolph et al., "Classical surrogate simulation of quantum systems with LOWESA," arXiv:2308.09109 (2023)
22. M. L. Goh et al., "Lie-algebraic classical simulations for quantum computing," arXiv:2308.01432 (2023)
23. R. Somma et al., "Efficient solvability of Hamiltonians and limits on the power of some quantum computational models," *Phys. Rev. Lett.* **97**, 190501 (2006)
24. S. Bravyi and D. Gosset, "Improved classical simulation of quantum circuits dominated by Clifford gates," *Phys. Rev. Lett.* **116**, 250501 (2016)
25. L. Leone et al., "Stabilizer Rényi entropy," *Phys. Rev. Lett.* **128**, 050402 (2022)
26. J. Tindall et al., "Efficient tensor network simulation of IBM's Eagle kicked Ising experiment," *PRX Quantum* **5**, 010308 (2024)
27. T. Begušić et al., "Fast and converged classical simulations of evidence for the utility of quantum computing before fault tolerance," *Sci. Adv.* **10**, eadk4321 (2024)
28. D. Aharonov et al., "A polynomial-time classical algorithm for noisy random circuit sampling," *Proc. 55th ACM STOC*, p. 945 (2023)
29. R. Wiersema et al., "Classification of dynamical Lie algebras of 2-local spin systems on linear, circular and fully connected topologies," *npj Quantum Inf.* **10**, 110 (2024) — **[Methodological template for the symmetry-classification argument in §7.4]**
30. S. Bravyi et al., "Simulation of quantum circuits by low-rank stabilizer decompositions," *Quantum* **3**, 181 (2019)
31. M. Ragone et al., "A Lie algebraic theory of barren plateaus for deep parameterized quantum circuits," *Nat. Commun.* **15**, 7172 (2024)
32. E. Fontana et al., "Characterizing barren plateaus in quantum ansatze with the adjoint representation," *Nat. Commun.* **15**, 7171 (2024)

### Quantum Cryptography Literature

33. NIST, "Module-Lattice-Based Key-Encapsulation Mechanism Standard (FIPS 203)," 2024
34. NIST, "Module-Lattice-Based Digital Signature Standard (FIPS 204)," 2024
35. NIST, "Stateless Hash-Based Digital Signature Standard (FIPS 205)," 2024
36. O. Regev, "On lattices, learning with errors, random linear codes, and cryptography," *J. ACM* **56**, 34 (2009)
37. J. Lu, A. Poremba, Y. Quek, and A. Ramkumar, "Post-Quantum Cryptography from Quantum Stabilizer Decoding," arXiv:2603.19110 (2026)
38. Z. Ji, Y.-K. Liu, and F. Song, "Pseudorandom quantum states," *CRYPTO 2018*, LNCS 10993, pp. 126–152 (2018)
39. P. Ananth, L. Qian, and H. Yuen, "Cryptography from pseudorandom quantum states," *CRYPTO 2022*, LNCS 13507, pp. 208–236 (2022)
40. W. Kretschmer, "Quantum pseudorandomness and classical complexity," *TQC 2021*, LIPIcs 197, pp. 2:1–2:20 (2021)
41. T. Morimae and T. Yamakawa, "Quantum commitments and signatures without one-way functions," *CRYPTO 2022*, pp. 269–295 (2022)
42. T. Morimae and T. Yamakawa, "Quantum advantage from one-way functions," *CRYPTO 2024*, LNCS 14924, pp. 359–392 (2024)
43. D. Khurana and K. Tomer, "Founding quantum cryptography on quantum advantage, or, towards cryptography from #P-hardness," arXiv:2409.15248, *STOC 2025*, pp. 178–188 (2025) — **[Primary framework reference for the one-way-puzzle construction, Version 4.0; see §1, §4.2]**
44. A. Gu, L. Leone, S. Ghosh, J. Eisert, S. F. Yelin, and Y. Quek, "Pseudomagic quantum states," *Phys. Rev. Lett.* **132**, 210602 (2024)
45. W. Kretschmer, L. Qian, and A. Tal, "Quantum-computable one-way functions without one-way functions," *STOC 2025*, pp. 189–200 (2025) — **[Related work: a strictly stronger primitive than the one-way puzzle constructed here; retained as it establishes QC-OWFs can exist without classical OWFs, but its proof is oracle-relativized and does not supply a reduction technique this paper adopts, per the Version 4.0 correction, §1]**
46. N. Bansal, W.-K. Mok, K. Bharti, D. E. Koh, and T. Haug, "Pseudorandom density matrices," *PRX Quantum* **6**, 020322 (2025)

### MicroCrypt Landscape and Alternative One-Wayness Routes (New in Version 4.0)

57. B. Fefferman, S. Ghosh, M. Sinha, and H. Yuen, "The Hardness of Learning Quantum Circuits and its Cryptographic Applications," arXiv:2504.15343 (2025) — **[Corroborating/alternative route: one-way state generators from a no-learning conjecture on random circuits; see §8.2 Work 14]**
58. R. Hiroka, M. Hsieh, and T. Morimae, "Hardness of Quantum Distribution Learning and Quantum Cryptography," arXiv:2507.01292 (2025) — **[Corroborating/alternative route: one-way puzzles exist iff proper quantum distribution learning is hard on average; see §8.2 Work 15]**
59. D. Khurana and K. Tomer, "Commitments from Quantum One-Wayness," *STOC 2024* — **[Origin of the one-way puzzle primitive definition used in §4.2, prior to Ref. 43's #P-hardness-based construction]**

### Approximate Unitary Designs Literature (Required for PRU Contribution)

60. F. G. S. L. Brandão, A. W. Harrow, and M. Horodecki, "Local random quantum circuits are approximate polynomial designs," *Commun. Math. Phys.* **346**, 397–434 (2016) — **[Key reference for PRU depth analysis; hypothesis proved to hold for Family B, §7.4.2]**
61. A. W. Harrow and R. A. Low, "Random quantum circuits are approximate polynomial designs," *Commun. Math. Phys.* **291**, 257–302 (2009)
62. N. Brown and A. Fawzi, "Scrambling speed of random quantum circuits," arXiv:1210.6644 (2012)
63. J. Haferkamp, P. Faist, N. B. T. Kothakonda, J. Eisert, and N. Yunger Halpern, "Linear growth of quantum circuit complexity," *Nat. Phys.* **18**, 528–532 (2022)
64. A. M. Dalzell, A. W. Harrow, D. E. Koh, and R. L. La Placa, "Random Quantum Circuits Anticoncentrate in Log Depth," arXiv:2011.12277, *PRX Quantum* **3**, 010333 (2022) — **[New, v4.1: proves anticoncentration in `O(log n)` depth for all-to-all/long-range architectures, directly matching Family B's non-local gate structure; §7.3]**
65. J. Haferkamp and N. Hunter-Jones, "Improved Spectral Gaps for Random Quantum Circuits: Large Local Dimensions and All-to-All Interactions," arXiv:2012.05259, *Phys. Rev. A* **104**, 022417 (2021) — **[New, v4.1: unconditional spectral gap for all-to-all interaction architectures; §7.3]**
66. J. Cotler, N. Hunter-Jones, J. Liu, and B. Yoshida, "Chaos, Complexity, and Random Matrices," arXiv:1706.05400, *JHEP* **11**, 048 (2017) — **[New, v4.1: proves approximate unitary k-design formation for Brownian SYK-type Hamiltonians at depth linear in the number of Majorana modes; the closest physics-matched result for Family B; §7.3]**
67. J. Haah, Y. Liu, and X. Tan, "Efficient Approximate Unitary Designs from Random Pauli Rotations," arXiv:2402.05239, *Commun. Math. Phys.* **406**, 309 (2025) — **[New, v4.4 (D4′ downgraded to a conditional statement in v5.0, Lemma C being unproven): the anchor theorem for D4′ — proves `Ω(1/t)` spectral gap for the uniform-random-Pauli-rotation walk, the fully-random-move-set version of this document's Pauli-mixing chain; §7.3]**

### The SYK Model (Physical Origin of Family B)

68. S. Sachdev and J. Ye, "Gapless spin-fluid ground state in a random, quantum Heisenberg magnet," *Phys. Rev. Lett.* **70**, 3339 (1993)
69. A. Kitaev, "A simple model of quantum holography," KITP seminars (2015)

### Authors' Own Prior Work

70. S. M. Y. I. Tomal and A. A. Shafin, "Quantum Token Obfuscation via Superposition: A Post-Quantum Security Framework Using Multi-Basis Verification and Entropy-Driven Evolution," arXiv:2411.01252 (2024; revised v3, June 2025)
71. S. M. Y. I. Tomal, A. A. Shafin, D. Bhattacharjee, M. D. Amin, and R. S. Shahir, "Quantum-enhanced attention mechanism in NLP: a hybrid classical-quantum approach," arXiv:2501.15630 (2025)
72. S. M. Y. I. Tomal, A. A. Shafin, A. Afaf, and D. Bhattacharjee, "Quantum convolutional neural network: A hybrid quantum-classical approach for iris dataset classification," arXiv:2410.16344 (2024)
73. S. M. Y. I. Tomal and A. A. Shafin, "Geometric Latent Space Tomography with Metric-Preserving Autoencoders," arXiv:2512.15801 (2025)

### Added in Version 5.0 (crypto-layer repair)

74. T. Morimae, Y. Shirakawa, and T. Yamakawa, "Cryptographic Characterization of Quantum Advantage," arXiv:2410.00499, *STOC 2025* — **[IV-PoQ ⇔ classically-secure one-way puzzles; framework for Construction C1]**
75. K.-M. Chung, E. Goldin, and M. Gray, "On Central Primitives for Quantum Cryptography with Classical Communication," arXiv:2402.17715, *CRYPTO 2024* — **[distributional OWPuzz ⇔ OWPuzz (used as KT Thm 4.3)]**
76. S. Aaronson and L. Chen, "Complexity-Theoretic Foundations of Quantum Supremacy Experiments," arXiv:1612.05903, *CCC 2017* — **[HOG, QUATH]**
77. S. Aaronson and S. Gunn, "On the Classical Hardness of Spoofing Linear Cross-Entropy Benchmarking," arXiv:1910.12085 (2019) — **[XQUATH, XHOG threshold 1/2 + 1/(2b); adapted, and sharpened to 1/b, in Theorem C1]**
78. X. Gao, M. Kalinowski, C.-N. Chou, M. D. Lukin, B. Barak, and S. Choi, "Limitations of Linear Cross-Entropy as a Measure for Quantum Advantage," arXiv:2112.01657, *PRX Quantum* **5**, 010334 (2024) — **[evidence against XQUATH for geometrically local circuits at fixed depth]**
79. M. Oszmaniec, N. Dangniam, M. E. S. Morales, and Z. Zimborás, "Fermion Sampling: A Robust Quantum Computational Advantage Scheme Using Fermionic Linear Optics and Magic Input States," arXiv:2012.15825, *PRX Quantum* **3**, 020328 (2022) — **[closest prior fermionic sampling family; proven anticoncentration]**
80. N. Mathur and I. Kerenidis, "Logarithmic-Depth Fermion Sampling: Anticoncentration and Average-Case Hardness," arXiv:2609.40100 (2026) — **[log-depth FLO with anticoncentration and average-case hardness]**
81. G. Aguilar, S. Cichy, J. Eisert, and L. Bittel, "Full Classification of Pauli Lie Algebras," arXiv:2408.00081 (2024) — **[classification of all Pauli-generated Lie algebras; positions Lemma A / the certificate]**
82. T. Metger, A. Poremba, M. Sinha, and H. Yuen, "Simple Constructions of Linear-Depth t-Designs and Pseudorandom Unitaries," arXiv:2404.12647, *FOCS 2024* — **[PRUs (non-adaptive) from OWFs]**
83. F. Ma and H.-Y. Huang, "How to Construct Random Unitaries," arXiv:2410.10116, *STOC 2025* — **[adaptive and strong PRUs from quantum-secure OWFs]**
84. T. Schuster, J. Haferkamp, and H.-Y. Huang, "Random Unitaries in Extremely Low Depth," arXiv:2407.07754 (2024) — **[log-depth designs; poly(log n)-depth PRUs]**
85. R. Kueng and D. Gross, "Qubit Stabilizer States are Complex Projective 3-Designs," arXiv:1510.02767 (2015); Z. Webb, "The Clifford Group Forms a Unitary 3-Design," *QIC* **16**, 1379 (2016); H. Zhu, "Multiqubit Clifford Groups are Unitary 3-Designs," *PRA* **96**, 062336 (2017) — **[basis of Proposition AC]**
86. A. Maurer, "A Bound on the Deviation Probability for Sums of Non-Negative Random Variables," *JIPAM* **4**(1), Art. 15 (2003) — **[Theorem C1(i)]**
87. S. Aaronson, "Quantum Computing, Postselection, and Probabilistic Polynomial-Time," *Proc. R. Soc. A* **461**, 3473 (2005); G. Kuperberg, "How Hard Is It to Approximate the Jones Polynomial?," *Theory of Computing* **11**, 183 (2015) — **[worst-case #P-hardness of multiplicative approximation; Proposition U]**
88. A. Bouland, B. Fefferman, C. Nirkhe, and U. Vazirani, "On the Complexity and Verification of Quantum Random Circuit Sampling," arXiv:1803.04402, *Nat. Phys.* **15**, 159 (2019); R. Movassagh, "The Hardness of Random Quantum Circuits," *Nat. Phys.* (2023), doi:10.1038/s41567-023-02131-2, arXiv:1909.06210 — **[exact average-case hardness: Taylor-truncation (BFNV) and Cayley-path (Movassagh) templates; Theorem W2A specialises the Cayley path]**
89. J. Dehaene and B. De Moor, "Clifford Group, Stabilizer States, and Linear and Quadratic Operations over GF(2)," *PRA* **68**, 042318 (2003) — **[stabilizer-state normal form used by the exact sampler]**
90. Z. Jiang, A. Kalev, W. Mruczkiewicz, and H. Neven, "Optimal Fermion-to-Qubit Mapping via Ternary Trees with Applications to Reduced Quantum States Learning," *Quantum* **4**, 276 (2020) — **[ternary-tree encoding as implemented]**; V. Havlíček et al., "Operator Locality in Quantum Simulation of Fermionic Models," *PRA* **95**, 032332 (2017) — **[Fenwick-tree Bravyi-Kitaev for arbitrary n]**

---

### Added in Version 5.1 (worst-to-average-case reduction)

91. A. Bouland, B. Fefferman, Z. Landau, and Y. Liu, "Noise and the Frontier of Quantum Supremacy," arXiv:2102.01738, *FOCS 2021* — **[additive error `2^{−O(m log m)}` on a `1 − η` (`η < 1/4`) fraction, by a robust Berlekamp–Welch decoder under `BPP^NP` reductions]**
92. Y. Kondo, R. Mori, and R. Movassagh, "Quantum Supremacy and Hardness of Estimating Output Probabilities of Quantum Circuits," arXiv:2102.01960, *FOCS 2021* — **[`2^{−O(m log m)}` robustness, obtained independently]**
93. H. Krovi, "Average-Case Hardness of Estimating Probabilities of Random Quantum Circuits with a Linear Scaling in the Error Exponent," arXiv:2206.05642 (2022) — **[`2^{−O(m)}`]**
94. F. Chyzak and F. Nielsen, "A Closed-Form Formula for the Kullback–Leibler Divergence between Cauchy Distributions," arXiv:1905.10965 (2019) — **[Lemma W4]**
95. A. Montanaro, "Quantum Circuits and Low-Degree Polynomials over F₂," arXiv:1607.08473, *J. Phys. A* (2017); A. Ehrenfeucht and M. Karpinski, "The Computational Complexity of (XOR, AND)-Counting Problems" (1990) — **[computing `gap(f)` for degree-3 `f` over `F₂` is `#P`-hard (Montanaro, Prop. 6); IQP-form test instance of the embedding]**
96. T. J. Rivlin, *Chebyshev Polynomials*, 2nd ed., Wiley (1990); L. R. Welch and E. R. Berlekamp, "Error Correction for Algebraic Block Codes," US Patent 4,633,470 (1986) — **[Chebyshev extremal growth and Lebesgue constants (Corollary W2A-R); Berlekamp–Welch decoding (Theorem W2A)]**

### Added in Version 5.2 (attack study and audit)

97. S. Bravyi, D. Browne, P. Calpin, E. Campbell, D. Gosset, and M. Howard, "Simulation of Quantum Circuits by Low-Rank Stabilizer Decompositions," arXiv:1808.00128, *Quantum* **3**, 181 (2019) — **[stabilizer extent; Prop. 1, multiplicativity for ≤ 3-qubit factors; Fig. 1, sum-over-Cliffords runtime `(cos(θ/2) + tan(π/8) sin(θ/2))^{2m}`]**
98. D. Aharonov, X. Gao, Z. Landau, Y. Liu, and U. Vazirani, "A Polynomial-Time Classical Algorithm for Noisy Random Circuit Sampling," arXiv:2211.03999, *STOC 2023* — **[low-weight Pauli-path samplers. Their truncated function is "not necessarily a distribution" and samples come from BMS17 Lemma 10, so Proposition FS covers them only through Corollary FS-R]**
99. A. Angrisani, A. Schmidhuber, M. S. Rudolph, M. Cerezo, Z. Holmes, and H.-Y. Huang, "Classically Estimating Observables of Noiseless Quantum Circuits," arXiv:2409.01706 (2024) — **[Pauli propagation; guarantees for locally scrambling layers; Remark MP]**
100. B. Dias and R. Koenig, "Classical Simulation of Non-Gaussian Fermionic Circuits," *Quantum* **8**, 1350 (2024); B. Reardon-Smith, M. Oszmaniec, and K. Korzekwa, "Improved Simulation of Quantum Circuits Dominated by Free Fermionic Operations," *Quantum* **8**, 1549 (2024) — **[near-Gaussian simulators; cost exponential in the number of non-Gaussian gates]**
101. I. L. Markov and Y. Shi, "Simulating Quantum Computation by Contracting Tensor Networks," *SIAM J. Comput.* **38**, 963 (2008) — **[tensor-network contraction cost]**

### Added in Version 5.3

102. J. Gray and S. Kourtis, "Hyper-optimized Tensor Network Contraction," arXiv:2002.01935, *Quantum* **5**, 410 (2021) — **[cotengra; used for the contraction-order search of §7.2]**
103. A. Miller, J. Favre, Z. Holmes, Ö. Salehi, R. Chakraborty, A. Nykänen, Z. Zimborás, A. Glos, and G. García-Pérez, "Simulation of Fermionic Circuits Using Majorana Propagation," arXiv:2503.18939 (2025) — **[Heisenberg-picture propagation of Majorana monomials truncated by monomial length; polynomial resources for an ensemble of quantum-chemistry circuits (abstract); Remark MP]**

---

*End of documentation.*

---

**Document Version:** 5.5 (Crypto Layer Repaired; Worst-to-Average Reduction; Attack Study; Audit, Machine Checks and Internal Review)

**Acknowledgment:** The analysis, code, internal reviews and drafting of this document were carried out with the assistance of Claude (Anthropic), an AI model.

**Key changes from v5.4 (this revision, 2026-12-04):**
- **Internal review** of Theorems C1, C2 and W2A and of the attack study (findings below). Every finding was verified before it was accepted.
- **Proposition U / Lemma W2 (Major).** The full-DLA certificate does not bound compile cost: four certified instances at `n = 5` need `2·10⁴`–`1.8·10⁶` rotations for a single Pauli rotation. The certificate is now **cost-bounded**: every compiler Pauli rotation must cost at most `B(n) = 8n⁴`, giving `L* ≤ 9B(n)(g + n² + 3n)`. The code has `certify_compilation_cost` and cost-bounded key generation by default. Published seeds are unchanged for `n = 5–14`, and a cost survey was added to the reproduction script.
- **Theorem C1.**
  - Exact `K_n` (`> 48`) in place of `k ≈ 48λ ln 2`.
  - Explicit quantifiers.
  - Soundness sharpened from `1/2 + 1/(2b)` to `1/b`, by optimising the reduction's estimator; tests cover any estimator scale.
  - Direct IV-PoQ protocol, plus Gao et al.'s actual regime.
  - XQUATH-scale reporting of the rounding spoofer (it violates XQUATH at `n = 5, 6`).
  - **Remark XQ:** at the `2^{−3n}` scale XQUATH(𝒞_B) is broken by predicting a single Z-string expectation, and it is false at `L = 0`. XQUATH is now stated for `L ≥ 1`; Parseval test added.
- **Conjecture AH and Theorem C2.**
  - AH's form was overstated (Major): it is the constant-fraction form of IQP / Fermion Sampling, stronger than the random-circuit-sampling form.
  - AH is restated with a single fixed reduction, `γ = 3` (`p ≥ 6`), and grid angles.
  - Theorem C2 needs grid angles, because KT Definition 5.2 degenerates for continuous angles.
  - Two open regimes (accuracy and success fraction), not one.
  - Fixed-length padding and `t(n)`.
  - One-way puzzles are obtained *from* C2 by KT Theorem 4.3.
  - The NP-oracle claim is withdrawn (an informal remark in KT).
  - The NAH sufficiency argument is added.
  - The stale code and notebook descriptions are fixed.
- **Theorem W2A / Corollary W2A-R.**
  - Stated in Cayley coordinates (real-number BSS model), with quantifiers over the instance sequence.
  - W2A-R is now "proved in the real-number model, bit model sketched".
  - Novelty is reduced (Major): W2A and W2A-R are the `𝒞_B` instances of Movassagh (same `3/4 + 1/poly` fraction) and of Kondo–Mori–Movassagh Theorem 1 (same `1 − O(1/m)`, BPP trade-off). Krovi's stronger `2^{−O(m)}` result may transfer (open). What is specific is the compiler embedding.
  - Paturi citation fixed; decoding-demo description corrected; `√M`-sharper TV bound noted.
- **Attack study (§7.2; review: 0 fatal, 3 Major).**
  - *Scope of Proposition FS (Major).* It covers only samplers whose output distribution has fixed low-degree Fourier support. A sign sampler built from the one-body correlators beats the singleton bound (2.05 vs 1.74 at `n = 6`; 1.56 vs 1.50 at `n = 8`). The mechanism is the third moment `2/((2ⁿ+1)(2ⁿ+2))`, checked exactly. Corollary FS-R (the robust version) is added. The LP optimum over low-degree distributions replaces the suboptimal "best low-degree" column.
  - *Post-selection (Major).* Outputting the heaviest candidate scores `≈ 1 + F(H_K − 1)`, and an exact simulator scores `n ln 2 + γ`. Emulations, the law and attacker-optimistic caveats are added.
  - *Concrete sizes (Major).* Breaking C1 needs only a fraction `f = (b−1)/(n ln 2 + γ − 1)` of its `k` circuits: `2^{86.7}` at `n = 60`, not `2^{92}`. 128-bit security needs `n ≈ 100` (`2^{129.9}` at `λ = 128`). The recommendation is now `n ≥ 100`. "No known memory–time trade-off" replaces the unsupported slicing claim.
  - *Remark MP (new).* Majorana propagation [103] and Pauli propagation against XQUATH. A proved bound: the gain is at most the captured Heisenberg weight × `2^{−2n}/(2ⁿ+1)`. Exact weight profiles show one layer is already Haar-like at `n = 8, 10`, including the best adaptive `K`-sparse capture.
  - *Minor fixes.* Per-term costs counted (exact simulation is cheapest from `n = 8`); mean versus typical decay rates; 1.01 → 1.02; the gate-by-gate Gaussian claim is automatic; one bit cheaper on the `q = 4` grid; TN search budget stated; `jw_mean_weight` off-by-one fixed (Jordan–Wigner CNOT counts).
- **Code:** 135 tests, all passing; the notebook is regenerated. `crypto/attacks.py` gains post-selection scores and laws, the sign sampler, degree-`k` truncation argmax, the LP optimum, Corollary FS-R, the C1 cost columns and Heisenberg weight profiles. `reproduce_v5_numerics.py --only attacks` gains three subsections: post-selection law, full-support samplers and Remark MP.
- **Consistency pass.** Pre-v5 passages that still stated withdrawn claims are restated in v5.0 terms. These are the opening of §1, item 3 of §5.1 (Proposition 1 bounds the known simulators from above; it is not a lower bound), and the §8.2 comparison tables and verdicts for Works 1–7 and 12–15. Those now make no gauge-robustness or gauge-floor security claims, state PRUs only as a conjecture, report the worst-to-average status of v5.1, and describe Khurana–Tomer's average-case hardness as their hypothesis (Definition 5.1) rather than a result.

**Key changes from v5.3 (the v5.4 revision, 2026-12-03):**
- **Verification strategy** (§11.3): three layers — machine checks, refereed building blocks, and independent review of the preprint.
- **New machine checks** (`TestProofChecks`):
  - the C1(ii) MSE identity is verified by exact enumeration against arbitrary randomised adversaries, including the hiding claims, with a negative control;
  - W2A's Markov step is now an exact rational identity (stated in the proof);
  - Lemma W4's inequality chain is checked on a grid.
- §11.3 gains a table mapping each proof step to its check, and lists the steps that are **not** machine-checked, for referees.
- **Code:** 125 tests, all passing.

**Key changes from v5.2 (the v5.3 revision, 2026-12-02):**
- **O6, first full pass completed (§7.2).**
  - *Tensor networks:* contraction-order search with cotengra on the exact amplitude network (verified against the statevector). Best widths found versus circuit order: n=6: 11 vs 7, n=8: 13 vs 9, n=10: 20 vs 11. The generic optimiser never beats statevector-order contraction.
  - *Near-Gaussian simulators:* Gaussian rounding (step `π/2`) emulated, losing 0.29 bits of fidelity per rotation versus 0.074 for Clifford rounding. The two-term Gaussian expansion costs 0.68 bits per rotation versus 0.15 for the stabilizer extent. The Gaussian points are a subset of the Clifford points, so under the per-gate fidelity law Gaussian rounding cannot improve on Clifford rounding.
  - *`q = 4` grid:* half the gates are T-like. The rounding law is verified exactly, and keeping all T-like gates costs 0.228 bits each (about `0.11·M`).
  - *Cost table* extended with the `q = 4` and near-Gaussian columns.
  - *Noise:* honest operation needs a per-rotation error of about `1/M`, i.e. error correction.
- **Reproducibility:** the `w2a` and `attacks` sections now draw from their own seeded random streams, so the default run reproduces them too. The full default run, `--only legacy --slow` and the notebook's heavy cells were all re-run in this revision. Every previously published number reproduced: the chain ratios, spectrum gaps, compile costs, the XHOG and transvection tables, the legacy values including the exact `n = 8` closures (Family B: 65535; Hubbard: 4658), and the w2a section.
- **Literature added:** Ref. 102 (Gray–Kourtis).
- **Code (123 tests, all passing):** `GAUSSIAN_STEP` and step-parametrised rounding, `gaussian_two_term_cost_bits`, `circuit_tensor_network` and `tensor_network_search` (optional dependency `cotengra`).

**Key changes from v5.1 (the v5.2 revision, 2026-12-02):**
- **Classical attack study (O6 started, §7.2):**
  - Attack families: near-Clifford simulation, costed with the stabilizer extent of BBCCGH; Pauli-path truncation by sine degree; gate omission and patching; low-degree spoofers; near-Gaussian simulators; tensor networks.
  - Decay laws: fidelity laws for each family, validated against statevector emulations at `n = 6–14` (mean deviation 3.4%).
  - **Proposition FS (proved):** samplers with fixed low-degree Fourier support have XHOG advantage `≤ |𝒮|/√(2ⁿ+1)`, via the stabilizer 2-design.
  - Cost table to `n = 100`: every structured attack costs `2^{Θ(M)}`, and exact simulation is the best known attack from `n ≈ 9` on.
  - Concrete sizes: `n ≈ 60–80`, together with the practicality caveat (about `10⁷` CNOTs per layer at `n = 60`) and the new open item O9.
- **Internal audit of Theorems C1, C2 and W2A (§11.3):**
  - Every step was re-derived, and the cited statements were checked against the source papers.
  - Finding: the explicit Construction C2 displayed in v5.0–5.1, a native next-bit puzzle, is not the puzzle KT Theorems 5.1/5.2 prove secure.
  - Fix: C2 is restated with KT's size-mixture, mode-bit distribution. The native variant now needs the new Conjecture NAH. Theorem C2's statement is unchanged.
  - Minor items are recorded: the precision of continuous angles, the asymptotic quantifiers, and the real-RAM model of W2A.
  - An independent external check is still required.
- **Literature added:** Refs. 97–101.
- **Code (120 tests, all passing):**
  - New module `crypto/attacks.py`.
  - `kt_theorem51_sample`, with corrected `NextBitPuzzle` docstrings.
  - An `attacks` section in `reproduce_v5_numerics.py`. The notebook is regenerated.

**Key changes from v5.0 (the v5.1 revision, 2026-12-02):**
- **Open item O2 closed** (§7.2): a worst-to-average-case reduction for continuous-angle `𝒞_B`.
  - **Theorem W2A.** Computing `p_C(0ⁿ)` exactly on a `3/4 + 1/poly` fraction of `𝒞_B` is `#P`-hard (real-arithmetic model of BFNV/Movassagh).
  - **Corollary W2A-R.** The same holds for additive error `2^{−O(M log M)}` on a `1 − O(1/M)` fraction, in the bit model, under BPP reductions.
  - **Ingredients:**
    - each gate is the Cayley transform `(I − iuh)(I + iuh)^{−1}`, with `u = tan(θ/2)` Cauchy-distributed (Lemma W1);
    - the worst case is embedded through the certified compiler, using exact stabilizer-preparation circuits (Lemma W2);
    - the rational path has degree `4M` (Lemma W3);
    - closeness is closed-form, via the Chyzak–Nielsen Cauchy KL divergence (Lemma W4);
    - decoding is Berlekamp–Welch, and extrapolation uses Chebyshev's extremal bound instead of Paturi's lemma.
- **Positioning updated** (§1, §4.2, §4.4, §6.2–6.3, §8.2 Work 19, §8.3–8.4, §9, §11 and the glossary). `𝒞_B` now has average-case near-exact hardness, as Fermion Sampling and Mathur–Kerenidis do; their robustness is better in `n`, since here `M = Θ(n⁴L)`.
- **Literature added** (Refs. 91–96): Bouland–Fefferman–Landau–Liu; Kondo–Mori–Movassagh; Krovi; Chyzak–Nielsen; Montanaro and Ehrenfeucht–Karpinski; Rivlin and Welch–Berlekamp. Ref. 88 now cites Movassagh's *Nat. Phys.* 2023 version.
- **Code (105 → 114 tests, all passing):**
  - `core/stabilizer.py` adds:
    - exact stabilizer-preparation circuits;
    - a Clifford+T gate simulator and inverse;
    - the gate → Pauli-rotation table;
    - an exact 7-T CCZ;
    - IQP-form cubic test circuits.
  - `RandomKLocalFermionHamiltonian.compile_gates` is new.
  - New module `crypto/worst_to_average.py`:
    - Cayley maps, Cauchy KL/TV, and float and exact-rational paths;
    - exact Berlekamp–Welch over ℚ and `F_p`;
    - the reduction parameters and `embed_worst_case`;
    - end-to-end exact recovery through a corrupted oracle.
  - `reproduce_v5_numerics.py` has a new `w2a` section, included in the default run. The notebook is regenerated.

**Key changes from v4.4 (the v5.0 revision, 2026-12-01):**
- **Crypto layer repaired** (§1 Version 5.0 correction, §4.2–4.4, §7.1–7.3, §7.5, §7.7):
  - The gauge floor is repositioned as a necessary-condition filter. The v4.1 "complete reduction" is withdrawn: it used an upper bound on known simulators as a lower bound on all attacks, and its "classical" simulator ran the quantum circuit.
  - "Gauge-robustness" is withdrawn as a security property (Proposition R: automatic for every primitive secure against efficient adversaries).
  - The single-output one-way puzzle is withdrawn (correctness fails at ≈ `2/2ⁿ`; trivial identity key; empirical-TV check is meaningless) and replaced by Construction C1 (k-circuit XHOG; correctness **proved**, classical security ⇐ XQUATH) and Construction C2 (Khurana–Tomer next-bit puzzle; quantum security ⇐ Conjecture AH + `P^#P ⊄ (io)BQP/qpoly`).
  - New proved results: Proposition AC (exact anticoncentration via the stabilizer twirl), Proposition U (constructive certificate ⇒ certified poly-depth universality ⇒ worst-case `#P`-hardness), Theorem D1′ (collision identity).
- **Corrections:**
  - Lemma D3 needs `q ≥ 4` (the 3-bit grid is all-Clifford, so classically simulable; verified `M₂ = 0`); Theorem D2 needs non-Clifford angles.
  - Theorem D1's scope is the unit-phase ensemble only.
  - D4′ is downgraded (Lemma C unproven); Lemma P is restated as a singular-value bound.
  - "No formally open problems remain" is withdrawn; open items O1–O8 are listed in §11.1.
  - PRU is downgraded to Conjecture PRU; PRUs from OWFs are acknowledged. All security-parameter tables and the `Ω(2^{n/2})` bound are withdrawn.
  - The LWE "symmetry-respecting reduction" proposition and the oracle sketches are withdrawn in favour of MicroCrypt positioning.
  - The Hubbard charge-sector bound is now justified by Vandermonde's identity; v4.x's "largest block" argument was wrong (the number was right).
- **Literature added** (§8.2 Works 16–21; Refs. 74–90): Morimae–Shirakawa–Yamakawa; Chung–Goldin–Gray; Aaronson–Chen; Aaronson–Gunn; Gao et al.; Fermion Sampling (Oszmaniec et al.); Mathur–Kerenidis (2026); Aguilar–Cichy–Eisert–Bittel; Metger–Poremba–Sinha–Yuen; Ma–Huang; Schuster–Haferkamp–Huang; stabilizer 3-design references; Maurer; Aaronson (PostBQP); BFNV/Movassagh; Dehaene–De Moor; Jiang et al.; Havlíček et al.
- **Code (gauge_robust_crypto, 79 → 105 tests, all passing):**
  - Fixed the encodings: BK previously violated the CAR, and parity/ternary-tree were identical to JW.
  - Native per-encoding gauge-invariance checks.
  - Signed Hermitian Majorana generators.
  - New modules: fast Pauli kernels, exact stabilizer sampler, certified-universality compiler, `crypto/puzzles.py`, `validation/anticoncentration.py`.
  - The legacy primitives now report honest diagnostics: no fabricated security bits, a real ideal world in the re-encoding game, and the PRU labelled conjectural.
  - The notebook is regenerated, with a sync script.

**Document Version history:** 5.4 (machine checks, 2026-12-03); 5.3 (O6 first full pass, 2026-12-02); 5.2 (attack study O6 started, internal audit, 2026-12-02); 5.1 (worst-to-average reduction, 2026-12-02); 5.0 (crypto layer repaired, 2026-12-01); 4.4 (Conjecture D4 resolved as Theorem D4′ — downgraded in v5.0)

**Key changes from v4.3 (the v4.4 revision):**
- **Conjecture D4 upgraded to Theorem D4′** (§7.3): a polynomial lower bound on the one-layer Pauli-mixing chain gap — hence polynomial-depth `negl(n)`-approximate 2-designs and anticoncentration — for instances passing the extended certificate. Three components: **Lemma P** (proved completely, elementary): each chain move is an orthogonal projection, and a Kaczmarz-style telescoping + Cauchy–Schwarz argument gives `gap(ordered product) ≥ γ_avg/(8m)`; **anchor theorem** (cited): Haah–Liu–Tan (arXiv:2402.05239, CMP 2025) prove `Ω(1/t)` gap for the uniform-random-Pauli-rotation walk — the same chain with the fully-random move set; **Lemma C** (near-complete): Diaconis–Saloff-Coste comparison routes uniform-Pauli moves through our fixed `Θ(n⁴)` generators with single-detour reroutes, whose universal availability ("detourability") reduces to a poly-time linear-algebra check.
- **Detourability added to the certificate** (`certify_mixing_preconditions`, implemented + tested): for every generator `g`, `span{h : ⟨g,h⟩=1} = F₂^{2n}` ⟹ *no state anywhere* lacks a detour helper. Empirically full-rank for all 126 generators at `n=8`, every seed; provably fails at `n ≤ 6` (too few generators — where the gap is instead computed exactly); holds w.h.p. asymptotically by the §7.4.2-style union bound. Crypto sizes are deep in the valid regime.
- Numerically verified: Lemma P's bound holds at `n=5` (measured product gap `0.471` ≥ bound `2.1×10⁻⁴`); the averaged-chain gap measured (`0.0255` at `n=5`).
- **Honest residuals, explicitly listed** (§7.3): Lemma C's final congestion audit and the off-diagonal-sector write-up duplication — identified arguments awaiting careful prose, plus external verification. **The program now has no formally open problems**, only write-up and verification work.
- Tests 78 → 79 (mixing-preconditions test), all passing. Header status and §11.1 assessment updated accordingly. Added Ref. for Haah–Liu–Tan.

**Key changes from v4.2 (the v4.3 revision):**
- **§7.3 rebuilt around proved theorems instead of literature analogies.** Theorem D1 (proved): the second-moment operator of Family B's key-derived circuit ensemble reduces *exactly* to a Markov chain on the `4ⁿ−1` nontrivial Paulis ("Pauli-mixing chain"); 2-design formation ⟺ chain mixing. Theorem D2 (proved): every DLA-certified instance's ensemble converges weakly to Haar (Itô–Kawada), hence forms `ε`-approximate `t`-designs at finite depth, unconditionally. Lemma D3 (proved): `≥3`-bit angle discretization leaves the second-moment operator *exactly* unchanged — the discretization challenge is closed with zero loss, not approximation. Conjecture D4 (the program's single remaining open item): a uniform-in-`n` polynomial depth bound; stated with proof route and supporting numerics.
- **Exact quantitative diagnostics measured:** one-layer chain spectral gaps (`0` exactly at the confined sizes `n=3,4` — independently confirming the DLA classification; `0.471` at `n=5`; `0.987` at `n=6`, trending to 1 as the moves-per-layer argument predicts); collision probability `E[Z]` within `7%`/`1%` of the exact Haar value at depth 1/2 for both the unit-phase and Gaussian-coupling ensembles; output magic `M₂` matching the Haar-typical `log₂((2ⁿ+3)/4)` to `±0.03` at `n=5,6,7,8`.
- **Spreading lemma proved with exact constants** (§7.4.2): direct triple-triple bracket edges cover every distinct-mode vertex pair with probability `1−(15/16)^{C(n−2,2)}` (events mutually independent across helper pairs), numerically corroborated (`33%`/`64%` observed vs `32.1%`/`62.1%` predicted at `n=6`/`8`). With this, **the generic full-`su(2ⁿ)` statement is now a theorem** for all `n ≥ 5`, not a certified-only claim; the certificate implementation was upgraded to harvest these generator-generator edges (bucketed, near-linear).
- **Exact `n=8` Fermi-Hubbard DLA computed: `4658`** (was: lower bound `≥4257`), via a new charge-sector-decomposed closure (`compute_dla_dimension_charge_sector`, validated against `24`/`343`; `>100×` speedup, 175 s at `n=8`). Ratio to the proved bound rises `0.686 → 0.860 → 0.951`: strongest evidence yet that Family A's DLA is `(1−o(1))×` an exponential bound.
- **Proposition (proved, §7.1): `dim(𝔤)` is invariant under arbitrary — not only Clifford — re-encodings** (unitary conjugation is a Lie-algebra automorphism; verified numerically: `24 → 24` under a random dense non-Clifford `V`, while `M₂` changed `0 → 2.17`). The non-Clifford open problem is correspondingly sharpened to the `M₂` half only.
- **§7.5 separation formalized:** precise no-symmetry-respecting-reduction proposition (representation-theoretic); both oracle constructions concretely specified with their verification obligations scoped (adaptive-query arguments left as future work).
- §11.2 computation inventory updated; tests 77 → 78 (sector-DLA cross-validation added), all passing.

**Key changes from v4.1 (the v4.2 revision):**
- **Resolved the mixed-degree full-`su(2ⁿ)` question in certified form** (§7.4.2): (a) proved **Lemma A** — any bracket-closed set of Majorana monomials containing all `2n` singles and one triple is the full `su(2ⁿ)` — by an explicit grow/shrink degree induction, verified independently at `n=5,6`; (b) established that a flavor-independent blanket theorem is **impossible** (explicit counterexample: the all-same-flavor assignment is exponentially confined, verified `dim=30` vs `1023` at `n=5`); (c) therefore adopted **certified key generation**: a poly-time, sound per-instance certificate (targeted bracket harvest of the `2n` singles + degree-truncated-closure fallback) implemented as `RandomKLocalFermionHamiltonian.certify_full_dla` / `generate_certified`, with 5 new regression tests (76 total, all passing) — every accepted key carries an unconditional proof of full DLA; (d) proved the first-single and group-level keygen-efficiency lemmas (`e^{−Ω(n)}` and `2^{−Ω(n³)}` failure respectively); the spreading-connectivity lemma is at detailed-argument level with routine bookkeeping remaining, and now affects only keygen's expected resample count, not any security claim
- Added **Contribution 7 (DLA-certified key generation)** to the contributions list — expressivity machine-checked at keygen rather than assumed
- Updated the status table (§11.1) accordingly: the "mixed-degree fails at larger `n`" deployment risk is eliminated (certified keys); residual risk is keygen efficiency only (low/low)
- Empirical: 12/12 random instances (`n=5,6`, six seeds each) certify — 10 by fast harvest, 2 by the fallback in `<0.1` s

**Consistency pass (v4.2, post-Kaggle-run):**
- Promoted DLA-certified key generation to a full contribution: added **Contribution 7** (§7.7) with TOC entry, abstract mention, and §8.4 novelty-verdict item (7); the exec-summary count is now 7 contributions consistently throughout
- Corrected an `n=4` reproducibility discrepancy the Kaggle run surfaced: the §7.4.2 table previously quoted a single value (`15`) for the mixed-degree `n=4` DLA, but that size is below the certification threshold and its dimension is *instance-dependent* (observed `8`–`24` across 20 seeds; the notebook default prints `8`). The table now states this honestly, and a new regression test (`TestDLACertificate::test_certificate_soundness_declines_submaximal_n4`) confirms the certificate soundly declines all 20 sub-maximal `n=4` instances — turning the discrepancy into a soundness check. Test count 76 → 77
- Clarified the `quantum_security_applicable` flag's docstring (`crypto/primitives.py`) to mean "meets the DLA precondition for quantum security," not "quantum security proven" (which remains contingent on the §11.1 anticoncentration item)
- No technical claim changed; this pass only reconciles cross-references, counts, and one non-reproducible quoted number for submission readiness. Tests 77/77 passing; notebook regenerated and verified

**Key changes from v4.0 (the v4.1 revision):**
- Wrote a **complete, explicit reduction proof** for the classical-adversary half of Contribution 2 (§7.2): given a PPT adversary breaking the one-way puzzle, constructs a PPT classical simulator violating the gauge floor (Proposition 1) — previously only sketched informally. Holds for either circuit family, under the stated Average-Case Gauge-Robust Hardness Assumption.
- **Narrowed (not yet closed) the anticoncentration/2-design open item** (§7.3, §11.1) — the single item that subsumed the quantum-adversary security proof, the PRU depth bound, and the worst-case-to-average-case reduction in v4.0 — via three independent, peer-reviewed literature results covering closely analogous ensembles: Dalzell-Harrow-Koh-La Placa (anticoncentration in `O(log n)` depth for all-to-all architectures), Haferkamp-Hunter-Jones (spectral gaps for all-to-all interactions), and Cotler-Hunter-Jones-Liu-Yoshida (design formation for Brownian SYK-type Hamiltonians at linear depth). None analyze Family B's *exact* static, Trotterized construction, so the item remains open, but the remaining task is now a well-scoped adaptation rather than an open-ended search.
- **Narrowed (not yet closed) the mixed-degree full-`su(2ⁿ)`-for-all-`n` open item** (§7.4.2) via a structural argument: permutation-symmetry of the (all-degree-3-and-4) generator set plus explicit bracket-degree arithmetic shows every Majorana degree is reachable and neither known DLA-confining mechanism (charge conservation, fermion parity) applies — modulo an explicit genericity argument for the per-monomial random flavor choice, and an exhaustive (not yet completed) degree-by-degree closure check.
- Updated the corresponding rows of the status table (§11.1) and added 3 new references (Refs. 64–66) to reflect the above; renumbered subsequent references accordingly.
- No change to the one-way-puzzle pivot itself, the physics (Lemma 1, Proposition 1, §7.4's symmetry classification), or the sparse Lie-closure algorithm (§7.6) — all as established in v4.0/v3.0.

**Key changes from v3.0 (carried forward from the v4.0 revision):**
- A literature review undertaken specifically to close Contribution 2's classical-vs-quantum reduction gap found that Kretschmer-Qian-Tal (STOC 2025) — v3.0's "primary framework reference" for the QC-OWF construction — proves its results by oracle relativization only, with no concrete circuit family and no reusable reduction technique for a construction like ours (§1)
- Re-grounded the one-wayness claim (Contribution 2) in Khurana & Tomer's **one-way puzzle** definition and their concrete, unrelativized `P^#P ⊄ (io)BQP/qpoly` reduction (arXiv:2409.15248, STOC 2025) — the same paper v3.0 already cited, but for a different purpose (§4.2, §8.2 Work 6)
- This pivot **subsumes three previously separate open items** (the one-wayness reduction gap, the PRU 2-design depth bound, and the worst-case-to-average-case reduction) into a single unified open question: whether our circuit family's output-probability-approximation problem satisfies the anticoncentration property Khurana-Tomer's reduction requires (§11.1)
- The one-way-puzzle formulation also removes an awkward artifact of the earlier QC-OWF security game: "preimage uniqueness" no longer needs an ad hoc patch, since "find any valid key" is native to the primitive's definition (§7.2)
- Added two corroborating/alternative literature routes, not adopted as primary: Fefferman-Ghosh-Sinha-Yuen's one-way-state-generator-from-no-learning-conjecture construction (arXiv:2504.15343), and Hiroka-Hsieh-Morimae's proof that one-way puzzles exist iff proper quantum distribution learning is hard on average (arXiv:2507.01292) — both are recorded as fallback routes if the Khurana-Tomer anticoncentration verification does not go through (§8.2 Works 14–15)
- Kretschmer-Qian-Tal's QC-OWF is retained throughout as related work: a strictly stronger primitive whose existence-without-classical-OWFs result remains valuable context, but which is no longer the paper's load-bearing framework
- Updated abstract, core thesis, security game, literature comparison table, glossary, and references throughout to reflect the above; no changes to the physics (Lemma 1, Proposition 1, the symmetry classification of §7.4, or the sparse Lie-closure algorithm of §7.6), which remains exactly as verified in v3.0
**Open items (v5.5):** O1 and O3–O9 (§11.1). Every number in this document is reproducible with `gauge_robust_crypto/scripts/reproduce_v5_numerics.py`.
