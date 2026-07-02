"""
Test suite for Gauge-Robust Quantum Cryptography.

Tests cover:
- Fermion-to-qubit encodings
- Dynamical Lie algebra computation
- Stabilizer Rényi entropy (magic) computation
- Circuit families (Fermi-Hubbard HVA, Random k-local)
- Cryptographic primitives (QC-OWF, PRU)
- Gauge invariance validation
"""

import numpy as np
import pytest

from gauge_robust_crypto.core import (
    EncodingType,
    JordanWignerEncoding,
    BravyiKitaevEncoding,
    ParityEncoding,
    TernaryTreeEncoding,
    EncodingFamily,
    PauliString,
    CliffordUnitary,
    compute_dla_dimension,
    compute_dla_basis,
    is_su_algebra,
    compute_m2,
    compute_stabilizer_renyi_entropy,
    is_stabilizer_state,
    compute_magic_monotones,
    DLABasis,
    DynamicalLieAlgebra,
    SparseDLASolver,
    pauli_sum_from_terms,
    pauli_sum_bracket,
    pauli_sum_lie_closure,
    compute_dla_dimension_from_pauli_sums,
    pauli_sum_to_dense,
    clifford_unitary_from_cnot_network,
)
from gauge_robust_crypto.circuits import (
    CircuitFamily,
    FermiHubbardHVA,
    RandomKLocalFermionHamiltonian,
    analyze_circuit_family,
)
from gauge_robust_crypto.crypto import (
    QuantumComputableOWF,
    GaugeRobustPRU,
    PseudorandomFunction,
    estimate_security_parameters,
    generate_qc_owf_family,
    generate_gauge_robust_pru,
)
from gauge_robust_crypto.validation import (
    GaugeInvarianceValidator,
    DLAScalingAnalyzer,
    M2ScalingAnalyzer,
    SecurityParameterEstimator,
    NumericalValidator,
)


class TestPauliString:
    """Tests for PauliString class."""

    def test_creation_from_string(self):
        pauli = PauliString.from_string("XIIZY")
        assert pauli.n_qubits == 5
        assert pauli.x[0] == 1
        assert pauli.z[0] == 0
        assert pauli.x[4] == 1
        assert pauli.z[4] == 1

    def test_weight(self):
        pauli = PauliString.from_string("XIIZY")
        assert pauli.weight() == 3

    def test_commutes(self):
        p1 = PauliString.from_string("XII")
        p2 = PauliString.from_string("IXI")
        assert p1.commutes_with(p2)

        p3 = PauliString.from_string("XIX")
        p4 = PauliString.from_string("ZII")
        assert not p3.commutes_with(p4)

    def test_multiply(self):
        p1 = PauliString.from_string("XII")
        p2 = PauliString.from_string("IXI")
        p3 = p1 * p2
        assert p3.x[0] == 1
        assert p3.x[1] == 1
        assert p3.weight() == 2

    def test_to_matrix(self):
        pauli = PauliString.from_string("Z")
        mat = pauli.to_matrix()
        assert np.allclose(mat, np.array([[1, 0], [0, -1]]))


class TestEncodings:
    """Tests for fermion-to-qubit encodings."""

    def test_jordan_wigner(self):
        enc = JordanWignerEncoding(4)
        g0 = enc.majorana_to_pauli(0, 0)
        assert g0.to_string() == "XIII"

        g1 = enc.majorana_to_pauli(0, 1)
        assert g1.to_string() == "YIII"

        g2 = enc.majorana_to_pauli(1, 0)
        assert g2.to_string() == "ZXII"

    def test_bravyi_kitaev(self):
        enc = BravyiKitaevEncoding(4)
        g0 = enc.majorana_to_pauli(0, 0)
        # BK has lower weight for some operators
        assert g0.weight() <= 4

    def test_parity_encoding(self):
        enc = ParityEncoding(4)
        g0 = enc.majorana_to_pauli(0, 0)
        assert g0.weight() == 1

    def test_encoding_family(self):
        family = EncodingFamily(4)
        jw = family.get(EncodingType.JORDAN_WIGNER)
        bk = family.get(EncodingType.BRAVYI_KITAEV)

        g0_jw = jw.majorana_to_pauli(0, 0)
        g0_bk = bk.majorana_to_pauli(0, 0)

        # Both should represent the same Majorana operator
        assert g0_jw.weight() >= g0_bk.weight()  # BK typically has lower weight

    def test_hopping_term(self):
        enc = JordanWignerEncoding(4)
        terms = enc.hopping_term_pauli(0, 1)
        assert len(terms) == 4  # 4 Majorana bilinears

    def test_number_operator(self):
        enc = JordanWignerEncoding(4)
        terms = enc.number_operator_pauli(0)
        assert len(terms) == 2  # identity and gamma01


