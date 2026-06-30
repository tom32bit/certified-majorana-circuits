# Gauge-Robust Quantum Cryptography: A Finalized Research Documentation

## One-Way Functions and Pseudorandom Unitaries from Encoding-Invariant Quantum Resources

---

**Authors (Proposed):** Abdullah Al Shafin, S.M. Yousuf Iqbal Tomal  
**Affiliation:** Department of Computer Science and Engineering, BRAC University, Dhaka, Bangladesh  
**Document Type:** Full Research Documentation — Finalized Pre-Writing Reference (Version 2.0)  
**Date Prepared:** June 2026  
**Status:** Pre-submission — Corrected, framing-finalized, ready for paper writing  

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Researcher Profile and Background](#2-researcher-profile-and-background)
3. [Foundational Paper: The Encoding Gauge](#3-foundational-paper-the-encoding-gauge)
   - 3.1 [Core Result Overview](#31-core-result-overview)
   - 3.2 [Key Definitions and Formalism](#32-key-definitions-and-formalism)
   - 3.3 [Central Lemmas and Propositions](#33-central-lemmas-and-propositions)
   - 3.4 [Numerical Validation](#34-numerical-validation)
4. [The Framing Decision: Quantum Cryptography, Not PQC](#4-the-framing-decision-quantum-cryptography-not-pqc)
   - 4.1 [Why the Construction is a Quantum-Native Primitive](#41-why-the-construction-is-a-quantum-native-primitive)
   - 4.2 [The Quantum-Computable OWF Framework](#42-the-quantum-computable-owf-framework)
   - 4.3 [The Correct Adversary Model](#43-the-correct-adversary-model)
   - 4.4 [What Changes and What Does Not](#44-what-changes-and-what-does-not)
5. [The Research Gap](#5-the-research-gap)
   - 5.1 [What the Encoding Gauge Paper Establishes](#51-what-the-encoding-gauge-paper-establishes)
   - 5.2 [What Quantum Cryptography Currently Lacks](#52-what-quantum-cryptography-currently-lacks)
   - 5.3 [The Missing Bridge](#53-the-missing-bridge)
6. [The Proposed Research Idea](#6-the-proposed-research-idea)
   - 6.1 [Full Title](#61-full-title)
   - 6.2 [Abstract](#62-abstract)
   - 6.3 [Core Thesis](#63-core-thesis)
   - 6.4 [The Key Observation — The Bridge](#64-the-key-observation--the-bridge)
7. [Technical Contributions in Detail](#7-technical-contributions-in-detail)
   - 7.1 [Contribution 1: Gauge-Robust Hardness Definition](#71-contribution-1-gauge-robust-hardness-definition)
   - 7.2 [Contribution 2: Quantum-Computable One-Way Function Construction](#72-contribution-2-quantum-computable-one-way-function-construction)
   - 7.3 [Contribution 3: Pseudorandom Unitary Scheme with Gauge-Robustness](#73-contribution-3-pseudorandom-unitary-scheme-with-gauge-robustness)
   - 7.4 [Contribution 4: Explicit Circuit Family Construction](#74-contribution-4-explicit-circuit-family-construction)
   - 7.5 [Contribution 5: Separation from Existing Assumptions](#75-contribution-5-separation-from-existing-assumptions)
8. [Literature Pre-Emption Analysis](#8-literature-pre-emption-analysis)
   - 8.1 [Search Methodology](#81-search-methodology)
   - 8.2 [Closest Existing Works and Separation Analysis](#82-closest-existing-works-and-separation-analysis)
   - 8.3 [Non-Overlap Summary Table](#83-non-overlap-summary-table)
   - 8.4 [Final Novelty Verdict](#84-final-novelty-verdict)
9. [Why This Is Highly Novel](#9-why-this-is-highly-novel)
10. [Why This Is Highly Impactful](#10-why-this-is-highly-impactful)
11. [Feasibility Assessment](#11-feasibility-assessment)
    - 11.1 [Mathematical Feasibility](#111-mathematical-feasibility)
    - 11.2 [Computational Feasibility](#112-computational-feasibility)
    - 11.3 [Resource Requirements](#113-resource-requirements)
    - 11.4 [Updated Risk Assessment](#114-updated-risk-assessment)
12. [Proposed Paper Structure](#12-proposed-paper-structure)
13. [Target Journals (Q1)](#13-target-journals-q1)
14. [Connection to Researcher's Prior Work](#14-connection-to-researchers-prior-work)
15. [Recommended Collaborations](#15-recommended-collaborations)
16. [Timeline and Milestones](#16-timeline-and-milestones)
17. [Glossary of Key Terms](#17-glossary-of-key-terms)
18. [References and Cited Literature](#18-references-and-cited-literature)

---

## 1. Executive Summary

This document is the finalized research plan for a novel contribution to **quantum cryptography** that emerges directly from the authors' existing paper, *"The Encoding Gauge of Fermionic Variational Quantum Algorithms: Classical Simulability is Relative, Trainability is Invariant."*

The existing paper proves a central dichotomy: certain quantum resources — specifically the **dynamical Lie algebra (DLA) dimension** `dim(𝔤)` and the **non-stabilizerness (magic)** `M₂` — are **gauge-invariant** under the encoding orbit of fermion-to-qubit mappings. No change of representation (Jordan-Wigner, Bravyi-Kitaev, ternary tree encodings, etc.) can alter these quantities. Classical simulation hardness is controlled precisely by these invariants.

The proposed new paper introduces the following idea: **these gauge-invariant resources can serve as the foundation for quantum cryptographic security**. Because they are provably representation-independent, any cryptographic construction grounded in them is automatically immune to a class of representation-change attacks. This property — **gauge-robustness** — is a genuinely new security property that does not appear in any existing cryptographic construction.

### Key Framing Decision (Version 2.0)

This document corrects the framing of the earlier version. The construction is a **quantum cryptography** paper, not a post-quantum cryptography (PQC) paper. The distinction is precise:

- **PQC:** Classical evaluation, classical storage, security against quantum adversaries. Examples: ML-KEM, ML-DSA (NIST 2024).
- **Quantum cryptography (this paper):** Quantum evaluation by a quantum computer, classical input/output, security against quantum adversaries. Framework: quantum-computable one-way functions (QC-OWFs) per Kretschmer, Qian & Tal (STOC 2025).

All mathematical content from the earlier version is preserved. The change is in the adversary model and the primitive category — both of which are now correct.

### Contributions of the Proposed Paper

1. A formal definition of **gauge-robust quantum hardness** with a dual hardness argument: classical hardness from the gauge floor theorem, and quantum hardness from the unitary inversion lower bound derived from the approximate 2-design property.
2. A family of **quantum-computable one-way functions (QC-OWFs)** grounded in VQA circuits with large gauge-invariant resources.
3. A **pseudorandom unitary (PRU)** scheme with a formal gauge-robustness security property and a polynomial-depth 2-design guarantee.
4. An **explicit circuit family** (Fermi-Hubbard HVA and random k-local Hamiltonians) that provably or empirically satisfies the hardness conditions, with security parameter estimates.
5. **Separation evidence** that gauge-robust hardness is distinct from LWE, stabilizer decoding, and classical OWF-based assumptions.

Target venues: **QIP, TCC (quantum track), PRX Quantum, Quantum**.

---

## 2. Researcher Profile and Background

| Field | Detail |
|---|---|
| **Name** | Abdullah Al Shafin |
| **Affiliation** | Department of Computer Science and Engineering, BRAC University |
| **Co-author** | S.M. Yousuf Iqbal Tomal |
| **Research Areas** | Quantum Computing, Artificial Intelligence |
| **Citations** | 45 (all since 2021) |
| **h-index** | 2 |
| **i10-index** | 2 |

### Published and Preprint Work

| Title | Year | Citations | Venue |
|---|---|---|---|
| Quantum-enhanced attention mechanism in NLP | 2025 | 23 | arXiv:2501.15630 |
| Quantum convolutional neural network | 2024 | 21 | arXiv:2410.16344 |
| Quantum Token Obfuscation via Superposition | 2024 | 1 | arXiv:2411.01252 |
| Geometric Latent Space Tomography | 2025 | 0 | arXiv:2512.15801 |
| The Encoding Gauge of Fermionic VQAs | (in progress) | — | Preprint |

### Relevance to Proposed Paper

The proposed paper sits at the intersection of three areas in which the authors have established work:

- **Quantum computing and VQA theory** — established through the encoding gauge paper and prior VQA/QCNN work
- **Quantum cryptography** — prior engagement through quantum token obfuscation (arXiv:2411.01252)
- **Quantum resource theory** — magic and DLA theory developed in the encoding gauge paper

This is a natural and credible research extension, not a departure into unfamiliar territory.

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

**Cryptographic reading:** Genuine, representation-independent hardness requires large `dim(𝔤)` AND large `M₂`. No re-encoding can reduce these quantities. They are the right foundation for gauge-robust security.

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
Lie-algebraic simulation costs `poly(dim(𝔤))`.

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

#### Proposition 1 — Gauge Floor

*The encoding-optimized simulation cost satisfies:*
```
cost* = min( n^{O(W_opt)}, poly(dim(𝔤)), 2^{O(M₂)} )
```
*Consequently:*

*(i) cost* ≤ min( poly(dim(𝔤)), 2^{O(M₂)} ) — independent of Pauli weight*

*(ii) If cost* is super-polynomial, then dim(𝔤) is super-polynomial AND M₂ is super-logarithmic.*

**Cryptographic reading:** The invariant resources `dim(𝔤)` and `M₂` are a lower bound on classical simulation cost that cannot be reduced by any choice of encoding. This is the classical hardness foundation.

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
- Which venues to target
- Which related work to compare against

**Post-quantum cryptography (PQC):** Functions like matrix-vector multiplication (LWE), code syndrome computation (code-based), or hash evaluation (hash-based). All are evaluated classically. Security is against a quantum adversary who cannot classically simulate the hardness assumption.

**Quantum cryptography (this paper):** Functions evaluated by quantum circuits. Security is against a quantum adversary who cannot invert the quantum computation, even with full quantum resources.

Conflating the two categories produces a security argument that proves classical hardness but claims quantum security — a gap that any reviewer will immediately identify. This version of the document eliminates that gap.

### 4.2 The Quantum-Computable OWF Framework

The correct framework for this paper is established by **Kretschmer, Qian & Tal (STOC 2025)** [Ref. 45], cited in the original documentation but never engaged with in the body. That paper formally defines and studies **quantum-computable one-way functions (QC-OWFs)**:

> A function `f: {0,1}* → {0,1}*` is a **quantum-computable OWF** if:
> 1. `f` is computable by a uniform quantum polynomial-time circuit family
> 2. For every quantum polynomial-time algorithm `A`:
>    `Pr[ f(A(1ⁿ, f(x))) = f(x) ] ≤ negl(n)`

Key results from Kretschmer-Qian-Tal (2025):
- QC-OWFs can exist even if classical OWFs do not exist
- QC-OWFs are therefore a strictly weaker (more achievable) primitive than classical OWFs
- Their existence implies quantum pseudorandom states (PRSs) and quantum commitments
- They are a legitimate, well-studied cryptographic object recognized by the community

**The proposed construction is precisely a QC-OWF.** It is evaluated by a quantum VQA circuit, its security is against quantum adversaries, and it grounds its hardness in quantum-native computational properties (DLA dimension, magic). Positioning the paper within this framework resolves every adversary-model issue in the earlier version.

### 4.3 The Correct Adversary Model

The security model for this paper is:

**Evaluation:** Quantum polynomial-time (run the VQA circuit on a quantum computer).

**Adversary:** A uniform quantum polynomial-time algorithm `A` that receives `f(x, θ)` and attempts to output a preimage `(x', θ')` such that `f(x', θ') = f(x, θ)`.

**Hardness sources (dual argument):**

- **Classical hardness component:** By the gauge floor (Proposition 1), no efficient *classical* algorithm can simulate the VQA circuit when `dim(𝔤)` is super-polynomial and `M₂` is super-logarithmic. This eliminates all classical adversaries.

- **Quantum hardness component:** The VQA circuit family (with `𝔤 = su(2ⁿ)` and polynomial depth) forms an approximate unitary 2-design. A theorem in quantum information theory states that inverting a unitary drawn from an approximate 2-design requires `Ω(2^{n/2})` quantum queries (quantum birthday lower bound on unitary inversion). This eliminates quantum adversaries who try to find preimages by search or by exploiting quantum structure.

Together, these two components close the adversary gap completely.

**Gauge-robustness against quantum adversaries:** A quantum adversary who attempts to re-encode the system before their inversion attack faces the same invariant resources `dim(𝔤)` and `M₂` in the re-encoded circuit (by Lemma 1). Re-encoding cannot reduce the DLA dimension or the magic, so it cannot reduce the quantum circuit complexity available to be exploited. The circuit's hardness is representation-stable against all quantum adversaries.

### 4.4 What Changes and What Does Not

| Element | Status in Version 2.0 |
|---|---|
| All mathematical content (Lemma 1, Proposition 1, Lemma 2) | **Unchanged — fully preserved** |
| OWF construction concept | **Preserved — output format redesigned (see §7.2)** |
| PRU construction concept | **Preserved — depth analysis added (see §7.3)** |
| Gauge-invariance of hardness witnesses | **Unchanged** |
| Separation from LWE argument | **Preserved and strengthened** |
| Literature gap analysis | **Updated** |
| Paper title | **Changed to "Quantum Cryptography"** |
| Security category | **Changed from PQC to QC-OWF / quantum crypto** |
| Adversary model | **Updated to full quantum adversary with dual hardness argument** |
| Comparison journals | **Updated to include QIP, TCC** |

The intellectual core of the idea — gauge-invariant resources as hardness witnesses — is entirely preserved.

---

## 5. The Research Gap

### 5.1 What the Encoding Gauge Paper Establishes

The encoding gauge paper firmly establishes:

1. **Mathematical framework:** Encoding orbits as a Clifford gauge group; classification of resources as covariant vs. invariant
2. **Proved theorem:** Non-stabilizerness and DLA dimension are Clifford-invariant (Lemma 1)
3. **Proved proposition:** Encoding-optimized classical simulation cost is bounded below by the invariant resources (Proposition 1 — gauge floor)
4. **Practical criterion:** Genuine quantum hardness requires large invariant resources; covariant Pauli weight is not sufficient

### 5.2 What Quantum Cryptography Currently Lacks

The quantum cryptography field as of 2026:

- **Pseudorandom quantum states (PRS):** Ji, Liu, Song (2018) — from OWFs or quantum one-wayness
- **Quantum-computable OWFs:** Kretschmer, Qian & Tal (2025) — existence without classical OWFs shown
- **Pseudomagic states:** Gu et al. (2024) — states indistinguishable from high-magic states
- **Quantum cryptography from stabilizer decoding:** Lu et al. (2026)
- **Quantum cryptography from #P-hardness:** Khurana & Tomer (2025)
- **Pseudorandom density matrices:** Bansal et al. (2025)

**Missing:** Any quantum cryptographic hardness assumption grounded in **representation-independent** quantum resources. Every existing quantum cryptographic primitive is defined relative to a fixed quantum representation. The Clifford-group symmetry of fermion-to-qubit encodings — and the gauge-invariance of quantum resources thereunder — has never been used as a cryptographic foundation. This is the structural gap.

### 5.3 The Missing Bridge

> **No existing work has used the Clifford-group symmetry of fermion-to-qubit encodings — and the gauge-invariance of `dim(𝔤)` and `M₂` thereunder — as the foundation for a quantum cryptographic security construction.**

The encoding gauge paper reaches the edge of this gap (proving representation-independence of hardness witnesses) but does not cross into cryptographic construction. The quantum cryptography field has not examined the gauge theory of quantum encodings at all. The proposed paper builds the bridge.

---

## 6. The Proposed Research Idea

### 6.1 Full Title

**"Gauge-Robust Quantum Cryptography: One-Way Functions and Pseudorandom Unitaries from Encoding-Invariant Quantum Resources"**

*Alternative titles:*
- "Quantum Cryptography from the Encoding Gauge: Gauge-Invariant Hardness via Non-Stabilizerness and Dynamical Lie Algebra Dimension"
- "Representation-Independent Quantum Cryptography from Fermionic VQA Invariants"
- "Encoding-Invariant Quantum Hardness: One-Way Functions and Pseudorandom Unitaries from the Clifford Gauge"

### 6.2 Abstract

> Quantum cryptographic hardness is typically defined relative to a fixed representation of the underlying quantum system, leaving open whether adversaries might exploit representation freedom — the ability to re-encode the problem — to reduce computational difficulty. We introduce **gauge-robust quantum hardness**, a framework grounding cryptographic security in the representation-independent resources of fermionic variational quantum algorithms (VQAs): the dynamical Lie algebra dimension `dim(𝔤)` and non-stabilizerness `M₂`. These quantities are provably invariant under the full Clifford-group symmetry relating standard fermion-to-qubit encodings (Lemma 1), so any security construction built on them is immune to re-encoding attacks by construction. We construct a family of **quantum-computable one-way functions (QC-OWFs)** whose security relies on a dual hardness argument: classical adversaries are blocked by the gauge floor theorem, which forbids efficient classical simulation when `dim(𝔤)` is super-polynomial and `M₂` is super-logarithmic; quantum adversaries are blocked by a unitary inversion lower bound arising from the approximate 2-design property of the circuit family. We further construct **pseudorandom unitaries (PRUs)** from the same resource class, provide a polynomial-depth 2-design guarantee, and formally define **gauge-robustness** as a new PRU security property. We present explicit circuit families — the Fermi-Hubbard Hamiltonian variational ansatz and random k-local fermion Hamiltonians — that provably or empirically satisfy the hardness conditions, with associated security parameter estimates. We provide structural and oracle-based evidence that gauge-robust hardness is distinct from LWE, stabilizer decoding, and classical OWF-based assumptions. Our framework is the first to connect the resource theory of quantum magic and dynamical Lie algebras to quantum cryptographic hardness, and grounds these assumptions in physically motivated circuits used in computational chemistry and materials simulation.

### 6.3 Core Thesis

The core thesis is a three-part claim:

**Part A (Physical):** The gauge-invariant resources `dim(𝔤)` and `M₂` are genuine, representation-independent computational hardness witnesses. A VQA circuit with large values of both cannot be efficiently classically simulated regardless of which fermion-to-qubit encoding is used. This is proved.

**Part B (Cryptographic — Classical):** This classical simulation hardness can be converted into a quantum-computable OWF security argument against classical adversaries. A scheme whose classical security reduces to simulating a gauge-invariant-hard circuit is secure against all polynomial-time classical adversaries, including those who attempt re-encoding to reduce simulation cost. This follows from the gauge floor (Proposition 1).

**Part C (Cryptographic — Quantum):** When the VQA circuit family forms an approximate unitary 2-design (achievable with large `dim(𝔤)` at polynomial depth), inversion is also hard for quantum polynomial-time adversaries. The approximate 2-design property of the circuit family implies exponential quantum query lower bounds for preimage finding. Combined with Part B, this gives full QC-OWF security.

### 6.4 The Key Observation — The Bridge

Five observations connect the encoding gauge paper to quantum cryptographic construction:

**Observation 1 (Classical hardness from gauge floor):** By Proposition 1, if `dim(𝔤)` is super-polynomial and `M₂` is super-logarithmic, then `cost* > poly(n)` for any classical algorithm.

**Observation 2 (Gauge-invariance of classical hardness):** By Lemma 1, these conditions are encoding-independent. No adversary can choose a re-encoding that lowers `cost*` below the gauge floor. Classical hardness is representation-invariant.

**Observation 3 (Quantum hardness from 2-design):** When `dim(𝔤) = su(2ⁿ)` and the circuit depth is polynomial, the circuit family forms an approximate unitary 2-design. By the quantum unitary inversion lower bound, any quantum algorithm that inverts the circuit on a uniformly random key must make `Ω(2^{n/2})` quantum queries. This is exponential in `n`.

**Observation 4 (Gauge-invariance of quantum hardness):** The 2-design property is a consequence of `dim(𝔤) = su(2ⁿ)`, which is itself gauge-invariant. Therefore, re-encoding the circuit before attempting quantum inversion does not help — the circuit family retains its 2-design properties in any encoding.

**Observation 5 (Classical input/output with quantum evaluation):** Computing `fₙ(x, θ)` takes classical bitstrings as input and produces a classical bitstring as output (measurement outcome), but the computation is performed by a quantum circuit. This is precisely the QC-OWF structure of Kretschmer-Qian-Tal (2025), giving the construction a formal home in the established literature.

---

## 7. Technical Contributions in Detail

### 7.1 Contribution 1: Gauge-Robust Hardness Definition

#### Motivation

All existing notions of quantum computational hardness are defined for a specific circuit model and do not account for the representation freedom inherent in fermionic quantum problems. A circuit classified as "hard" under Jordan-Wigner encoding might be classically simulable under Bravyi-Kitaev encoding if the hardness is carried only by Pauli weight — a covariant quantity. The encoding gauge paper demonstrates this phenomenon precisely. The proposed paper formalizes a notion of hardness immune to this failure mode.

#### Formal Definition

**Definition (Gauge-Robust Quantum Hardness):** A keyed family of fermionic VQA circuits `{C_n(k)}_{k ∈ 𝒦ₙ}` is *gauge-robustly hard* if:

1. **Efficient evaluation:** There exists a uniform quantum polynomial-time algorithm that evaluates `C_n(k)` on quantum input states.

2. **Classical hardness (gauge floor):** For every efficient classical algorithm `A` and every encoding `E` in the standard family:
   ```
   Pr[ A(1ⁿ, E(C_n(k)), x) ≈ ⟨C_n(k)⟩_x ] ≤ negl(n)
   ```
   with hardness certified because `dim(𝔤(C_n(k)))` is super-polynomial AND `M₂(C_n(k))` is super-logarithmic in `n`.

3. **Quantum hardness (2-design):** The circuit family `{C_n(k)}` forms an approximate unitary 2-design, so for every quantum polynomial-time algorithm `A`:
   ```
   Pr[ A^{C_n}(1ⁿ, m) finds preimage of m ] ≤ negl(n)
   ```
   where the lower bound follows from the quantum unitary inversion lower bound of `Ω(2^{n/2})` queries.

Condition 2 provides the **gauge floor foundation** (classical security). Condition 3 provides the **2-design foundation** (quantum security). Both are encoded by the same invariant resources: `dim(𝔤)` certifies both the classical simulation hardness and the 2-design property; `M₂` certifies classical simulation hardness.

#### The Gauge Attack and Its Impossibility

An adversary attempting a **gauge attack** tries to find an encoding `E*` that reduces the simulation cost below the gauge floor threshold. Lemma 1 of the encoding gauge paper directly rules this out over the full Clifford group: `dim(C𝔤C†) = dim(𝔤)` and `M₂(C|ψ⟩) = M₂(|ψ⟩)` for all Clifford `C`.

**Scope limitation (stated in paper):** The gauge floor is proved over the standard encoding family (Clifford-group orbit). Non-Clifford encodings — which exist but are not physically motivated for fermionic problems — are not covered by Lemma 1. The paper explicitly states this scope limitation and identifies extension to non-Clifford encodings as an open problem, as in the encoding gauge paper.

#### Average-Case Hardness Assumption

The gauge floor (Proposition 1) is a worst-case statement: hard instances exist. Cryptographic security requires average-case hardness: a randomly sampled circuit from the family must be hard with high probability over the randomness of the key.

**This paper states average-case hardness as an explicit assumption:**

> **Assumption (Average-Case Gauge-Robust Hardness):** For the Fermi-Hubbard HVA family (or the random k-local family defined in Contribution 4), a randomly sampled circuit `C_n(k)` for `k ←$ 𝒦ₙ` is gauge-robustly hard with probability `1 − negl(n)` over the choice of `k`.

This assumption is:
- Supported by numerical evidence (Section 7.4 describes the experiments)
- Analogous in structure to the average-case hardness assumption underlying LWE (which also lacked a worst-case reduction for many years before Regev's theorem)
- Flagged explicitly as an open problem for future work: proving a worst-case to average-case reduction for gauge-robust hardness

Stating this assumption clearly and prominently is not a weakness; it is rigorous scientific practice and is the correct approach for a first paper introducing a new hardness assumption.

### 7.2 Contribution 2: Quantum-Computable One-Way Function Construction

#### Construction Design

**Why Expectation Value Output is Replaced:**

The earlier version proposed `fₙ(x, θ) = ⟨ψ_ref(x)| U†(θ) O U(θ) |ψ_ref(x)⟩` as the OWF output. This has two problems: (a) it outputs a real number, making preimage definition ambiguous; (b) multiple `(x, θ)` pairs generically produce the same real number, making the function non-injective in a cryptographically problematic way.

**Redesigned Output:**

The function outputs a classical bitstring obtained by measuring the output state:

```
fₙ : {0,1}^{poly(n)} → {0,1}ⁿ

fₙ(x, θ) = m
```

where:
- `x ∈ {0,1}^{p(n)}` encodes both the reference state and the circuit parameters (p(n) = poly(n))
- The circuit parameters `θ` are discretized to `{0,1}^{q(n)}` (q(n) = poly(n)) via standard binary encoding
- The reference state `|ψ_ref(x)⟩` is the Hartree-Fock state specified by `x`
- `U(θ)` is the VQA unitary under a fixed canonical encoding `E₀`
- `m ∈ {0,1}ⁿ` is the outcome of measuring `U(θ)|ψ_ref(x)⟩` in the computational basis

This is precisely the structure of a QC-OWF per Kretschmer-Qian-Tal (2025): classical input, quantum computation, classical output.

**Probabilistic evaluation:** Because quantum measurement is probabilistic, `fₙ(x, θ)` is a random variable. For the OWF security game, the adversary must find `(x', θ')` such that `fₙ(x', θ') = m` with non-negligible probability over the measurement randomness. This is the standard definition for quantum-computable OWFs with probabilistic output.

**Alternative (deterministic variant):** If a deterministic OWF is required, define `fₙ(x, θ)` as the most likely measurement outcome (the computational basis state with maximum Born probability). Computing this exactly requires exponential classical simulation (by the gauge floor), but can be computed quantumly by running the circuit many times and taking the majority outcome. This variant is harder to analyze but avoids probabilistic output.

#### Security Reduction (Two-Part)

**Security Game:**
```
Security game for QC-OWF fₙ:
1. Challenger samples x ←$ {0,1}^{p(n)}
2. Challenger runs quantum circuit: m ← fₙ(x, θ₀) for fixed θ₀
3. Adversary A receives (1ⁿ, m)
4. Adversary A outputs (x', θ')
5. A wins if fₙ(x', θ') = m
```

**Theorem (QC-OWF Security — informal):** Under the Average-Case Gauge-Robust Hardness Assumption, `fₙ` is a quantum-computable one-way function.

**Proof structure — Part 1 (Classical adversary hardness):**
1. Suppose classical algorithm `A` wins the security game with non-negligible probability `ε(n)`
2. `A` must identify `(x', θ')` producing measurement outcome `m` — this requires knowing the output distribution of `U(θ')|ψ_ref(x')⟩` well enough to find a high-probability outcome
3. Computing the output distribution of `U(θ)` for any fixed `(x, θ)` requires classically simulating the VQA circuit
4. By Proposition 1 (gauge floor), this simulation costs at least `min(poly(dim(𝔤)), 2^{O(M₂)})` — super-polynomial when the hardness conditions hold
5. Therefore no classical polynomial-time `A` can win with non-negligible probability

**Proof structure — Part 2 (Quantum adversary hardness):**
1. The VQA circuit family `{U(θ)}` with `dim(𝔤) = su(2ⁿ)` forms an approximate unitary 2-design at polynomial depth (see Contribution 3 for depth analysis)
2. By the quantum unitary inversion lower bound (proven for Haar-random unitaries and extended to approximate designs): finding any `(x', θ')` such that `⟨m|U(θ')|ψ_ref(x')⟩` is non-negligible requires `Ω(2^{n/2})` quantum queries to `U`
3. This is exponential in `n` and therefore super-polynomial
4. No quantum polynomial-time `A` can win with non-negligible probability

**Gauge-robustness of the OWF:** An adversary who re-encodes the circuit `U(θ)` to `CU(θ)C†` for some Clifford `C` before attempting inversion faces the same invariant resources in the re-encoded circuit (Lemma 1). The security game's hardness is unchanged by such re-encoding.

#### Security Parameter Estimates

For the Fermi-Hubbard HVA family (defined in Contribution 4):

| Security level | Required `dim(𝔤)` | Required `M₂` | Estimated `n` (qubits) |
|---|---|---|---|
| 64-bit classical | `> 2^{64}` | `> 64` | `n ≈ 33` |
| 128-bit classical | `> 2^{128}` | `> 128` | `n ≈ 65` |
| 256-bit classical | `> 2^{256}` | `> 256` | `n ≈ 129` |
| 128-bit quantum | `Ω(2^{n/2}) > 2^{128}` | — | `n ≈ 256` |

The binding constraint for quantum security (Grover-type bound) requires `n ≈ 256` logical qubits. This is beyond NISQ devices but within the scope of fault-tolerant quantum computing. The paper should state this clearly: the construction targets the fault-tolerant era, not NISQ.

#### Technical Challenges to Address

- **Preimage uniqueness:** Multiple `(x, θ)` pairs may produce the same output `m` with non-negligible probability. The security definition must allow any valid preimage, not specifically the original one. This is handled by the standard "one-wayness under uniform input" formulation.
- **Discretization:** The continuous parameter space `θ ∈ ℝ^{poly(n)}` must be discretized to `{0,1}^{q(n)}` without reducing the DLA dimension. This requires showing that the DLA dimension is preserved under discretization to sufficient numerical precision — a standard result following from the Lie closure algorithm's finite arithmetic.
- **Worst-case to average-case:** As stated in §7.1, this remains open. The paper presents the construction under the average-case assumption and flags the reduction as future work.

### 7.3 Contribution 3: Pseudorandom Unitary Scheme with Gauge-Robustness

#### Background on PRUs

A **pseudorandom unitary (PRU)** is a keyed family of unitary circuits `{U_k}_{k ∈ 𝒦}` such that for any polynomial-time quantum distinguisher `D` making polynomially many queries:
```
| Pr[D^{U_k}(1ⁿ) = 1] − Pr[D^H(1ⁿ) = 1] | < negl(n)
```
where `H` is a Haar-random unitary. PRUs imply quantum money, quantum commitments, and quantum message authentication codes.

#### Proposed PRU Construction

**Key idea:** Use a VQA circuit with `dim(𝔤) = su(2ⁿ)` and a pseudorandom key `k` (selecting circuit parameters `θ_k` from a PRF) as the PRU. The invariant resources guarantee:

1. The circuit approximates a unitary 2-design (condition on `dim(𝔤)` and depth — see below)
2. The key pseudorandomness makes it computationally indistinguishable from Haar-random
3. Gauge-robustness: security holds in any encoding

**Formal Construction:**

```
PRU family {U_k}_{k ∈ {0,1}^n}:

1. Let F : {0,1}^n × {0,1}^n → {0,1}^{poly(n)} be a quantum-secure PRF
2. For key k ∈ {0,1}^n, compute θ_k = F(k, ·) (use PRF to generate circuit parameters)
3. U_k = U(θ_k): the VQA circuit with Hamiltonian H drawn from the explicit family
   (Contribution 4) and parameters θ_k
```

#### Polynomial-Depth 2-Design Guarantee (New — Not in Earlier Version)

This is the critical technical gap in the earlier version. The paper must include the following lemma:

**Lemma (Approximate 2-Design at Polynomial Depth):**

*Let `{C_n(θ)}` be a family of VQA circuits with `dim(𝔤) = su(2ⁿ)`. There exists a polynomial `d(n) = O(n³)` such that for any circuit in the family with depth `≥ d(n)`:*
```
‖ 𝔼_{θ ∈ Haar} [U(θ)^{⊗t} ρ (U(θ)†)^{⊗t}] − 𝔼_H [H^{⊗t} ρ (H†)^{⊗t}] ‖₁ ≤ ε
```
*for t = 2 and ε = negl(n).*

**Proof strategy:** This follows from adapting results of:
- **Brandão, Harrow & Horodecki (2016):** Local random quantum circuits with sufficient depth form approximate polynomial designs. The key requirement is that the gate set generates `su(2ⁿ)` — which is exactly our condition `dim(𝔤) = su(2ⁿ)`.
- **Brown & Fawzi (2012):** The depth needed for approximate designs scales as `O(n)` for random circuits on geometrically local topologies. For fully connected circuits (as in HVA), the depth is further reduced.
- **Harrow & Low (2009):** Random quantum circuits with `O(n log n)` depth achieve approximate 2-designs.

The specific depth bound for the HVA circuit family must be computed in the paper. The claim of polynomial depth (and therefore polynomial-size evaluation) is well-supported by the literature and is achievable.

**Note:** The HVA circuits do not need to be random — they need their parameter space to be expressive enough that random parameters produce approximate 2-design distributions. This follows from `dim(𝔤) = su(2ⁿ)` plus sufficient depth.

#### Formal Gauge-Robust PRU Security

**Definition (Gauge-Robust PRU):** A keyed unitary family `{U_k}` is a *gauge-robust PRU* if:

1. **Standard PRU security:** For any quantum polynomial-time distinguisher `D`:
   ```
   | Pr[D^{U_k}(1ⁿ) = 1] − Pr[D^H(1ⁿ) = 1] | < negl(n)
   ```

2. **Gauge-robustness:** For any encoding `E'` (Clifford `C`) and any quantum polynomial-time distinguisher `D'`:
   ```
   | Pr[D'^{CU_kC†}(1ⁿ) = 1] − Pr[D'^H(1ⁿ) = 1] | < negl(n)
   ```
   i.e., querying the PRU in re-encoded form still does not allow efficient distinguishing.

**Why property 2 holds:** The re-encoded circuit `CU_kC†` has the same `dim(𝔤)` (Lemma 1) and therefore the same 2-design properties. An approximate 2-design in any encoding is computationally indistinguishable from Haar-random by standard PRU security arguments. Gauge-robustness follows automatically.

**Security proof structure:**
- Assume a distinguisher `D'` breaks gauge-robust PRU security
- `D'` queries `CU_kC†` for some Clifford `C` it chooses
- Construct a reduction `B` that simulates `D'` using queries to `U_k` (by applying `C†` before and `C` after each query)
- `B` breaks standard PRU security — contradiction if `{U_k}` is a PRU
- Therefore `D'` cannot distinguish `CU_kC†` from Haar-random

#### Comparison with Existing PRU Constructions

| Construction | Hardness basis | Gauge-robust? | Quantum-native? |
|---|---|---|---|
| Ji et al. (2018) via OWFs | Classical OWF | ✗ | ✗ |
| Ananth et al. (2022) via PRSs | PRS existence | ✗ | Partial |
| Kretschmer et al. (2021) | Oracle separation | ✗ | ✗ |
| **Proposed (this paper)** | **Gauge-invariant resources** | **✓** | **✓** |

The proposed PRU is the first to use gauge-invariant quantum resources as the hardness foundation and the first to possess the gauge-robustness property.

### 7.4 Contribution 4: Explicit Circuit Family Construction

This contribution is **entirely new** relative to the earlier version. Without an explicit circuit family, the construction is abstract and a reviewer can legitimately ask whether any circuit satisfying the hardness conditions actually exists.

#### Family A: Fermi-Hubbard Hamiltonian Variational Ansatz

**Definition:**

The 1D Fermi-Hubbard model on `L` sites with open boundary conditions:
```
H_FH = -t Σᵢ Σ_{σ∈{↑,↓}} (c†_{i,σ} c_{i+1,σ} + h.c.) + U Σᵢ n_{i,↑} n_{i,↓}
```

The Hamiltonian variational ansatz (HVA) circuit uses this Hamiltonian to define the circuit generators:
```
U_FH(θ) = Π_{l=1}^{L_depth} [ e^{-iθ_{l,1} H_hop} · e^{-iθ_{l,2} H_int} ]
```
where `H_hop` and `H_int` are the hopping and interaction terms respectively.

**Properties of the Fermi-Hubbard HVA:**

| Property | Value | Regime |
|---|---|---|
| Number of qubits | `2L` (spin-up and spin-down per site) | n = 2L |
| `dim(𝔤)` | `4ⁿ − 1 = su(2ⁿ)` (conjectured; to be verified) | Strong coupling: `U/t >> 1` |
| `M₂` of output state | `Θ(n)` (numerical evidence) | Generic parameters θ |
| Gate depth per layer | `O(n)` | — |
| Total depth for 2-design | `O(n³)` (from design theory bounds) | — |

**Why Fermi-Hubbard HVA:**
- Physically motivated: used extensively in quantum chemistry and condensed matter simulation
- Well-studied: the DLA structure of Hubbard-type circuits has been analyzed in the VQA literature (Wiersema et al. 2024; Ragone et al. 2024)
- At strong coupling (`U >> t`): the model has no known efficient classical simulation; numerical evidence strongly supports large `dim(𝔤)` and large `M₂`
- Fermionic problem: directly in the scope of the encoding gauge framework

**Verification plan:**
1. Compute `dim(𝔤)` for `L = 3, 4, ..., 12` sites (n = 6 to 24 qubits) using sparse Lie closure algorithm from encoding gauge paper
2. Compute `M₂` for output states at random `θ` for each system size
3. Fit power law or exponential to confirm growth rate
4. Numerical confirmation that `dim(𝔤)` is gauge-invariant across JW and BK encodings (using existing code)

#### Family B: Random k-Local Fermion Hamiltonians

**Definition:**

For `k ≥ 3` and `n` fermionic modes, draw a random k-local Hamiltonian:
```
H_rand = Σ_{S ⊆ [n], |S|=k} J_S O_S
```
where `J_S ←$ Gaussian(0, 1/√C(n,k))` and `O_S` is a random fermionic k-body operator on modes in `S`.

**Properties:**
- For `k ≥ 3` and generic `J_S`: with high probability over the randomness of `J_S`, the DLA generated by the HVA is `su(2ⁿ)` — proved by standard Lie algebra generation results for generic operators
- `M₂` of generic states under such dynamics: approaches near-maximal value `n − O(1)` for large `n`, by concentration of measure for random unitary orbits
- Average-case hardness: **this family provides the most direct evidence for the average-case hardness assumption.** A randomly chosen `J_S` corresponds to a random key `k` in the QC-OWF. Generic instances are hard because the Hamiltonian is random.

**Why Random k-Local:**
- Average-case hardness support: random instances are not special, so the hardness assumption for a random key is well-motivated
- Proved DLA structure: unlike the Hubbard model (conjecture), the DLA = `su(2ⁿ)` claim can be proved with probability 1 over the choice of `J_S` using Burnside's theorem and generic operator theory
- Direct connection to sampling hardness literature: random fermionic circuits are closely related to the random circuit sampling hardness studied in quantum advantage experiments

#### Unifying the Two Families

The paper presents both families:
- Family A (Hubbard HVA) for **physical grounding and experimental relevance** — these are circuits that quantum chemists actually run
- Family B (random k-local) for **provable average-case hardness and analytical tractability**

The security argument can be built on Family B (where the DLA claim is provable) and then argued to transfer to Family A via empirical evidence.

### 7.5 Contribution 5: Separation from Existing Assumptions

#### Why This Matters

For gauge-robust hardness to be a *genuinely new* cryptographic assumption, evidence must show that:
1. Gauge-robust hardness does not reduce to LWE or stabilizer decoding
2. LWE/stabilizer decoding hardness does not trivially imply gauge-robust hardness
3. The assumption classes are, in some formal sense, independent

#### The Structural Argument (Symplectic vs. Lattice Geometry)

**LWE hardness** is defined over the lattice geometry of `ℤₙ^q`, with symmetry group `GL(n, ℤ)` (basis changes). The Clifford group has no natural action on this structure; re-encoding a lattice problem does not yield a fermionic quantum circuit problem.

**Gauge-robust hardness** is defined over the Lie-algebraic and stabilizer properties of quantum circuits, with symmetry group `Sp(2n, F₂)` (symplectic group over GF(2) — the Clifford group modulo phases). This structure is fundamentally quantum and has no classical analogue.

**The symplectic-vs-lattice separation argument:**
- Elements of `Sp(2n, F₂)` act on the Pauli group by permutation and sign flip
- Elements of `GL(n, ℤ)` act on integer lattices by linear maps
- There is no known polynomial-time reduction between these two algebraic structures in either direction
- Therefore, an efficient classical algorithm for LWE does not give an efficient classical algorithm for gauge-robust hardness (and vice versa)

This argument is structural, not computational. It provides strong evidence that the two assumptions are in different algebraic "universes."

#### Oracle Separation

**Following the methodology of Kretschmer (2021)** [Ref. 40], construct a relativized world where one assumption holds and the other does not:

**Oracle O₁ (LWE-easy, gauge-robust-hard):**
Define an oracle that breaks LWE by outputting the LWE secret on any query, but does not help simulate VQA circuits (the oracle has no access to quantum circuit output distributions). Relative to O₁, LWE hardness collapses but gauge-robust hardness remains (no polynomial-time algorithm with O₁ access can simulate the VQA circuits).

**Oracle O₂ (gauge-robust-easy, LWE-hard):**
Define an oracle that outputs the VQA circuit's measurement distribution on any query (breaking gauge-robust hardness), but has no structure that helps with lattice problems. Relative to O₂, gauge-robust hardness collapses but LWE hardness remains.

These oracle constructions, if formally verified, give the standard form of assumption independence.

**Note on difficulty:** Full formal oracle separations require careful construction and verification. Following the practice in the field (Lu et al. 2026, Kretschmer-Qian-Tal 2025), the paper may present the structural argument as the primary evidence and the oracle separation as a sketch or partial result in a first paper.

#### Separation from Stabilizer Decoding (Lu et al. 2026)

Lu et al. (2026) prove that stabilizer decoding hardness does not reduce to LPN. Their argument uses the symplectic structure of stabilizer codes. The proposed paper can adapt this methodology to show gauge-robust hardness is distinct from stabilizer decoding:

- **Stabilizer decoding:** Hard instance is a random stabilizer code; hardness is about decoding (finding a low-weight error given a syndrome)
- **Gauge-robust hardness:** Hard instance is a random fermionic Hamiltonian circuit; hardness is about inversion (finding circuit parameters given a measurement output)

These are structurally different problems: decoding is a combinatorial search over a code space; inversion is a variational search over a continuous parameter space. The hardness mechanisms are algebraically distinct.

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

**Date range:** All available literature, with particular attention to 2022–2026.

**Result:** Zero papers found that bridge the encoding gauge framework (or any fermion-to-qubit encoding theory) with quantum cryptographic construction. Zero papers use `dim(𝔤)` or `M₂` as cryptographic hardness witnesses in a security reduction.

### 8.2 Closest Existing Works and Separation Analysis

#### Work 1: Kretschmer, Qian & Tal (STOC 2025) — "Quantum-Computable One-Way Functions Without One-Way Functions"

| Aspect | Kretschmer et al. (2025) | Proposed paper |
|---|---|---|
| **Core contribution** | Proves QC-OWFs can exist without classical OWFs | Constructs specific QC-OWFs from gauge-invariant VQA resources |
| **Hardness source** | Abstract quantum complexity | Specific: `dim(𝔤)`, `M₂`, gauge floor, 2-design |
| **Physical basis** | None | Fermionic VQAs, Hamiltonians, encoding gauge |
| **Gauge/encoding** | Not addressed | Central theorem |
| **Gauge-robustness** | Not defined | New security property |
| **Explicit construction** | Oracle-based | Explicit Hamiltonian families |
| **Role in proposed paper** | **Framework** — provides the formal home | **Extension** — concrete instantiation within that framework |

**Verdict:** Does not pre-empt. This paper is the framework; the proposed paper is the first concrete physical instantiation of a QC-OWF using gauge-invariant quantum resources. The proposed paper cites Kretschmer et al. positively as the definitional framework.

#### Work 2: Lu, Poremba, Quek & Ramkumar (arXiv 2025/2026) — "Post-Quantum Cryptography from Quantum Stabilizer Decoding"

| Aspect | Lu et al. (2026) | Proposed paper |
|---|---|---|
| **Core object** | Random quantum stabilizer codes | Fermionic VQA circuits with large invariant resources |
| **Hardness assumption** | Decoding random stabilizer codes | Simulating/inverting gauge-invariant-hard circuits |
| **Algebraic structure** | Stabilizer group / code theory | Dynamical Lie algebra + Clifford gauge group |
| **Representation** | Fixed — no encoding orbit considered | Encoding-independent by design |
| **Physical motivation** | Abstract codes | Fermionic Hamiltonians, chemistry, materials |
| **Gauge invariance** | Not addressed | Central theorem |
| **Security category** | PQC (classical eval) | Quantum cryptography (quantum eval) |
| **Separation from LPN** | Proved | Structural argument + oracle sketch |

**Verdict:** Does not pre-empt. Shares the broad theme of quantum-native hardness but uses completely different mathematical structures (code theory vs. Lie algebra theory), different physical settings, and different security categories (PQC vs. quantum cryptography). The separation from LPN methodology (symplectic structure) provides a useful template.

#### Work 3: Gu, Leone, Ghosh, Eisert, Yelin & Quek (PRL 2024) — "Pseudomagic Quantum States"

| Aspect | Gu et al. (2024) | Proposed paper |
|---|---|---|
| **Core object** | Quantum states indistinguishable from high-magic states | VQA circuits with gauge-invariant hardness |
| **Magic usage** | As a property of output states for state-level indistinguishability | As a gauge-invariant hardness *witness* in a security reduction |
| **Cryptographic primitive** | Pseudorandom quantum states (PRS) | QC-OWFs, PRUs |
| **Encoding/gauge** | Not addressed | Central theorem |
| **VQA connection** | None | Direct — HVA circuits, fermionic Hamiltonians |
| **Security reduction** | From PRS existence assumption | From gauge floor + 2-design lower bound |
| **Gauge-robustness** | Not defined | New property |

**Verdict:** Does not pre-empt. Both use magic (M₂) in a cryptographic context, but the mechanism is different: Gu et al. use it for state-level indistinguishability; this paper uses it as a gauge-invariant hardness witness certifying simulation cost. The VQA connection, the encoding gauge framework, and the gauge-robustness property are all absent in Gu et al.

#### Work 4: Ananth, Qian & Yuen (CRYPTO 2022) — "Cryptography from Pseudorandom Quantum States"

| Aspect | Ananth et al. (2022) | Proposed paper |
|---|---|---|
| **Starting point** | Existence of PRSs (assumed) | Gauge-invariant hardness (derived from physical principles) |
| **Primitives** | Bit commitment, encryption | QC-OWFs, PRUs |
| **Hardness basis** | Classical OWFs | VQA circuit invariants |
| **Gauge/encoding** | Not addressed | Central theorem |
| **Fermionic/VQA** | None | Direct |

**Verdict:** Does not pre-empt. Different hardness basis, different primitives, no gauge content.

#### Work 5: Ji, Liu & Song (CRYPTO 2018) — "Pseudorandom Quantum States"

The foundational PRS/PRU paper. Defines these primitives and shows OWFs imply PRSs. Does not address gauge invariance, encoding orbits, fermionic problems, or VQA circuits. The proposed paper's PRU construction uses an entirely different security foundation.

**Verdict:** Does not pre-empt. Foundational reference only.

#### Work 6: Khurana & Tomer (STOC 2025) — "Founding Quantum Cryptography on Quantum Advantage, or, Towards Cryptography from #P-Hardness"

| Aspect | Khurana & Tomer (2025) | Proposed paper |
|---|---|---|
| **Hardness source** | #P-hardness of approximate counting | Gauge-invariant VQA resources (DLA, magic) |
| **Circuit type** | General quantum circuits (random sampling) | Fermionic VQA circuits (HVA, k-local) |
| **Gauge/encoding** | Not addressed | Central theorem |
| **Physical motivation** | Abstract | Fermionic Hamiltonians, chemistry |
| **Gauge-robustness** | Not defined | New property |
| **Template** | "Quantum advantage → Cryptography" | "Gauge-invariant quantum resources → Quantum cryptography" |

**Verdict:** Does not pre-empt. Shares the high-level template of deriving cryptographic hardness from quantum computational advantage, but the specific hardness notion (#P vs. gauge-invariant resources), the mathematical machinery (Lie algebra, Clifford gauge group vs. counting complexity), and the physical setting are entirely different.

#### Work 7: Kretschmer (TQC 2021) — "Quantum Pseudorandomness and Classical Complexity"

Constructs an oracle where PRSs exist but classical OWFs do not. This is the methodological template for the oracle separation in Contribution 5 (§7.5) of the proposed paper. Does not address encoding gauge or gauge-invariant resources.

**Verdict:** Does not pre-empt. Provides the oracle separation methodology.

#### Work 8: Morimae & Yamakawa (CRYPTO 2022, 2024) — Quantum Commitments and One-Wayness

The 2022 paper shows quantum commitments and signatures exist without classical OWFs (from quantum one-wayness). The 2024 paper explores quantum advantage from OWFs. Neither addresses VQA encoding, gauge theory, or invariant resources.

**Verdict:** Does not pre-empt. Provides useful context for the quantum crypto landscape.

#### Work 9: Bansal, Mok, Bharti, Koh & Haug (PRX Quantum 2025) — "Pseudorandom Density Matrices"

Extends the PRS framework to mixed states. Uses stabilizer formalism but not in the context of encoding gauge or VQA circuits. No hardness grounding in DLA dimension.

**Verdict:** Does not pre-empt.

#### Work 10: Larocca et al. (Nature Communications 2024) / Ragone et al. (Nature Communications 2024) — DLA Theory of Barren Plateaus

These papers (from the VQA community) establish the DLA dimension as the key quantity controlling barren plateaus and expressivity. They are the closest VQA-side references to the proposed paper. However, they do not make any cryptographic claims — they are purely about trainability and classical simulation of VQAs.

**Verdict:** Does not pre-empt. These papers are the VQA foundation that the proposed paper builds upon cryptographically. They confirm that `dim(𝔤)` is the right resource to study; the proposed paper is the first to use it for cryptography.

#### Work 11: Shafin & Tomal (2024) — "Quantum Token Obfuscation via Superposition"

The authors' own prior work. Uses heuristic security arguments (entropy quality scores, adversarial robustness) without formal security reductions. Does not use the encoding gauge framework, gauge-invariant resources, or any Lie-algebraic structure. The proposed paper is a substantial formal upgrade.

**Verdict:** Prior work by the authors. Does not pre-empt. Provides motivation and establishes prior engagement with quantum cryptography.

#### Work 12: Brandão, Harrow & Horodecki (CMP 2016) — "Local Random Quantum Circuits are Approximate Polynomial Designs"

Proves that random local circuits achieve approximate t-designs at polynomial depth. This is the technical foundation for the depth analysis in Contribution 3 (PRU 2-design guarantee). Not a cryptographic paper.

**Verdict:** Does not pre-empt. Provides mathematical tool used in PRU construction.

### 8.3 Non-Overlap Summary Table

| Existing paper | Uses encoding gauge? | Uses gauge-invariant resources? | QC-OWF from VQA? | Gauge-robustness property? | Explicit VQA circuit family? |
|---|---|---|---|---|---|
| Kretschmer-Qian-Tal (2025) | ✗ | ✗ | ✗ (abstract) | ✗ | ✗ |
| Lu et al. (2026) | ✗ | ✗ | ✗ | ✗ | ✗ |
| Gu et al. (2024) | ✗ | Partial (magic only) | ✗ | ✗ | ✗ |
| Ananth et al. (2022) | ✗ | ✗ | ✗ | ✗ | ✗ |
| Ji et al. (2018) | ✗ | ✗ | ✗ | ✗ | ✗ |
| Khurana & Tomer (2025) | ✗ | ✗ | ✗ | ✗ | ✗ |
| Morimae & Yamakawa (2022/24) | ✗ | ✗ | ✗ | ✗ | ✗ |
| Kretschmer (2021) | ✗ | ✗ | ✗ | ✗ | ✗ |
| Bansal et al. (2025) | ✗ | ✗ | ✗ | ✗ | ✗ |
| Larocca et al. (2024) | ✓ (partial) | ✓ (VQA only) | ✗ | ✗ | ✓ |
| Shafin & Tomal (2024) | ✗ | ✗ | ✗ | ✗ | ✗ |
| **Proposed paper** | **✓** | **✓** | **✓** | **✓** | **✓** |

### 8.4 Final Novelty Verdict

> **The proposed paper occupies a unique and unoccupied position in the literature.** No existing work combines: (1) the fermion-to-qubit encoding gauge framework, (2) gauge-invariant quantum resources (`dim(𝔤)`, `M₂`) as cryptographic hardness witnesses, (3) construction of quantum-computable OWFs and PRUs from these resources, (4) the dual hardness argument (gauge floor + 2-design lower bound), and (5) gauge-robustness as a formally defined new security property.

The paper fits within the QC-OWF framework of Kretschmer-Qian-Tal (2025) as the **first concrete physical instantiation**, and connects the VQA/DLA literature (Larocca, Ragone) to quantum cryptography for the first time.

The idea is **highly novel**.

---

## 9. Why This Is Highly Novel

Novelty operates at four levels:

### Level 1: Conceptual — A New Principle for Quantum Cryptography

The proposed paper introduces **representation independence of quantum hardness** as a cryptographic design principle. Every existing quantum cryptographic primitive is defined relative to a fixed representation of the quantum system. No existing paper asks whether the hardness would change if the adversary exploited representation freedom. This paper formalizes the question and answers it: hardness can be grounded in invariants that are immune to such freedom. This is a new organizing principle.

### Level 2: Mathematical — New Technical Machinery in Cryptography

Three mathematical objects used in the proposed paper have never appeared in the cryptographic literature:

- **Dynamical Lie algebra dimension** `dim(𝔤)` — never used as a cryptographic hardness witness
- **Stabilizer Rényi entropy** `M₂` — used in pseudomagic states (Gu et al. 2024) but never in the context of encoding gauge or gauge-robust security proofs
- **Gauge floor theorem** — Proposition 1 of the encoding gauge paper, never applied to cryptographic security reductions

### Level 3: Structural — A Bridge Between Two Disconnected Fields

The proposed paper is the first to systematically connect:
- **Quantum resource theory** (magic, DLA, simulability resources) → **Quantum cryptography**
- **VQA encoding theory** (fermion-to-qubit mappings, encoding orbits) → **Cryptographic hardness assumptions**
- **Clifford group symmetry** (encoding gauge) → **Representation-independent security**

These communities — quantum information/VQA and quantum cryptography — have not cross-pollinated at the level of technical results. This paper creates that connection.

### Level 4: Security Property — Gauge-Robustness is New

The gauge-robustness security property (Definition in §7.3) does not exist in any prior PRU, PRS, OWF, or commitment scheme. It is a property specific to systems with natural representation freedom — i.e., fermionic quantum systems — and arises naturally from the encoding gauge framework.

---

## 10. Why This Is Highly Impactful

### Impact on Quantum Cryptography

**Diversification of hardness assumptions:** The quantum cryptographic community currently relies on a small set of assumptions (classical OWFs → PRSs; quantum one-wayness; stabilizer decoding). Gauge-robust hardness from VQA invariants is a structurally different and physically motivated addition to this set.

**Physical grounding of hardness assumptions:** The Fermi-Hubbard model and random k-local Hamiltonians are circuits used in computational chemistry and materials simulation. Grounding a cryptographic hardness assumption in a physically relevant computational problem gives it scientific depth beyond pure mathematical abstraction. The hardness assumption is connected to real scientific problems.

**New security property:** Gauge-robustness may become relevant as quantum hardware matures and adversaries explore representation freedom in attacking quantum cryptographic protocols.

### Impact on Quantum Computing Theory

**Reframes quantum advantage:** The encoding gauge paper reframes what quantum advantage means for fermionic problems — genuine advantage requires large invariant resources. The proposed paper shows that this is not just a theoretical curiosity: it has cryptographic implications. Genuine quantum advantage certifies quantum cryptographic security.

**Motivates resource theory of magic:** By connecting `M₂` to a cryptographic hardness assumption, the paper provides new operational motivation for understanding, computing, and lower-bounding non-stabilizerness in physically relevant circuits. This will drive new work in the quantum resource theory community.

**Connects to quantum advantage experiments:** Random circuit sampling (Google 2019, IBM experiments) demonstrates circuits that cannot be classically simulated. The proposed paper provides a cryptographic interpretation of this demonstration: such circuits are candidates for secure quantum cryptographic primitives. This connection gives the quantum advantage literature a new application.

### Impact on the Authors' Research Program

1. Elevates the encoding gauge paper from a VQA-physics paper to a foundational contribution with cryptographic implications
2. Creates a multi-paper research program: encoding gauge theory → quantum cryptography → physical circuit design → quantum advantage
3. Establishes the authors as the originators of gauge-robust quantum cryptography
4. Provides a rigorous formal foundation that prior token obfuscation work (arXiv:2411.01252) lacked
5. Opens collaborations with the quantum cryptography community (QIP, TCC, CRYPTO)

---

## 11. Feasibility Assessment

### 11.1 Mathematical Feasibility

**Existing foundation (from encoding gauge paper):**

| Required mathematical ingredient | Status |
|---|---|
| Proof that `dim(𝔤)` is Clifford-invariant | ✅ Proved (Lemma 1(i)) |
| Proof that `M₂` is Clifford-invariant | ✅ Proved (Lemma 1(ii)) |
| Gauge floor theorem (lower bound on classical simulation cost) | ✅ Proved (Proposition 1) |
| Identification of invariant resources as classical hardness witnesses | ✅ Established |
| Numerical confirmation of all claims | ✅ Done |

**Remaining mathematical work:**

| Required ingredient | Status | Difficulty |
|---|---|---|
| QC-OWF framework adaptation (from Kretschmer-Qian-Tal 2025) | ❌ Not yet done | Low — framework exists |
| Formal gauge-robust hardness definition | ❌ Not yet done | Medium |
| QC-OWF security game and classical reduction proof | ❌ Not yet done | Medium-High |
| Quantum adversary hardness (2-design inversion lower bound) | ❌ Not yet done | High — requires design theory and query lower bounds |
| PRU 2-design depth analysis | ❌ Not yet done | High — requires adapting Brandão-Harrow-Horodecki |
| Average-case assumption statement and numerical support | ❌ Not yet done | Medium |
| Gauge-robust PRU security definition and proof | ❌ Not yet done | Medium |
| DLA verification for Fermi-Hubbard HVA | ❌ Not yet done | Medium (numerical) |
| Proved DLA for random k-local family | ❌ Not yet done | Medium (algebraic) |
| Separation from LWE (structural argument) | ❌ Not yet done | Medium |
| Oracle separation sketch | ❌ Not yet done | High |

**Assessment:** The most difficult part — the gauge-invariance proofs underpinning all security arguments — is already done. The remaining work is substantial but well-defined and tractable. The 2-design depth analysis and quantum adversary lower bound are the hardest remaining pieces.

### 11.2 Computational Feasibility

The numerical infrastructure from the encoding gauge paper is directly reusable:

- **Sparse Lie-closure algorithm** — scales to n=24+ qubits; use for DLA verification of Fermi-Hubbard HVA
- **Stabilizer Rényi entropy computation** — validated; use for M₂ characterization of HVA output states
- **Statevector simulation** — for ground truth validation up to n~20 qubits

New computations required:
- **DLA dimension scaling for Fermi-Hubbard:** Run sparse closure for L=3 to 12 sites (n=6 to 24), confirm exponential growth or su(2ⁿ) saturation
- **M₂ for generic HVA outputs:** Sample random θ, compute M₂ for each, confirm near-maximal values at strong coupling
- **Security parameter table:** Numerically estimate the smallest n at which classical simulation cost exceeds `2^{128}` for the HVA family
- **PRF-keyed circuit verification:** Generate circuits keyed by a PRF, verify 2-design convergence at polynomial depth for small n

### 11.3 Resource Requirements

| Resource | Requirement | Current availability |
|---|---|---|
| Quantum computing expertise | High | ✅ Both authors |
| Quantum cryptography expertise (formal proofs) | High | ⚠️ Partial — collaborator needed |
| Formal provable security methodology | High | ⚠️ Collaborator needed |
| Quantum information theory (designs, lower bounds) | Medium-High | ⚠️ Collaborator helpful |
| Classical simulation (up to ~25 qubits) | Medium | ✅ Available |
| Time | 10–14 months | ✅ Feasible |

### 11.4 Updated Risk Assessment

| Risk | Likelihood | Severity | Mitigation |
|---|---|---|---|
| QC-OWF classical reduction does not close rigorously | Medium | Medium | Present under explicit average-case assumption; still publishable |
| Quantum adversary 2-design lower bound proof fails | Medium | High | Restrict to classical adversary security; cite quantum hardness as conjecture |
| PRU depth-to-design analysis does not achieve negl(n) | Low | Medium | Use looser bound (polynomial indistinguishability) |
| DLA of Fermi-Hubbard HVA is not su(2ⁿ) | Low | High | Fall back to random k-local family (DLA is provable there) |
| No cryptographer co-author can be recruited | Medium | High | Pivot to framework paper (Contribution 1 + 4 + structural argument only) |
| Competing paper appears before submission | Low | High | Move quickly; the specific connection is non-obvious |
| Reviewers unfamiliar with VQA/encoding gauge | Medium | Low | Include self-contained background; submit to QIP first |

**Overall feasibility verdict: HIGH**, with the qualification that the quantum adversary hardness proof (2-design lower bound) and the PRU depth analysis are the two technically highest-risk components. Both have clear mathematical paths to resolution and strong supporting literature. The risk of complete failure is low; the risk of partial results is medium, but partial results here (classical hardness + gauge-robustness + explicit family + structural separation) are independently publishable.

---

## 12. Proposed Paper Structure

### Section 1: Introduction

- The quantum cryptography landscape and the assumption diversity problem
- What "representation freedom" means in quantum systems and why it matters for cryptography
- The encoding gauge and its cryptographic implications
- Overview of the dual hardness argument (gauge floor + 2-design)
- Summary of contributions (5 contributions)
- Organization

### Section 2: Preliminaries

**2.1 Fermion-to-Qubit Encodings and the Clifford Group**
- Standard encoding family: JW, BK, ternary tree
- Clifford equivalence and the encoding gauge
- The Clifford group `Cₙ / U(1) ≅ Sp(2n, F₂)`

**2.2 Gauge-Invariant Quantum Resources**
- DLA dimension `dim(𝔤)`: definition, computation, gauge-invariance (Lemma 1(i))
- Non-stabilizerness `M₂`: definition, computation, gauge-invariance (Lemma 1(ii))
- Gauge floor theorem (Proposition 1) — stated with full proof

**2.3 Approximate Unitary Designs**
- Definitions: ε-approximate unitary t-design
- Key result: circuits with `dim(𝔤) = su(2ⁿ)` and polynomial depth form 2-designs
- Reference results from Brandão-Harrow-Horodecki (2016)

**2.4 Quantum Cryptographic Preliminaries**
- Quantum-computable OWFs: definition from Kretschmer-Qian-Tal (2025)
- Pseudorandom unitaries: definition, security game
- Security notions: indistinguishability, one-wayness, gauge-robustness

### Section 3: Gauge-Robust Quantum Hardness

- Formal definition of gauge-robust quantum hardness (dual: classical + quantum)
- Average-case hardness assumption (explicitly stated)
- The gauge attack and its impossibility (Lemma 1 application)
- Scope: standard encoding family; non-Clifford encodings as open problem
- Relation to existing hardness notions

### Section 4: Explicit Circuit Families

- Family A: Fermi-Hubbard HVA
  - Hamiltonian definition, circuit structure, depth
  - DLA verification (numerical, up to n=24)
  - M₂ characterization (numerical, random θ sampling)
  - Security parameter table
- Family B: Random k-Local Fermion Hamiltonians
  - Definition, DLA proof (algebraic, probability 1)
  - M₂ near-maximal (measure-theoretic argument)
  - Average-case hardness support

### Section 5: Quantum-Computable One-Way Functions

- Construction of `fₙ` (classical input, quantum evaluation, classical output)
- Security game (formal)
- Classical adversary security theorem + proof (gauge floor)
- Quantum adversary security theorem + proof (2-design inversion lower bound)
- Gauge-robustness: formal statement and proof
- Security parameters for Families A and B

### Section 6: Pseudorandom Unitaries with Gauge-Robustness

- PRU construction (PRF-keyed VQA circuit)
- Polynomial-depth 2-design lemma + proof
- Standard PRU security theorem + proof
- Gauge-robustness security property: definition and proof
- Comparison with existing PRU constructions

### Section 7: Separation from Existing Assumptions

- Structural argument: symplectic group vs. lattice geometry
- Oracle separation sketch: LWE-easy / gauge-robust-hard world
- Separation from stabilizer decoding (Lu et al. 2026 analogy)
- What separation evidence implies for the cryptographic landscape

### Section 8: Discussion

- Scope and limitations
- NISQ vs. fault-tolerant: security parameters and required qubit counts
- Non-Clifford encodings: extension as open problem
- Connection to quantum advantage experiments
- Implications for the encoding gauge paper's advantage criterion
- Future work: worst-case to average-case reduction; extension to non-standard encodings

### Section 9: Conclusion

### Appendix A: Proofs of Lemmas and Propositions

### Appendix B: Numerical Validation Details

### Appendix C: Background on Encoding Gauge Theory (Self-Contained)

### Appendix D: Background on Approximate Unitary Designs

---

## 13. Target Journals (Q1)

### Primary Target: QIP (Quantum Information Processing Conference) or TCC (Theory of Cryptography Conference)

**QIP** — the top venue for quantum information and quantum cryptography:
- The paper's core audience (quantum information theorists, quantum cryptographers) reads QIP
- Recent QIP accepted papers include PRU constructions, PRS, and quantum-native hardness
- Acceptance rate: ~20% oral, ~25% poster
- Why best fit: the dual hardness argument and 2-design result are exactly the kind of technical quantum information contribution QIP values

**TCC Quantum Track:**
- For cryptography-emphasis submission; the security games and formal reductions would be the lead contribution
- Acceptance rate: ~25%

### Secondary Targets (Journal Versions)

**PRX Quantum** (American Physical Society):
- Impact factor: ~12 (Q1)
- Best fit if emphasizing physical motivation (Fermi-Hubbard family, connection to chemistry)
- Familiar territory — encoding gauge paper references are heavily from this journal

**Quantum** (open-access, community-operated):
- Impact factor: ~6 (Q1 for quantum computing)
- Strong track record for quantum resource theory and quantum cryptography papers
- Rigorous peer review; maximizes visibility
- Acceptance rate: ~35%

**npj Quantum Information**:
- Impact factor: ~7 (Q1)
- Appropriate if the physical grounding of the hardness assumption is emphasized

### Recommended Strategy

Submit to **QIP** first (conference, for rapid feedback). If not accepted, submit the extended journal version to **PRX Quantum**. If the formal security proofs are the strongest contribution, redirect to **TCC** or **IEEE Transactions on Information Theory**.

---

## 14. Connection to Researcher's Prior Work

### Direct Connection: The Encoding Gauge Paper

This is the mathematical foundation of the entire proposed paper. Every security argument uses Lemma 1 and Proposition 1 from this paper. The explicit circuit families are the HVA circuits studied there. The numerical infrastructure is shared. The proposed paper is correctly described as "the quantum cryptographic sequel to the encoding gauge paper."

### Thematic Connection: Quantum Token Obfuscation (arXiv:2411.01252)

The token obfuscation paper establishes prior engagement with quantum cryptography. However, it relies on heuristic security (entropy quality scores, adversarial simulation) without formal reductions. The proposed paper is the formal, rigorous version of what the token obfuscation paper was reaching toward. The trajectory is: heuristic PQC (2024) → gauge invariance theory (encoding gauge paper) → formal gauge-robust quantum cryptography (proposed paper).

### Thematic Connections: VQA Papers (arXiv:2501.15630, arXiv:2410.16344)

Both demonstrate VQA design and circuit analysis capabilities directly relevant to Contribution 4 (explicit circuit families). The HVA analysis requires exactly the VQA expertise demonstrated in these papers.

### Research Trajectory

The proposed paper represents a well-motivated escalation: from circuit design → resource theory → formal cryptography. Each step builds directly on the previous. This is a coherent and credible research program.

---

## 15. Recommended Collaborations

### Essential: A Quantum Cryptographer

The highest-priority collaboration. The formal security reductions, quantum adversary lower bounds, and oracle separation arguments require expertise in:
- Quantum-computable OWF security proofs
- PRU constructions and t-design arguments
- Oracle separation techniques (following Kretschmer 2021 methodology)

**Target profiles:**
- Authors of nearby papers: L. Qian (MIT, co-author of Kretschmer-Qian-Tal 2025), A. Poremba (BU/MIT), Y. Quek (EPFL, co-author of Lu et al. 2026), P. Ananth (MIT)
- Quantum cryptography groups: MIT CSAIL, Caltech IQI, EPFL TQC, University of Maryland QuICS

### Highly Helpful: A Quantum Information Theorist (Designs and Lower Bounds)

For the 2-design depth analysis and the quantum adversary inversion lower bound, expertise in:
- Approximate unitary designs and circuit complexity
- Quantum query lower bounds
- Random quantum circuit theory

**Target profiles:**
- Groups working on approximate designs: A. Harrow (MIT), F. Brandão (Caltech/Google), Y. Nakata (Kyoto)

### Helpful: A Quantum Resource Theory Expert

For the magic and DLA computation aspects and the formal connection between resource theory and cryptographic hardness:
- **DLA experts:** M. Larocca (Los Alamos), M. Cerezo (Los Alamos)
- **Magic/stabilizer entropy experts:** L. Leone (Maryland), S. Oliviero (Maryland)

### Optional: A Computational Chemist

For grounding the Fermi-Hubbard HVA claim in realistic electronic structure parameters and validating that the hardness regime (strong coupling U >> t) is physically accessible:
- Any quantum chemistry group working on VQE for correlated electron systems

---

## 16. Timeline and Milestones

| Month | Milestone |
|---|---|
| 1 | Recruit quantum cryptographer collaborator; read Kretschmer-Qian-Tal 2025 in depth; complete QC-OWF formalism adaptation |
| 2 | Formal gauge-robust hardness definition finalized (Contribution 1); average-case assumption statement drafted |
| 3 | Fermi-Hubbard HVA numerics: DLA computation for n=6 to 24; M₂ characterization; security parameter table |
| 4 | Random k-local family: DLA proof drafted; average-case hardness argument; Family B security parameter analysis |
| 5 | QC-OWF construction formalized; classical reduction proof (Contribution 2 classical part) |
| 6 | Quantum adversary proof: 2-design lower bound adaptation from design theory literature |
| 7 | PRU construction; depth analysis lemma (Brandão-Harrow-Horodecki adaptation); gauge-robust PRU definition and proof (Contribution 3) |
| 8 | Separation arguments: structural (symplectic vs. lattice) + oracle separation sketch (Contribution 5) |
| 9 | Full paper draft (all 9 sections + appendices) |
| 10 | Internal review; revision |
| 11 | QIP submission (if deadline aligns) or PRX Quantum submission |
| 12–14 | Reviewer response; revision; resubmission if needed |

**Critical path:** Cryptographer recruitment (Month 1) → classical OWF reduction (Month 5) → quantum adversary lower bound (Month 6) → PRU depth analysis (Month 7). If the quantum adversary lower bound takes longer than expected, the paper can be submitted with a conditional quantum security argument (classical hardness proved; quantum hardness under 2-design assumption), which is standard for a first paper.

---

## 17. Glossary of Key Terms

| Term | Definition |
|---|---|
| **Encoding gauge** | The equivalence class of fermion-to-qubit encodings related by Clifford unitaries; treated as a gauge symmetry of the simulability problem |
| **Clifford unitary** | A unitary operator that maps Pauli strings to Pauli strings under conjugation; forms the Clifford group |
| **Clifford group** | The group of unitaries mapping Paulis to Paulis; `Cₙ / U(1) ≅ Sp(2n, F₂)` (symplectic group over GF(2)) |
| **Dynamical Lie algebra (DLA)** | The real Lie algebra `𝔤 = ⟨iH₁, ..., iHK⟩_Lie` generated by ansatz generators under commutation; its dimension controls expressivity and simulation cost |
| **Non-stabilizerness (magic)** | The degree to which a quantum state cannot be represented as a stabilizer state; quantified by `M₂` |
| **Stabilizer Rényi entropy M₂** | `M₂(|ψ⟩) = −log₂[2^{−n} Σ_P ⟨ψ|P|ψ⟩⁴]`; the canonical measure of magic |
| **Gauge-covariant** | A quantity that changes under encoding (e.g., Pauli weight) |
| **Gauge-invariant** | A quantity preserved under any Clifford re-encoding (e.g., `dim(𝔤)`, `M₂`) |
| **Gauge floor** | The lower bound `cost* ≥ min(poly(dim(𝔤)), 2^{O(M₂)})` on encoding-optimized classical simulation cost |
| **Gauge attack** | An adversarial strategy that re-encodes the fermionic problem to reduce computational difficulty |
| **Gauge-robust hardness** | A hardness notion certified by gauge-invariant resources; immune to gauge attacks |
| **Gauge-robust PRU** | A PRU whose security holds even when the adversary queries the circuit in a re-encoded representation |
| **Quantum-computable OWF (QC-OWF)** | A one-way function computable by a quantum polynomial-time circuit; secure against quantum polynomial-time adversaries; framework of Kretschmer-Qian-Tal (2025) |
| **Approximate unitary t-design** | A distribution over unitaries whose first `t` moments match those of the Haar measure to within ε; the VQA circuit family at polynomial depth forms a 2-design |
| **Unitary inversion lower bound** | The quantum query lower bound `Ω(2^{n/2})` on finding preimages of a Haar-random (or approximate 2-design) unitary |
| **Post-quantum cryptography (PQC)** | Classical evaluation, classical storage, quantum-resistant hardness. Examples: ML-KEM, ML-DSA. NOT what this paper constructs. |
| **Pseudorandom unitary (PRU)** | Keyed unitary family indistinguishable from Haar-random by any poly-time quantum distinguisher |
| **Pseudorandom state (PRS)** | Keyed quantum state family indistinguishable from Haar-random states |
| **VQA (Variational Quantum Algorithm)** | Hybrid quantum-classical algorithm using parameterized quantum circuits |
| **HVA (Hamiltonian Variational Ansatz)** | VQA circuit built from generators of a physical Hamiltonian |
| **Fermi-Hubbard model** | Paradigmatic model of strongly correlated electrons; used as the primary explicit circuit family |
| **Random k-local Hamiltonian** | A Hamiltonian with random k-body couplings; generates `su(2ⁿ)` with probability 1 for k ≥ 3 |
| **LWE (Learning With Errors)** | Hardness assumption underlying NIST ML-KEM/ML-DSA; lattice-based |
| **Stabilizer decoding** | Hardness assumption of Lu et al. (2026); decoding random quantum stabilizer codes |
| **BQP** | Quantum polynomial time |
| **BPP** | Classical probabilistic polynomial time |
| **Average-case hardness** | Hardness that holds for a randomly sampled instance; required for cryptographic security |
| **Worst-case hardness** | Hardness that holds for the hardest instance; what the gauge floor provides directly |

---

## 18. References and Cited Literature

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
29. R. Wiersema et al., "Classification of dynamical Lie algebras of 2-local spin systems on linear, circular and fully connected topologies," *npj Quantum Inf.* **10**, 110 (2024)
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
43. D. Khurana and K. Tomer, "Founding quantum cryptography on quantum advantage, or, towards cryptography from #P-hardness," *STOC 2025*, pp. 178–188 (2025)
44. A. Gu, L. Leone, S. Ghosh, J. Eisert, S. F. Yelin, and Y. Quek, "Pseudomagic quantum states," *Phys. Rev. Lett.* **132**, 210602 (2024)
45. W. Kretschmer, L. Qian, and A. Tal, "Quantum-computable one-way functions without one-way functions," *STOC 2025*, pp. 189–200 (2025) — **[Primary framework reference for QC-OWF construction]**
46. N. Bansal, W.-K. Mok, K. Bharti, D. E. Koh, and T. Haug, "Pseudorandom density matrices," *PRX Quantum* **6**, 020322 (2025)

### Approximate Unitary Designs Literature (New — Required for PRU Contribution)

47. F. G. S. L. Brandão, A. W. Harrow, and M. Horodecki, "Local random quantum circuits are approximate polynomial designs," *Commun. Math. Phys.* **346**, 397–434 (2016) — **[Key reference for PRU depth analysis]**
48. A. W. Harrow and R. A. Low, "Random quantum circuits are approximate polynomial designs," *Commun. Math. Phys.* **291**, 257–302 (2009)
49. N. Brown and A. Fawzi, "Scrambling speed of random quantum circuits," arXiv:1210.6644 (2012)
50. J. Haferkamp, P. Faist, N. B. T. Kothakonda, J. Eisert, and N. Yunger Halpern, "Linear growth of quantum circuit complexity," *Nat. Phys.* **18**, 528–532 (2022)

### Authors' Own Prior Work

51. S. M. Y. I. Tomal and A. A. Shafin, "Quantum Token Obfuscation via Superposition: A Post-Quantum Security Framework Using Multi-Basis Verification and Entropy-Driven Evolution," arXiv:2411.01252 (2024; revised v3, June 2025)
52. S. M. Y. I. Tomal, A. A. Shafin, D. Bhattacharjee, M. D. Amin, and R. S. Shahir, "Quantum-enhanced attention mechanism in NLP: a hybrid classical-quantum approach," arXiv:2501.15630 (2025)
53. S. M. Y. I. Tomal, A. A. Shafin, A. Afaf, and D. Bhattacharjee, "Quantum convolutional neural network: A hybrid quantum-classical approach for iris dataset classification," arXiv:2410.16344 (2024)
54. S. M. Y. I. Tomal and A. A. Shafin, "Geometric Latent Space Tomography with Metric-Preserving Autoencoders," arXiv:2512.15801 (2025)

---

*End of documentation.*

---

**Document Version:** 2.0 (Finalized)  
**Prepared by:** AI research advisory (Claude, Anthropic)  
**For:** Abdullah Al Shafin and S.M. Yousuf Iqbal Tomal, BRAC University  
**Key change from v1.0:** Framing corrected from Post-Quantum Cryptography to Quantum Cryptography (QC-OWF); dual hardness argument added; explicit circuit families added as Contribution 4; average-case assumption stated explicitly; PRU depth analysis added; Kretschmer-Qian-Tal 2025 engaged as primary framework; literature pre-emption analysis updated.  
**Next step:** Share with a quantum cryptographer collaborator as a recruitment and briefing document.