class TestDLA:
    """Tests for Dynamical Lie Algebra computation."""

    def test_single_qubit_su2(self):
        # X and Z generate su(2)
        X = np.array([[0, 1], [1, 0]], dtype=complex)
        Z = np.array([[1, 0], [0, -1]], dtype=complex)
        dim = compute_dla_dimension(1, [X, Z])
        assert dim == 3  # su(2) dimension

    def test_two_qubit_su4(self):
        # su(4) requires generators with both real and imaginary parts
        X = np.array([[0, 1], [1, 0]], dtype=complex)
        Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
        Z = np.array([[1, 0], [0, -1]], dtype=complex)
        I2 = np.eye(2, dtype=complex)
        # XI, IX, YI, IY, XY - sufficient to generate su(4)
        gens = [
            np.kron(X, I2), np.kron(I2, X),
            np.kron(Y, I2), np.kron(I2, Y),
            np.kron(X, Y),
        ]
        dim = compute_dla_dimension(2, gens)
        assert dim == 15  # su(4) dimension

    def test_dla_basis(self):
        X = np.array([[0, 1], [1, 0]], dtype=complex)
        Z = np.array([[1, 0], [0, -1]], dtype=complex)
        basis = compute_dla_basis(1, [X, Z])
        assert basis.dimension == 3
        assert basis.is_full_su

    def test_is_su_algebra(self):
        X = np.array([[0, 1], [1, 0]], dtype=complex)
        Z = np.array([[1, 0], [0, -1]], dtype=complex)
        assert is_su_algebra(1, [X, Z])

    def test_sparse_dla_solver(self):
        from gauge_robust_crypto.core.encodings import PauliString
        solver = SparseDLASolver(2)
        # Use non-commuting generators that can generate su(4)
        gens = [
            PauliString.from_string("XI"),
            PauliString.from_string("IX"),
            PauliString.from_string("YI"),
            PauliString.from_string("IY"),
            PauliString.from_string("XY"),
        ]
        basis, dim = solver.compute_dla_pauli(gens)
        assert dim == 15


class TestPauliSumClosure:
    """Tests for the PauliSum (grouped-generator) Lie closure.

    This is the machinery needed because Fermi-Hubbard HVA Trotter factors
    share ONE parameter across several Pauli terms (a Hermitian sum), unlike
    the random k-local family where each Pauli monomial has its own parameter.
    """

    def test_pauli_sum_from_terms_combines_and_is_real(self):
        p = PauliString.from_string("XI")
        result = pauli_sum_from_terms([(0.5, p), (0.5, p)])
        assert result == {(1, 0): 1.0}  # x=1 (bit 0 set), z=0 -> packed (1, 0)

    def test_pauli_sum_from_terms_rejects_non_hermitian(self):
        p = PauliString.from_string("XI")
        with pytest.raises(ValueError):
            pauli_sum_from_terms([(1j, p)])  # i*X is anti-Hermitian

    def test_bracket_matches_dense_commutator(self):
        # {A,B} := i(AB-BA) for A=X1, B=Z1 (single-qubit): compare against the
        # dense matrix formula directly.
        n = 2
        A = pauli_sum_from_terms([(1.0, PauliString.from_string("XI"))])
        B = pauli_sum_from_terms([(1.0, PauliString.from_string("ZI"))])
        bracket = pauli_sum_bracket(A, B, n)
        bracket_dense = pauli_sum_to_dense(bracket, n)

        A_dense = pauli_sum_to_dense(A, n)
        B_dense = pauli_sum_to_dense(B, n)
        expected = 1j * (A_dense @ B_dense - B_dense @ A_dense)
        assert np.allclose(bracket_dense, expected)

    def test_closure_matches_dense_for_grouped_generators(self):
        # A genuinely grouped (multi-term) generator set: sums of X/Z pairs on
        # each of 2 qubits. Cross-check the sparse PauliSum closure dimension
        # against the dense closure of the same (materialized) generators.
        n = 2
        g1 = pauli_sum_from_terms([
            (1.0, PauliString.from_string("XI")), (1.0, PauliString.from_string("IX")),
        ])
        g2 = pauli_sum_from_terms([
            (1.0, PauliString.from_string("ZI")), (1.0, PauliString.from_string("IZ")),
        ])
        g3 = pauli_sum_from_terms([(1.0, PauliString.from_string("XY"))])
        assert any(len(g) > 1 for g in (g1, g2, g3))  # genuinely grouped

        dim_sparse = compute_dla_dimension_from_pauli_sums([g1, g2, g3], n)

        dense_gens = [pauli_sum_to_dense(g, n) for g in (g1, g2, g3)]
        dim_dense = compute_dla_dimension(n, [1j * G for G in dense_gens])

        assert dim_sparse == dim_dense

    def test_closure_singleton_matches_single_pauli_closure(self):
        # For singleton PauliSums, the general closure must agree with the
        # fast single-Pauli closure (SparseDLASolver) used for Family B.
        paulis = [
            PauliString.from_string("XI"), PauliString.from_string("IX"),
            PauliString.from_string("YI"), PauliString.from_string("IY"),
            PauliString.from_string("XY"),
        ]
        from gauge_robust_crypto.core.encodings import _pack_pauli
        singleton_sums = [{_pack_pauli(p): 1.0} for p in paulis]

        dim_general = compute_dla_dimension_from_pauli_sums(singleton_sums, 2)
        solver = SparseDLASolver(2)
        _, dim_fast = solver.compute_dla_pauli(paulis)

        assert dim_general == dim_fast == 15  # su(4)


class TestCliffordComposition:
    """Regression tests for CNOT-network symplectic composition."""

    def test_multi_gate_cnot_network_is_symplectic(self):
        # A Clifford built from a MULTI-gate CNOT network must satisfy
        # M^T Omega M = Omega (the defining property of Sp(2n, F2)). An
        # earlier implementation toggled individual tableau entries instead of
        # composing row operations, which broke this for networks with more
        # than one gate.
        n = 4
        network = [(0, 1), (1, 2), (2, 3)]
        clifford = CliffordUnitary.from_cnot_network(n, network)
        M = clifford.symplectic_matrix.astype(int)
        I = np.eye(n, dtype=int)
        Z = np.zeros((n, n), dtype=int)
        Omega = np.block([[Z, I], [I, Z]])
        assert np.array_equal((M.T @ Omega @ M) % 2, Omega)

    def test_clifford_conjugation_preserves_dla_dimension(self):
        # Lemma 1 sanity check via dense conjugation: dim(C g C^dagger) = dim(g)
        # for a genuinely multi-gate Clifford (single-gate networks passed
        # trivially even under the old, buggy composition).
        n = 4
        gens = [
            pauli_sum_from_terms([(1.0, PauliString.from_string("XIII")), (1.0, PauliString.from_string("IXII"))]),
            pauli_sum_from_terms([(1.0, PauliString.from_string("ZIII")), (1.0, PauliString.from_string("IIZI"))]),
            pauli_sum_from_terms([(1.0, PauliString.from_string("XYII"))]),
        ]
        dim_base = compute_dla_dimension_from_pauli_sums(gens, n)

        network = [(0, 1), (1, 2), (2, 3)]
        C = clifford_unitary_from_cnot_network(n, network)
        dense_gens = [pauli_sum_to_dense(g, n) for g in gens]
        conj_gens = [C @ G @ C.conj().T for G in dense_gens]
        dim_conj = compute_dla_dimension(n, [1j * G for G in conj_gens])

        assert dim_base == dim_conj


class TestMagic:
    """Tests for Stabilizer Rényi Entropy (M₂) computation."""

    def test_stabilizer_state_m2_zero(self):
        # |0⟩ is a stabilizer state
        psi = np.array([1.0, 0.0])
        m2 = compute_m2(psi, 1)
        assert m2 < 1e-10

    def test_plus_state_m2_zero(self):
        # |+⟩ is a stabilizer state
        psi = np.array([1.0, 1.0]) / np.sqrt(2)
        m2 = compute_m2(psi, 1)
        assert m2 < 1e-10

    def test_t_state_m2_positive(self):
        # |T⟩ = |0⟩ + e^{iπ/4}|1⟩ has magic
        psi = np.array([1.0, np.exp(1j * np.pi / 4)]) / np.sqrt(2)
        m2 = compute_m2(psi, 1)
        assert m2 > 0

    def test_is_stabilizer_state(self):
        psi = np.array([1.0, 0.0])
        assert is_stabilizer_state(psi, 1)

        psi = np.array([1.0, np.exp(1j * np.pi / 4)]) / np.sqrt(2)
        assert not is_stabilizer_state(psi, 1)

    def test_magic_monotones(self):
        psi = np.array([1.0, 0.0])
        monotones = compute_magic_monotones(psi, 1)
        assert monotones["M2"] < 1e-10
        assert monotones["is_stabilizer"]

    def test_two_qubit_bell_state(self):
        # Bell state is stabilizer
        psi = np.array([1.0, 0.0, 0.0, 1.0]) / np.sqrt(2)
        m2 = compute_m2(psi, 2)
        assert m2 < 1e-10


class TestFermiHubbardHVA:
    """Tests for Fermi-Hubbard HVA circuit family."""

    def test_construction(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1, t=1.0, U=4.0)
        assert circuit.n_qubits == 4
        assert circuit.n_layers == 1

    def test_generators(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        gens = circuit.build_generators()
        assert len(gens) > 0
        assert all(isinstance(g, PauliString) for g in gens)

    def test_correct_dla_dimension(self):
        # Regression pin: the true DLA (grouped generators: one PauliSum per
        # hopping bond / interaction site, matching one shared circuit
        # parameter each) is 24 at n=4 -- NOT 60, which is what you get by
        # (incorrectly) treating each individual Pauli term as its own
        # generator. Cross-checked against a dense closure of the same
        # grouped generators.
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1, t=1.0, U=4.0)
        assert circuit.compute_dla_dimension() == 24

    def test_grouped_generators_are_multi_term(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        grouped = circuit.build_grouped_generators()
        assert len(grouped) > 0
        # Hopping/interaction generators are sums of several Pauli terms
        # (unlike the random k-local family, where each is a singleton).
        assert any(len(g) > 1 for g in grouped)

    def test_symmetry_dla_upper_bound(self):
        # C(2*n_sites, n_sites)^2 - 1; the exact DLA (24) must not exceed it.
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        bound = FermiHubbardHVA.symmetry_dla_upper_bound(n_sites=2)
        assert bound == 35
        assert circuit.compute_dla_dimension() <= bound
        # The bound itself is proved (not saturated): exact DLA is strictly below it.
        assert circuit.compute_dla_dimension() < bound

    def test_charge_conservation(self):
        # Hypothesis behind symmetry_dla_upper_bound: every grouped generator
        # commutes with total spin-up and spin-down particle number.
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        assert circuit.verify_charge_conservation()

    def test_cannot_reach_full_su(self):
        # Consequence of charge conservation: dim(g) < su(2^n) - 1 always.
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        full_su = 4 ** circuit.n_qubits - 1
        assert circuit.compute_dla_dimension() < full_su

    def test_parameter_count(self):
        circuit = FermiHubbardHVA(n_sites=3, n_layers=2)
        n_params = circuit.get_parameter_count()
        # (n_sites-1)*2 hop + n_sites int per layer
        expected = 2 * ((3 - 1) * 2 + 3)
        assert n_params == expected

    def test_unitary(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        U = circuit.get_unitary()
        assert U.shape == (16, 16)
        assert np.allclose(U @ U.conj().T, np.eye(16))

    def test_reference_state(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        state = circuit.get_reference_state("half")
        assert len(state) == 16
        assert np.isclose(np.sum(np.abs(state) ** 2), 1.0)

    def test_apply_to_state(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        state = circuit.get_reference_state()
        output = circuit.apply_to_state(state)
        assert len(output) == 16
        assert np.isclose(np.sum(np.abs(output) ** 2), 1.0)

    def test_measure_output(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        state = circuit.get_reference_state()
        probs = circuit.measure_output(state)
        assert len(probs) == 16
        assert np.isclose(np.sum(probs), 1.0)

    def test_hamiltonian(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        H = circuit.get_hamiltonian()
        assert H.shape == (16, 16)
        assert np.allclose(H, H.conj().T)  # Hermitian


class TestRandomKLocal:
    """Tests for Random k-local Fermion Hamiltonian circuit family."""

    def test_construction(self):
        circuit = RandomKLocalFermionHamiltonian(n_modes=4, k_local=3, n_layers=1)
        assert circuit.n_qubits == 4
        assert circuit.k_local == 3

    def test_generators(self):
        circuit = RandomKLocalFermionHamiltonian(n_modes=4, k_local=3, n_layers=1)
        gens = circuit.build_generators()
        assert len(gens) > 0

    def test_parameter_count(self):
        circuit = RandomKLocalFermionHamiltonian(n_modes=4, k_local=3, n_layers=2)
        n_params = circuit.get_parameter_count()
        assert n_params == 2 * len(circuit.hamiltonian_terms)

    def test_unitary(self):
        circuit = RandomKLocalFermionHamiltonian(n_modes=4, k_local=3, n_layers=1)
        U = circuit.get_unitary()
        assert U.shape == (16, 16)
        assert np.allclose(U @ U.conj().T, np.eye(16))

    def test_verify_dla_su_single_degree_confined(self):
        # A SINGLE Majorana degree (pure k=3, odd) confines the DLA to
        # (at most) roughly half of su(2^n) -- fermion parity is a conserved
        # superselection sector for any single-parity generator set.
        circuit = RandomKLocalFermionHamiltonian(n_modes=6, k_local=3, n_layers=1, seed=42)
        is_su, dim = circuit.verify_dla_su()
        assert not is_su
        assert dim < 4 ** circuit.n_qubits - 1

    def test_verify_dla_su_single_even_degree_exact_half(self):
        # k=4 (even) preserves fermion parity exactly; the closure should hit
        # exactly the parity-preserving subalgebra su(2^{n-1}) + su(2^{n-1}),
        # of dimension 2*(2^{n-1})^2 - 2 -- verified exactly at n=6.
        circuit = RandomKLocalFermionHamiltonian(n_modes=6, k_local=4, n_layers=1, seed=1)
        is_su, dim = circuit.verify_dla_su()
        assert dim == 2 * (2 ** 5) ** 2 - 2
        assert circuit.preserves_fermion_parity

    def test_verify_dla_su_mixed_degree_reaches_full(self):
        # The default (mixed odd + even degree) breaks the parity
        # superselection and reaches the FULL su(2^n) -- verified exactly at
        # n=5 (the smallest size with enough distinct k=3/k=4 subsets).
        circuit = RandomKLocalFermionHamiltonian(n_modes=5, n_layers=1, seed=1)
        is_su, dim = circuit.verify_dla_su()
        assert is_su
        assert dim == 4 ** circuit.n_qubits - 1
        assert not circuit.preserves_fermion_parity

    def test_k_local_backward_compatible_single_int(self):
        # Passing a plain int (as before) is preserved verbatim for introspection.
        circuit = RandomKLocalFermionHamiltonian(n_modes=4, k_local=3, n_layers=1)
        assert circuit.k_local == 3
        assert circuit.majorana_degrees == (3,)


def _mask_closure(gens, cap=None):
    """Reference Majorana-monomial Lie closure over index-set bitmasks.

    Two monomials with degrees d1, d2 and overlap m anticommute iff
    d1*d2 - m is odd; the bracket is then the symmetric difference (XOR).
    """

    def anticommute(a, b):
        da = bin(a).count("1")
        db = bin(b).count("1")
        m = bin(a & b).count("1")
        return (da * db - m) % 2 == 1

    T = set(g for g in gens if g)
    frontier = list(T)
    while frontier:
        a = frontier.pop()
        for b in list(T):
            if anticommute(a, b):
                c = a ^ b
                if c and c not in T:
                    T.add(c)
                    frontier.append(c)
                    if cap and len(T) >= cap:
                        return T
    return T


class TestDLACertificate:
    """Tests for the per-instance full-DLA certificate (Lemma A + harvest)."""

    def test_lemma_a_singles_plus_triple_close_to_full(self):
        # LEMMA A: all 2n singles + one degree-3 monomial => full su(2^n).
        # Direct combinatorial verification at n=5 (independent of the
        # package's DLA solver).
        n = 5
        singles = [1 << i for i in range(2 * n)]
        triple = (1 << 0) | (1 << 2) | (1 << 4)
        T = _mask_closure(singles + [triple])
        assert len(T) == 4**n - 1

    def test_all_same_flavor_assignment_is_confined(self):
        # The counterexample showing a flavor-independent fullness theorem is
        # impossible: if every monomial picks Majorana type 0 on every mode,
        # all index sets live inside the n even-indexed Majoranas, so the
        # closure has at most 2^n - 1 elements (exponentially confined).
        import itertools as it

        n = 5
        gens = []
        for k in (3, 4):
            for subset in it.combinations(range(n), k):
                mask = 0
                for mode in subset:
                    mask |= 1 << (2 * mode + 0)
                gens.append(mask)
        T = _mask_closure(gens)
        assert len(T) <= 2**n - 1

    def test_certificate_accepts_mixed_degree_and_matches_solver(self):
        # Certificate soundness cross-check: when the certificate accepts,
        # the actual DLA dimension (exact sparse closure) is 4^n - 1.
        circuit = RandomKLocalFermionHamiltonian(n_modes=5, n_layers=1, seed=1)
        certified, info = circuit.certify_full_dla()
        assert certified
        assert info["n_singles"] == 2 * circuit.n_modes
        is_su, dim = circuit.verify_dla_su()
        assert is_su and dim == 4**circuit.n_qubits - 1

    def test_certificate_rejects_single_degree_family(self):
        # A single-degree (parity-confined) family must never certify.
        circuit = RandomKLocalFermionHamiltonian(n_modes=5, k_local=4, n_layers=1, seed=1)
        certified, _ = circuit.certify_full_dla()
        assert not certified

    def test_certificate_soundness_declines_submaximal_n4(self):
        # Soundness at a size that is mixed-degree but genuinely sub-maximal:
        # at n=4 there are only C(4,3)+C(4,4)=5 generators, so the DLA never
        # reaches the full 255 regardless of flavor draw. The certificate must
        # decline every such instance (it may only accept a truly full DLA).
        for seed in range(8):
            circuit = RandomKLocalFermionHamiltonian(n_modes=4, n_layers=1, seed=seed)
            certified, _ = circuit.certify_full_dla()
            is_su, dim = circuit.verify_dla_su()
            assert not is_su  # genuinely sub-maximal at this starved size
            assert not certified  # certificate is sound: never accepts a non-full DLA

    def test_mixing_preconditions_pass_at_n8_fail_at_n5(self):
        # Detourability (Theorem D4' hypothesis): every generator's
        # anticommuting-generator set spans F_2^{2n}. Asymptotic property:
        # holds at n=8 (126 generators >> 16 dims), must fail at n=5
        # (only ~7 anticommuting generators per g in a 10-dim space).
        big = RandomKLocalFermionHamiltonian(n_modes=8, n_layers=1, seed=0)
        ok, info = big.certify_mixing_preconditions()
        assert ok and info["min_rank"] == 16
        small = RandomKLocalFermionHamiltonian(n_modes=5, n_layers=1, seed=0)
        ok_small, _ = small.certify_mixing_preconditions()
        assert not ok_small  # expected: too few generators at this size

    def test_sector_dla_matches_sparse_grouped_closure(self):
        # The charge-sector-decomposed exact DLA (blockwise brackets + batched
        # Gram-Schmidt) must agree with the sparse grouped closure at sizes
        # where both are exact: 24 at n=4, 343 at n=6.
        assert FermiHubbardHVA(n_sites=2, n_layers=1).compute_dla_dimension_charge_sector() == 24
        assert FermiHubbardHVA(n_sites=3, n_layers=1).compute_dla_dimension_charge_sector() == 343

    def test_generate_certified_returns_certified_instance(self):
        circuit = RandomKLocalFermionHamiltonian.generate_certified(
            n_modes=6, seed=7
        )
        certified, info = circuit.certify_full_dla()
        assert certified
        assert info["n_singles"] == 12


class TestQC_OWF:
    """Tests for Quantum-Computable One-Way Function."""

    def test_qc_owf_creation(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        owf = QuantumComputableOWF(circuit=circuit, security_param=4)
        assert owf.n == 4
        assert owf.n_qubits == 4

    def test_qc_owf_evaluate(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        owf = QuantumComputableOWF(circuit=circuit, security_param=4)

        x = np.array([1, 0, 1, 0], dtype=np.uint8)
        m = owf.evaluate(x)
        assert len(m) == 4
        assert all(b in [0, 1] for b in m)

    def test_qc_owf_evaluate_deterministic(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        owf = QuantumComputableOWF(circuit=circuit, security_param=4)

        x = np.array([1, 0, 1, 0], dtype=np.uint8)
        m1 = owf.evaluate_deterministic(x)
        m2 = owf.evaluate_deterministic(x)
        assert np.array_equal(m1, m2)

    def test_security_parameters(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        owf = QuantumComputableOWF(circuit=circuit, security_param=4)
        params = owf.get_security_parameters()
        assert params.classical_security_bits >= 0
        # Hubbard's DLA is provably symmetry-restricted (never full su(2^n)),
        # so quantum security must be honestly reported as not applicable.
        assert not params.quantum_security_applicable
        assert params.quantum_security_bits is None

    def test_security_parameters_quantum_applicable_for_full_su_circuit(self):
        circuit = RandomKLocalFermionHamiltonian(n_modes=5, n_layers=1, seed=1)
        owf = QuantumComputableOWF(circuit=circuit, security_param=5)
        params = owf.get_security_parameters()
        assert params.quantum_security_applicable
        assert params.quantum_security_bits == circuit.n_qubits // 2


class TestPRU:
    """Tests for Pseudorandom Unitary with Gauge-Robustness."""

    def test_pru_creation(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        pru = GaugeRobustPRU(circuit=circuit, key_length=128)
        assert pru.key_length == 128
        assert pru.n_qubits == 4

    def test_pru_sample_unitary(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        pru = GaugeRobustPRU(circuit=circuit, key_length=128)
        key = b"0" * 16
        U = pru.sample_unitary(key)
        assert U.shape == (16, 16)
        assert np.allclose(U @ U.conj().T, np.eye(16))

    def test_pru_apply(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        pru = GaugeRobustPRU(circuit=circuit, key_length=128)
        key = b"0" * 16
        state = np.zeros(16, dtype=complex)
        state[0] = 1.0
        output = pru.apply_unitary(key, state)
        assert len(output) == 16


class TestGaugeInvariance:
    """Tests for gauge invariance of DLA dimension and M₂."""

    def test_hubbard_gauge_invariance(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        validator = GaugeInvarianceValidator(circuit)
        state = circuit.get_reference_state()
        results = validator.validate(state)

        # DLA dimension should be invariant
        assert results["invariance"]["dla_dimension"]["invariant"]
        # ...and equal to the CORRECT grouped-generator value (24), not the
        # individual-Pauli-term value (60) that an earlier implementation
        # produced.
        assert results["dla_dimensions"]["jordan_wigner"] == 24

        # M₂ should be invariant (within numerical precision)
        assert results["invariance"]["m2"]["invariant"]

    def test_random_klocal_gauge_invariance(self):
        circuit = RandomKLocalFermionHamiltonian(n_modes=4, k_local=3, n_layers=1, seed=42)
        validator = GaugeInvarianceValidator(circuit)
        state = circuit.get_reference_state()
        results = validator.validate(state)

        # DLA dimension should be invariant
        assert results["invariance"]["dla_dimension"]["invariant"]


class TestSecurityEstimation:
    """Tests for security parameter estimation."""

    def test_estimate_security_parameters(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        state = circuit.get_reference_state()
        params = estimate_security_parameters(circuit, state)

        assert "classical_security_bits" in params
        assert "quantum_security_bits" in params
        assert params["classical_security_bits"] >= 0
        # Hubbard is provably symmetry-restricted: quantum security is None,
        # not a (misleadingly confident) number.
        assert not params["quantum_security_applicable"]
        assert params["quantum_security_bits"] is None

    def test_security_parameter_estimator(self):
        def factory(n_sites, n_layers):
            return FermiHubbardHVA(n_sites=n_sites, n_layers=n_layers)

        # n_sites=2 only (n=4): the correct Hubbard DLA uses the grouped-
        # generator closure, which is far more expensive at n=6+ (~50s) --
        # keep this unit test fast; scaling behavior is covered by the
        # notebook's DLAScalingAnalyzer section, not here.
        estimator = SecurityParameterEstimator(factory)
        results = estimator.estimate_for_sizes([2], 1)

        assert len(results) == 1
        assert all("classical_security_bits" in r for r in results)


class TestFactoryFunctions:
    """Tests for factory functions."""

    def test_generate_qc_owf_family_hubbard(self):
        owf = generate_qc_owf_family(
            CircuitFamily.FERMI_HUBBARD_HVA,
            n_sites=2,
            n_layers=1,
            security_param=4,
        )
        assert isinstance(owf, QuantumComputableOWF)

    def test_generate_qc_owf_family_random(self):
        owf = generate_qc_owf_family(
            CircuitFamily.RANDOM_K_LOCAL,
            n_sites=4,
            n_layers=1,
            security_param=4,
            k_local=3,
        )
        assert isinstance(owf, QuantumComputableOWF)

    def test_generate_gauge_robust_pru(self):
        pru = generate_gauge_robust_pru(
            CircuitFamily.FERMI_HUBBARD_HVA,
            n_sites=2,
            n_layers=1,
            key_length=128,
        )
        assert isinstance(pru, GaugeRobustPRU)

    def test_invalid_family(self):
        with pytest.raises(ValueError):
            generate_qc_owf_family(
                "invalid_family",
                n_sites=2,
                n_layers=1,
                security_param=4,
            )


class TestAnalysis:
    """Tests for circuit analysis functions."""

    def test_analyze_circuit_family(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        state = circuit.get_reference_state()
        analysis = analyze_circuit_family(circuit, state)

        assert "dla_dimension" in analysis
        assert analysis["dla_dimension"] == 24
        assert "m2_output" in analysis
        assert "is_full_su" in analysis
        assert not analysis["is_full_su"]
        assert "gauge_invariant_dla" in analysis
        assert "gauge_invariant_m2" in analysis
        assert analysis["symmetry_dla_upper_bound"] == 35

    def test_analyze_circuit_family_skip_gauge_invariance(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        state = circuit.get_reference_state()
        analysis = analyze_circuit_family(circuit, state, check_gauge_invariance=False)

        assert analysis["dla_dimension"] == 24
        assert analysis["gauge_invariance"] == {}
        assert analysis["gauge_invariant_dla"] is None
        assert analysis["gauge_invariant_m2"] is None


class TestPRF:
    """Tests for Pseudorandom Function."""

    def test_prf_creation(self):
        prf = PseudorandomFunction(seed=42)
        assert prf.key is not None

    def test_prf_evaluate(self):
        prf = PseudorandomFunction(seed=42)
        bits = prf.evaluate(b"test", 32)
        assert len(bits) == 32
        assert all(b in [0, 1] for b in bits)

    def test_prf_evaluate_to_params(self):
        prf = PseudorandomFunction(seed=42)
        params = prf.evaluate_to_params(b"test", 10)
        assert len(params) == 10
        assert all(0 <= p <= 2 * np.pi for p in params)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])