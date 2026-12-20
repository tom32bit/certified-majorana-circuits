"""
Test suite for Certified Majorana Circuits.

Tests cover:
- Fermion-to-qubit encodings (CAR validity, exact Clifford equivalence)
- Dynamical Lie algebra computation
- Stabilizer Rényi entropy (magic) computation
- Circuit families (Fermi-Hubbard HVA, Random k-local)
- Native (rebuilt-per-encoding) gauge invariance
- Fast Pauli kernels and uniform stabilizer states (exact 3-design)
- Certified universality (exact compilation from the DLA certificate)
- The collision identity / Pauli-mixing chain diagnostics
- The crypto layer (sampling family, XHOG and next-bit puzzles)
"""

from math import comb
import numpy as np
import pytest

from certified_majorana_circuits.core import (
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
from certified_majorana_circuits.circuits import (
    CircuitFamily,
    FermiHubbardHVA,
    RandomKLocalFermionHamiltonian,
    analyze_circuit_family,
)
from certified_majorana_circuits.validation import (
    GaugeInvarianceValidator,
    DLAScalingAnalyzer,
    M2ScalingAnalyzer,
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
        # Fenwick-tree BK: valid encoding with O(log n) maximum Majorana weight.
        for n in (4, 8, 16):
            enc = BravyiKitaevEncoding(n)
            assert enc.check_canonical_anticommutation()
            assert max(g.weight() for g in enc.majoranas()) <= int(np.ceil(np.log2(n))) + 1

    def test_parity_encoding(self):
        # The parity encoding must differ from Jordan-Wigner: g_{2j} = Z_{j-1} X_j...X_{n-1}, g_{2j+1} = Y_j X_{j+1}...X_{n-1}.
        n = 4
        enc = ParityEncoding(n)
        assert enc.majorana_to_pauli(0, 0).to_string() == "XXXX"
        assert enc.majorana_to_pauli(0, 1).to_string() == "YXXX"
        assert enc.majorana_to_pauli(2, 0).to_string() == "IZXX"
        assert enc.majorana_to_pauli(3, 1).to_string() == "IIIY"
        assert enc.check_canonical_anticommutation()

    def test_encoding_family(self):
        # BK lowers the MAXIMUM Majorana weight relative to JW (O(log n) vs n).
        family = EncodingFamily(8)
        jw = family.get(EncodingType.JORDAN_WIGNER)
        bk = family.get(EncodingType.BRAVYI_KITAEV)
        assert max(g.weight() for g in jw.majoranas()) == 8
        assert max(g.weight() for g in bk.majoranas()) < 8

    def test_all_encodings_satisfy_car(self):
        # Every encoding must satisfy the canonical anticommutation relations.
        for n in range(1, 11):
            for cls in (JordanWignerEncoding, ParityEncoding, BravyiKitaevEncoding, TernaryTreeEncoding):
                assert cls(n).check_canonical_anticommutation(), (cls.__name__, n)
        jw_strings = [g.to_string() for g in JordanWignerEncoding(6).majoranas()]
        for cls in (ParityEncoding, BravyiKitaevEncoding, TernaryTreeEncoding):
            assert [g.to_string() for g in cls(6).majoranas()] != jw_strings

    def test_ternary_tree_weight_is_logarithmic(self):
        for n in (4, 13, 40):
            enc = TernaryTreeEncoding(n)
            assert enc.check_canonical_anticommutation()
            assert max(g.weight() for g in enc.majoranas()) <= int(np.ceil(np.log(2 * n + 1) / np.log(3)))

    def test_gauge_equivalence_is_symplectic(self):
        family = EncodingFamily(6)
        for enc in EncodingType:
            ok, S = family.verify_gauge_equivalence(EncodingType.JORDAN_WIGNER, enc)
            assert ok and S is not None

    def test_cnot_network_conjugation_exact_with_signs(self):
        from certified_majorana_circuits.core import conjugate_pauli_by_cnot_network

        rng = np.random.default_rng(3)
        n = 4
        net = BravyiKitaevEncoding(n).get_cnot_network()
        C = clifford_unitary_from_cnot_network(n, net)
        for _ in range(20):
            P = PauliString(rng.integers(0, 2, n).astype(np.uint8), rng.integers(0, 2, n).astype(np.uint8),
                            phase=float(rng.choice([1.0, -1.0])))
            Q = conjugate_pauli_by_cnot_network(P, net)
            assert np.allclose(C @ P.to_matrix() @ C.conj().T, Q.to_matrix())

    def test_occupation_states_all_encodings(self):
        occ = [1, 0, 1, 1]
        for cls in (JordanWignerEncoding, ParityEncoding, BravyiKitaevEncoding, TernaryTreeEncoding):
            enc = cls(4)
            psi = enc.occupation_state(occ)
            for j, o in enumerate(occ):
                N = sum(c * p.to_matrix() for c, p in enc.number_operator_pauli_terms(j))
                assert np.allclose(N @ psi, o * psi)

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
        from certified_majorana_circuits.core.encodings import PauliString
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
        from certified_majorana_circuits.core.encodings import _pack_pauli
        singleton_sums = [{_pack_pauli(p): 1.0} for p in paulis]

        dim_general = compute_dla_dimension_from_pauli_sums(singleton_sums, 2)
        solver = SparseDLASolver(2)
        _, dim_fast = solver.compute_dla_pauli(paulis)

        assert dim_general == dim_fast == 15  # su(4)


class TestCliffordComposition:
    """Tests for CNOT-network symplectic composition."""

    def test_multi_gate_cnot_network_is_symplectic(self):
        # A Clifford built from a MULTI-gate CNOT network must satisfy
        # M^T Omega M = Omega (the defining property of Sp(2n, F2)), also for
        # networks with more than one gate (row operations must compose).
        n = 4
        network = [(0, 1), (1, 2), (2, 3)]
        clifford = CliffordUnitary.from_cnot_network(n, network)
        M = clifford.symplectic_matrix.astype(int)
        I = np.eye(n, dtype=int)
        Z = np.zeros((n, n), dtype=int)
        Omega = np.block([[Z, I], [I, Z]])
        assert np.array_equal((M.T @ Omega @ M) % 2, Omega)

    def test_clifford_conjugation_preserves_dla_dimension(self):
        # Encoding invariance via dense conjugation: dim(C g C^dagger) = dim(g)
        # for a genuinely multi-gate Clifford.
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
        # The true DLA (grouped generators: one PauliSum per
        # hopping bond / interaction site, matching one shared circuit
        # parameter each) is 24 at n=4 -- NOT 60, which is what you get by
        # treating each individual Pauli term as its own generator. Cross-checked against a dense closure of the same
        # grouped generators.
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1, t=1.0, U=4.0)
        assert circuit.compute_dla_dimension() == 24
        from certified_majorana_circuits.core import SparseDLASolver

        assert SparseDLASolver(4).compute_dla_pauli(circuit.build_generators())[1] == 60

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
        # A single odd degree k = 3 mod 4 stays within the monomials whose size
        # is 2 or 3 modulo 4: 2080 index sets at n = 6, and the bound is attained.
        circuit = RandomKLocalFermionHamiltonian(n_modes=6, k_local=3, n_layers=1, seed=42)
        is_su, dim = circuit.verify_dla_su()
        assert not is_su
        assert dim == sum(comb(12, d) for d in range(1, 13) if d % 4 in (2, 3)) == 2080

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

    def test_k_local_single_int(self):
        # A plain int is preserved verbatim for introspection.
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
    """Tests for the per-instance full-DLA certificate (Lemma 8 + harvest)."""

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
        assert len(T) == 30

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
        # Detourability (hypothesis of the canonical-path spectral-gap bound): every generator's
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


class TestGaugeInvariance:
    """Tests for gauge invariance of DLA dimension and M₂."""

    def test_hubbard_gauge_invariance(self):
        circuit = FermiHubbardHVA(n_sites=2, n_layers=1)
        validator = GaugeInvarianceValidator(circuit)
        state = circuit.get_reference_state()
        results = validator.validate(state)

        # DLA dimension should be invariant
        assert results["invariance"]["dla_dimension"]["invariant"]
        # ...and equal to the grouped-generator value (24), not the
        # individual-Pauli-term value (60).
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


class TestNativeGaugeInvariance:
    """Gauge invariance checked by rebuilding circuits natively in each encoding
    (not by conjugating one generator set, which is invariant by construction)."""

    ALL = [EncodingType.JORDAN_WIGNER, EncodingType.BRAVYI_KITAEV,
           EncodingType.PARITY, EncodingType.TERNARY_TREE]

    def test_hubbard_all_four_encodings(self):
        c = FermiHubbardHVA(n_sites=2, n_layers=2, U=8.0)
        res = c.verify_gauge_invariance(c.get_reference_state(), self.ALL)
        assert {v["dla_dim"] for v in res.values()} == {24}
        m2 = [v["m2"] for v in res.values()]
        assert max(m2) - min(m2) < 1e-12
        # Pauli weight is gauge-COVARIANT: it differs between the encodings.
        assert [res[e]["max_weight"] for e in self.ALL] == [2, 3, 4, 4]

    def test_random_majorana_all_four_encodings(self):
        c = RandomKLocalFermionHamiltonian(n_modes=5, n_layers=1, seed=3)
        res = c.verify_gauge_invariance(c.get_reference_state(), self.ALL)
        assert {v["dla_dim"] for v in res.values()} == {1023}
        m2 = [v["m2"] for v in res.values()]
        assert max(m2) - min(m2) < 1e-12

    def test_reference_must_be_occupation_eigenstate(self):
        c = FermiHubbardHVA(n_sites=2, n_layers=1)
        psi = np.ones(16, dtype=complex) / 4.0
        with pytest.raises(ValueError):
            c.verify_gauge_invariance(psi)


class TestFastPauliAndStabilizer:
    def test_fast_pauli_matches_dense(self):
        from certified_majorana_circuits.core import FastPauli, apply_rotation

        rng = np.random.default_rng(0)
        for n in (1, 3, 4):
            for _ in range(20):
                P = PauliString(rng.integers(0, 2, n).astype(np.uint8), rng.integers(0, 2, n).astype(np.uint8),
                                phase=complex([1, -1, 1j, -1j][rng.integers(4)]))
                psi = rng.normal(size=2 ** n) + 1j * rng.normal(size=2 ** n)
                assert np.allclose(FastPauli.from_pauli_string(P).apply(psi), P.to_matrix() @ psi)
            H = PauliString.from_string("XZY"[:n] if n <= 3 else "XZYI")
            phi = 0.7
            U = np.cos(phi) * np.eye(2 ** n) - 1j * np.sin(phi) * H.to_matrix()
            psi = rng.normal(size=2 ** n) + 0j
            assert np.allclose(apply_rotation(psi, FastPauli.from_pauli_string(H), phi), U @ psi)

    def test_stabilizer_parametrization_is_bijection(self):
        from certified_majorana_circuits.core import (enumerate_stabilizer_descriptions, num_stabilizer_states,
                                              stabilizer_statevector)

        for n in (1, 2, 3):
            states = [stabilizer_statevector(d) for d in enumerate_stabilizer_descriptions(n)]
            keys = set()
            for s in states:
                nz = np.flatnonzero(np.abs(s) > 1e-12)[0]
                keys.add(tuple(np.round(s * (abs(s[nz]) / s[nz]), 8).view(float)))
            assert len(states) == len(keys) == num_stabilizer_states(n)

    def test_stabilizer_states_exact_3_design_not_4_design(self):
        from certified_majorana_circuits.core import enumerate_stabilizer_descriptions, stabilizer_statevector

        for n in (2, 3):
            S = np.array([stabilizer_statevector(d) for d in enumerate_stabilizer_descriptions(n)])
            G = np.abs(S.conj() @ S.T) ** 2
            D = 2 ** n
            assert np.isclose((G ** 2).mean(), 2 / (D * (D + 1)))
            assert np.isclose((G ** 3).mean(), 6 / (D * (D + 1) * (D + 2)))
            assert not np.isclose((G ** 4).mean(), 24 / (D * (D + 1) * (D + 2) * (D + 3)))

    def test_random_stabilizer_sampler_support_dimensions(self):
        from certified_majorana_circuits.core import random_stabilizer_description, support_dimension_counts

        rng = np.random.default_rng(1)
        n = 3
        counts = np.array(support_dimension_counts(n), dtype=float)
        ks = np.bincount([random_stabilizer_description(n, rng).support_dimension for _ in range(6000)],
                         minlength=n + 1) / 6000
        assert np.max(np.abs(ks - counts / counts.sum())) < 0.03


class TestCertifiedUniversality:
    """The DLA certificate made constructive: exact compilation of rotations."""

    @staticmethod
    def _unitary(circuit, seq):
        d = 2 ** circuit.n_qubits
        gens = [p.to_matrix() for p in circuit.build_generators()]
        U = np.eye(d, dtype=complex)
        for g, phi in seq:
            U = (np.cos(phi) * np.eye(d) - 1j * np.sin(phi) * gens[g]) @ U
        return U

    def test_universality_certificate_and_exact_compilation(self):
        c = RandomKLocalFermionHamiltonian.generate_certified(n_modes=5, seed=1)
        ok, info = c.certify_universality()
        assert ok and info["max_gate_cost"] > 0
        d = 32
        rng = np.random.default_rng(4)
        targets = [1 << a for a in range(10)] + [0b11, 0b1100, 0b1111, (1 << 10) - 1]
        for mask in targets:
            alpha = float(rng.uniform(-3, 3))
            U = self._unitary(c, c.compile_majorana_rotation(mask, alpha))
            P = c._canonical_pauli(mask).to_matrix()
            assert np.allclose(U, np.cos(alpha) * np.eye(d) - 1j * np.sin(alpha) * P, rtol=0, atol=1e-12)

    def test_compile_arbitrary_pauli_rotation_and_layering(self):
        c = RandomKLocalFermionHamiltonian.generate_certified(n_modes=5, seed=1)
        for s in ("IIIIX", "ZIIIZ", "XYZII"):
            P = PauliString.from_string(s)
            seq = c.compile_pauli_rotation(P, np.pi / 8)
            U = self._unitary(c, seq)
            assert np.allclose(U, np.cos(np.pi / 8) * np.eye(32) - 1j * np.sin(np.pi / 8) * P.to_matrix(),
                               rtol=0, atol=1e-12)
            # every compiled angle lies on the 4-bit grid {k pi/8}
            assert all(np.isclose((phi / (np.pi / 8)) % 1, 0) or np.isclose((phi / (np.pi / 8)) % 1, 1)
                       for _, phi in seq)
            # packed layers reproduce the same unitary through the fast simulator
            angles = c.layered_angles(seq)
            psi = np.zeros(32, dtype=complex)
            psi[7] = 1.0
            assert np.allclose(c.apply_unit_phase_layers(psi, angles), U @ psi, rtol=0, atol=1e-12)

    def test_single_degree_family_not_universal(self):
        c = RandomKLocalFermionHamiltonian(n_modes=5, k_local=4, n_layers=1, seed=1)
        ok, _ = c.certify_universality()
        assert not ok


class TestCollisionIdentity:
    """E_phi[2^n sum p^2] = E_b[2^{dim(Lambda cap W_b Lambda)}] (native ensemble)."""

    def test_chain_equals_coin_enumeration_exactly(self):
        from certified_majorana_circuits.validation import collision_coin_enumeration, collision_exact_chain

        for n, seed in ((4, 1), (5, 2)):
            c = RandomKLocalFermionHamiltonian(n_modes=n, n_layers=1, seed=seed)
            assert abs(collision_exact_chain(c, 1) - collision_coin_enumeration(c, 1)) < 1e-12

    def test_chain_matches_statevector_monte_carlo(self):
        from certified_majorana_circuits.crypto import CertifiedSamplingFamily, collision_statistics
        from certified_majorana_circuits.validation import collision_exact_chain

        c = RandomKLocalFermionHamiltonian(n_modes=5, n_layers=1, seed=1)
        fam = CertifiedSamplingFamily(5, n_layers=1, stabilizer_input=False, output_mask=False, circuit=c)
        st = collision_statistics(fam, 1500, np.random.default_rng(5))
        exact = collision_exact_chain(c, 1)
        assert abs(st["collision_moment"] - exact) < 5 * st["collision_moment_stderr"] + 1e-3

    def test_transvection_monte_carlo_runs_beyond_statevector_sizes(self):
        from certified_majorana_circuits.validation import collision_transvection_mc

        c = RandomKLocalFermionHamiltonian(n_modes=12, n_layers=1, seed=1)
        r = collision_transvection_mc(c, 1, samples=10, rng=np.random.default_rng(2))
        assert r["mean"] >= 1.0 and sum(r["k_distribution"].values()) == pytest.approx(1.0)

    def test_spectrum_matches_recorded_values(self):
        from certified_majorana_circuits.validation import pauli_mixing_spectrum

        s = pauli_mixing_spectrum(RandomKLocalFermionHamiltonian(n_modes=5, n_layers=1, seed=1))
        assert s["lambda2_modulus"] == pytest.approx(0.526887, abs=1e-6)
        assert s["averaged_gap"] == pytest.approx(0.0255, abs=1e-4)
        assert s["singular_value_gap"] >= s["lemma_p_bound"]  # product-of-projections bound


class TestPuzzles:
    """Crypto layer: certified sampling family, XHOG and next-bit puzzles."""

    def test_clifford_angle_grid_rejected(self):
        from certified_majorana_circuits.crypto import CertifiedSamplingFamily

        with pytest.raises(ValueError):
            CertifiedSamplingFamily(5, angle_bits=3, seed=1)

    def test_three_bit_grid_is_clifford(self):
        # Why the rejection: every exp(-i k pi/4 P) maps Paulis to Paulis.
        c = RandomKLocalFermionHamiltonian.generate_certified(n_modes=5, seed=1)
        rng = np.random.default_rng(0)
        angles = 2 * np.pi * rng.integers(0, 8, size=(2, len(c.hamiltonian_terms))) / 8
        psi = np.zeros(32, dtype=complex)
        psi[0] = 1.0
        out = c.apply_unit_phase_layers(psi, angles)
        assert compute_m2(out, 5) < 1e-9
        angles16 = 2 * np.pi * rng.integers(0, 16, size=(2, len(c.hamiltonian_terms))) / 16
        assert compute_m2(c.apply_unit_phase_layers(psi, angles16), 5) > 0.5

    def test_stabilizer_input_family_has_haar_moments(self):
        from certified_majorana_circuits.crypto import CertifiedSamplingFamily, collision_statistics

        fam = CertifiedSamplingFamily(5, n_layers=1, seed=2)
        st = collision_statistics(fam, 400, np.random.default_rng(6))
        assert abs(st["collision_moment"] - st["haar_collision_moment"]) < 0.15
        assert st["anticoncentration_fraction"] >= st["paley_zygmund_lower_bound"]

    def test_xhog_honest_accepts_and_trivial_adversaries_reject(self):
        from certified_majorana_circuits.crypto import CertifiedSamplingFamily, XHOGPuzzle

        rng = np.random.default_rng(8)
        fam = CertifiedSamplingFamily(5, n_layers=1, seed=3)
        pz = XHOGPuzzle(fam, b=1.5)
        assert pz.correctness_error_bound() <= 2.0 ** -5
        assert pz.classical_soundness_threshold() == pytest.approx(1 / 1.5)  # paper, Theorem 33(ii)
        puzzle, key = pz.samp(rng)
        assert pz.ver(puzzle, key)
        assert not pz.ver(puzzle, rng.integers(0, 32, size=pz.k))  # uniform guessing scores ~1
        assert not pz.ver(puzzle, key[:-1])  # malformed key

    def test_xhog_required_k(self):
        from certified_majorana_circuits.crypto import XHOGPuzzle

        assert XHOGPuzzle.required_k(20, 1.5, 40) > XHOGPuzzle.required_k(20, 1.5, 20)
        with pytest.raises(ValueError):
            XHOGPuzzle.required_k(10, 2.5, 10)  # threshold above the honest mean

    def test_next_bit_puzzle_conditionals(self):
        from certified_majorana_circuits.crypto import CertifiedSamplingFamily, NextBitPuzzle

        rng = np.random.default_rng(9)
        nb = NextBitPuzzle(CertifiedSamplingFamily(5, n_layers=1, seed=3))
        for _ in range(5):
            puzzle, key = nb.samp(rng)
            q = nb.conditional_probability_one(puzzle)
            assert 0.0 <= q <= 1.0 and key in (0, 1)
        # the exact conditional sampler has (statistically) zero distance
        oracle = lambda pz: int(rng.random() < nb.conditional_probability_one(pz))
        assert nb.statistical_distance(oracle, 20, rng, repeats=64) < 0.15


class TestWorstToAverage:
    """Theorem 25 / Corollary 27 of the paper:
    every step of the worst-to-average-case reduction, checked exactly."""

    @staticmethod
    def _unitary(gates, n):
        from certified_majorana_circuits.core import apply_gates

        return np.array([apply_gates(np.eye(2 ** n)[b], gates, n) for b in range(2 ** n)]).T

    def test_stabilizer_preparation_circuit_is_exact(self):
        from certified_majorana_circuits.core import (
            apply_gates, enumerate_stabilizer_descriptions, invert_gates,
            random_stabilizer_description, stabilizer_preparation_circuit, stabilizer_statevector,
        )

        rng = np.random.default_rng(0)
        descs = list(enumerate_stabilizer_descriptions(2))  # all 60 states at n = 2
        descs += [random_stabilizer_description(n, rng) for n in (1, 3, 4, 5, 6) for _ in range(25)]
        for d in descs:
            zero = np.eye(2 ** d.n)[0]
            gates = stabilizer_preparation_circuit(d)
            psi = stabilizer_statevector(d)
            # exact INCLUDING the global phase, and the inverse circuit un-prepares it
            assert np.allclose(apply_gates(zero, gates, d.n), psi, rtol=0, atol=1e-12)
            assert np.allclose(apply_gates(psi, invert_gates(gates), d.n), zero, rtol=0, atol=1e-12)

    def test_clifford_t_rotation_forms_and_worst_case_circuit(self):
        from certified_majorana_circuits.core import (
            FastPauli, apply_gates, apply_rotation, ccz_gates, clifford_t_pauli_rotations,
            cubic_gap, cubic_phase_circuit,
        )

        n = 3
        for g in [("h", 1), ("s", 0), ("sdg", 2), ("t", 1), ("tdg", 0), ("x", 2), ("z", 1),
                  ("cz", 0, 2), ("cx", 2, 0), ("cx", 0, 1)]:
            rots = clifford_t_pauli_rotations(g, n)
            assert all(abs(a / (np.pi / 8) - round(a / (np.pi / 8))) < 1e-12 for _, a in rots)
            cols = []
            for b in range(2 ** n):
                psi = np.eye(2 ** n, dtype=complex)[b]
                for P, a in rots:
                    psi = apply_rotation(psi, FastPauli.from_pauli_string(P), a)
                cols.append(psi)
            A, B = np.array(cols).T, self._unitary([g], n)
            ph = A[np.unravel_index(np.argmax(abs(B)), B.shape)] / B[np.unravel_index(np.argmax(abs(B)), B.shape)]
            assert abs(abs(ph) - 1) < 1e-12 and np.allclose(A, ph * B, rtol=0, atol=1e-12)
        assert np.allclose(self._unitary(ccz_gates(2, 0, 1), 3), np.diag([1, 1, 1, 1, 1, 1, 1, -1]))
        rng = np.random.default_rng(1)
        for _ in range(4):
            k = 5
            cub = [tuple(int(v) for v in rng.choice(k, 3, replace=False)) for _ in range(3)]
            quad = [tuple(int(v) for v in rng.choice(k, 2, replace=False)) for _ in range(2)]
            lin = [int(rng.integers(k))]
            V = cubic_phase_circuit(k, cub, quad, lin)
            amp = apply_gates(np.eye(2 ** k)[0], V, k)[0]  # <0|V|0> = gap(f) / 2^k
            assert abs(amp - cubic_gap(k, cub, quad, lin) / 2 ** k) < 1e-12

    def test_hiding_property(self):
        from certified_majorana_circuits.crypto import CertifiedSamplingFamily
        from certified_majorana_circuits.crypto.puzzles import SamplingInstance

        fam = CertifiedSamplingFamily(5, n_layers=1, seed=3)
        rng = np.random.default_rng(2)
        inst = fam.sample_instance(rng)
        p = fam.output_distribution(inst)
        for x in rng.integers(0, 32, size=6):
            shifted = SamplingInstance(inst.stabilizer, inst.angles, inst.mask ^ int(x))
            assert abs(p[int(x)] - fam.output_distribution(shifted)[0]) < 1e-14

    def test_embedding_of_a_sharp_p_hard_instance(self):
        """X^a U(theta*) |s> = e^{i phi} V |0> on a certified n = 5 instance, for a
        random stabilizer input and mask, with V computing gap(f) of a cubic f."""
        from certified_majorana_circuits.core import apply_gates, cubic_gap, cubic_phase_circuit, random_stabilizer_description
        from certified_majorana_circuits.crypto import CertifiedSamplingFamily
        from certified_majorana_circuits.crypto.puzzles import SamplingInstance
        from certified_majorana_circuits.crypto.worst_to_average import embed_worst_case, reduce_angle

        c = RandomKLocalFermionHamiltonian.generate_certified(n_modes=5, seed=1)
        rng = np.random.default_rng(7)
        cub, quad, lin = [(0, 1, 2), (1, 2, 3)], [(0, 3)], [2]
        V = cubic_phase_circuit(4, cub, quad, lin)
        desc, a = random_stabilizer_description(5, rng), int(rng.integers(32))
        theta = embed_worst_case(c, V, desc, a)
        assert np.all(np.abs(reduce_angle(theta)) <= np.pi / 2 + 1e-12)  # hence |u*| <= 1
        fam = CertifiedSamplingFamily(5, n_layers=theta.shape[0], circuit=c)
        out = fam.output_state(SamplingInstance(desc, theta, a))
        target = apply_gates(np.eye(32)[0], V, 5)
        k = int(np.argmax(abs(target)))
        assert np.allclose(out, out[k] / target[k] * target, rtol=0, atol=1e-12)
        assert abs(abs(out[0]) ** 2 - (cubic_gap(4, cub, quad, lin) / 16) ** 2) < 1e-10
        with pytest.raises(ValueError):
            embed_worst_case(c, V, desc, a, n_layers=theta.shape[0] - 1)

    def test_rational_path_identity_and_exact_degree(self):
        from fractions import Fraction

        from certified_majorana_circuits.core import random_stabilizer_description, stabilizer_statevector
        from certified_majorana_circuits.crypto.worst_to_average import ExactRotationPath, RotationPath, angle_from_cayley

        c = RandomKLocalFermionHamiltonian.generate_certified(n_modes=5, seed=1)
        rng = np.random.default_rng(3)
        gens = c.fast_generators()
        desc = random_stabilizer_description(5, rng)
        sub = [gens[i] for i in rng.choice(len(gens), 6)]
        path = RotationPath(sub, stabilizer_statevector(desc), 9, rng.uniform(0, 2 * np.pi, 6), rng.standard_cauchy(6))
        for t in (0.0, 0.25, 0.8, 1.0):
            assert abs(path.probability(t) - path.probability_direct(t)) < 1e-12
        # exact: Q(t) has degree <= 4M, i.e. its (4M+1)-th finite difference vanishes identically
        M = 3
        us = [Fraction(int(v), 64) for v in rng.integers(-64, 65, M)]
        ur = [Fraction(int(v), 16) for v in rng.integers(-400, 400, M)]
        ep = ExactRotationPath(sub[:M], desc, 5, 9, us, ur)
        vals = [ep.numerator(Fraction(i, 5)) for i in range(4 * M + 2)]
        for _ in range(4 * M + 1):
            vals = [b - a for a, b in zip(vals, vals[1:])]
        assert vals == [0]
        # exact rational p(t) agrees with floating-point simulation at the same angles
        for t in (Fraction(0), Fraction(2, 3), Fraction(1)):
            ang = angle_from_cayley(np.array([float(v) for v in ep.u(t)]))
            flt = RotationPath(sub[:M], stabilizer_statevector(desc), 9, ang, np.zeros(M)).probability_direct(0.0)
            assert abs(float(ep.probability(t)) - flt) < 1e-12

    def test_cauchy_closeness(self):
        from scipy.integrate import quad

        from certified_majorana_circuits.crypto.worst_to_average import (
            cauchy_kl, cauchy_tv_numeric, path_tv_bound, simple_path_tv_bound,
        )

        # theta ~ U[0, 2 pi)  <=>  u = tan(theta/2) ~ standard Cauchy (quantile check)
        rng = np.random.default_rng(4)
        u = np.tan(rng.uniform(0, 2 * np.pi, 200000) / 2)
        qs = np.array([0.1, 0.25, 0.5, 0.75, 0.9])
        assert np.allclose(np.quantile(u, qs), np.tan(np.pi * (qs - 0.5)), atol=0.03)
        for mu, g in [(0.3, 0.8), (-0.45, 0.6), (0.0, 0.97)]:
            def kl_integrand(phi, mu=mu, g=g):
                x = np.tan(phi)
                f1, f2 = g / (np.pi * (g * g + (x - mu) ** 2)), 1 / (np.pi * (1 + x * x))
                return f1 * np.log(f1 / f2) / np.cos(phi) ** 2
            kl_num = quad(kl_integrand, -np.pi / 2, np.pi / 2, limit=500)[0]
            assert abs(kl_num - cauchy_kl(mu, g)) < 1e-9
            assert cauchy_tv_numeric(mu, g) <= np.sqrt(cauchy_kl(mu, g) / 2) + 1e-12  # Pinsker
        for t in (0.5, 0.8, 0.99, 1.0):
            ustar = rng.uniform(-1, 1, 50)
            assert path_tv_bound(ustar, t) <= simple_path_tv_bound(50, t) + 1e-12

    def test_berlekamp_welch_exact(self):
        from fractions import Fraction

        from certified_majorana_circuits.crypto.worst_to_average import berlekamp_welch, exact_decode_at

        rng = np.random.default_rng(5)
        d, e = 12, 6
        coef = [Fraction(int(v), int(w)) for v, w in zip(rng.integers(-99, 99, d + 1), rng.integers(1, 9, d + 1))]
        xs = [Fraction(i, 4) for i in range(d + 2 * e + 1)]
        ys = [sum(c * x ** j for j, c in enumerate(coef)) for x in xs]
        bad = rng.choice(len(xs), e, replace=False)
        for b in bad:
            ys[b] += Fraction(int(rng.integers(1, 50)), 3)
        assert berlekamp_welch(xs, ys, d, e) == coef
        P = 2 ** 127 - 1
        assert berlekamp_welch(xs, ys, d, e, modulus=P) == [c.numerator * pow(c.denominator, -1, P) % P for c in coef]
        x0 = Fraction(-7, 3)  # exact evaluation off the sample set (small-prime decode + exact verification)
        assert exact_decode_at(xs, ys, d, e, x0) == sum(c * x0 ** j for j, c in enumerate(coef))
        good = [i for i in range(len(xs)) if i not in bad]
        ys[good[0]] += 1  # e + 1 errors: beyond the decoding radius
        assert berlekamp_welch(xs, ys, d, e) != coef
        assert exact_decode_at(xs, ys, d, e, x0) != sum(c * x0 ** j for j, c in enumerate(coef))

    def test_end_to_end_exact_recovery_through_a_corrupted_oracle(self):
        from fractions import Fraction

        from certified_majorana_circuits.core import random_stabilizer_description, stabilizer_statevector
        from certified_majorana_circuits.crypto.worst_to_average import (
            CorruptedExactOracle, ExactRotationPath, RotationPath, angle_from_cayley, recover_probability_exact,
        )

        c = RandomKLocalFermionHamiltonian.generate_certified(n_modes=5, seed=1)
        rng = np.random.default_rng(6)
        gens = c.fast_generators()
        M = 5
        sub = [gens[i] for i in rng.choice(len(gens), M)]
        desc, a = random_stabilizer_description(5, rng), int(rng.integers(32))
        ustar = [Fraction(int(v), 1024) for v in rng.integers(-1024, 1025, M)]   # |u*| <= 1
        ur = [Fraction(int(round(v * 1024)), 1024) for v in np.clip(rng.standard_cauchy(M), -1e6, 1e6)]
        path = ExactRotationPath(sub, desc, 5, a, ustar, ur)  # output 0^n with mask a -> index a
        oracle = CorruptedExactOracle(path, error_rate=0.2, seed=11)
        e = 9
        got = recover_probability_exact(path, oracle, n_points=4 * M + 2 * e + 1, max_errors=e)
        assert 0 < oracle.corrupted <= e
        assert got == path.probability(0)  # exact rational equality
        flt = RotationPath(sub, stabilizer_statevector(desc), a,
                           angle_from_cayley(np.array([float(v) for v in ustar])), np.zeros(M))
        assert abs(float(got) - flt.probability_direct(0.0)) < 1e-12

    def test_reduction_parameters(self):
        from certified_majorana_circuits.crypto.worst_to_average import (
            exact_reduction_parameters, robust_reduction_parameters,
        )

        for M in (1, 7, 1000):
            for beta in (4, 8, 100):
                prm = exact_reduction_parameters(M, beta)
                assert prm["trial_success_bound"] >= 0.5 + 1 / beta
                assert prm["points"] >= prm["degree"] + 2 * prm["max_errors"] + 1
        for beta in (4, 5, 8, 100, 10 ** 4):
            for M in (3, 15, 100, 10 ** 4, 10 ** 6, 10 ** 9):
                r = robust_reduction_parameters(M, beta)
                assert r["trial_success_bound"] >= 0.5 + 0.5 / beta
                assert r["amplification_bits"] <= r["closed_form_bits"] - 1  # one bit for the floor in nu

    def test_linear_programming_decoder_error_bound(self):
        """Lemma 26: the constraints are feasible in the presence of outliers, and
        |N(1) - P(1)|, maximised exactly over ALL solutions, obeys the bound."""
        import math
        import random
        from fractions import Fraction as Q

        def simplex_max(A, b, c):
            """max c.z subject to A z <= b, z free, with b >= 0 (Bland's rule, exact)."""
            m, n = len(A), len(A[0])
            T = [[*row, *[-v for v in row], *[Q(int(i == j)) for j in range(m)], b[i]] for i, row in enumerate(A)]
            z = [*[-v for v in c], *c, *[Q(0)] * (m + 1)]
            basis = [2 * n + i for i in range(m)]
            while True:
                col = next((j for j in range(2 * n + m) if z[j] < 0), None)
                if col is None:
                    return z[-1]
                r = min((i for i in range(m) if T[i][col] > 0), key=lambda i: (T[i][-1] / T[i][col], basis[i]))
                pivot = T[r][col]
                T[r] = [v / pivot for v in T[r]]
                for i in range(m):
                    if i != r and T[i][col] != 0:
                        f = T[i][col]
                        T[i] = [a - f * p for a, p in zip(T[i], T[r])]
                f = z[col]
                z = [a - f * p for a, p in zip(z, T[r])]
                basis[r] = col

        def ev(p, x):
            return sum((c * x ** j for j, c in enumerate(p)), Q(0))

        def mul(p, q):
            r = [Q(0)] * (len(p) + len(q) - 1)
            for i, a in enumerate(p):
                for j, b in enumerate(q):
                    r[i + j] += a * b
            return r

        rnd = random.Random(3)
        for d, e, Delta in ((2, 1, Q(1, 4)), (2, 2, Q(1, 10)), (4, 2, Q(1, 8))):
            K, w, sigma = d + 2 * e + 1, d + e, Q(1, 10 ** 6)
            xs = [i * Delta / K for i in range(1, K + 1)]
            lam = (Delta / (1 - Delta)) ** e
            for n_bad in (e, e - 1):
                P = [Q(rnd.randint(-50, 50), 10) for _ in range(d + 1)]
                bad = rnd.sample(range(K), n_bad)
                ys = [ev(P, x) + sigma * rnd.choice([-1, 1]) for x in xs]
                for i in bad:
                    ys[i] = Q(rnd.randint(-100, 100))
                E = [Q(0)] * (e - n_bad) + [Q(1)]
                for i in bad:
                    E = mul(E, [-xs[i] / (1 - xs[i]), 1 / (1 - xs[i])])
                N = mul(E, P)
                assert ev(E, Q(1)) == 1 and len(E) == e + 1 and len(N) == w + 1
                assert all(abs(ev(E, x)) <= lam for x in xs)
                assert all(abs(ev(N, x) - y * ev(E, x)) <= sigma * lam for x, y in zip(xs, ys))
                # variables: change of E in the basis x^j - 1 (keeps E(1) = 1), change of N
                A, b = [], []
                for x, y in zip(xs, ys):
                    dE = [x ** j - 1 for j in range(1, e + 1)]
                    for row, off, size in (
                        (dE + [Q(0)] * (w + 1), ev(E, x), lam),
                        ([-y * v for v in dE] + [x ** j for j in range(w + 1)], ev(N, x) - y * ev(E, x), sigma * lam),
                    ):
                        A += [[v / size for v in row], [-v / size for v in row]]
                        b += [1 - off / size, 1 + off / size]
                c = [Q(0)] * e + [Q(1)] * (w + 1)
                worst = max(simplex_max(A, b, c), simplex_max(A, b, [-v for v in c]))
                assert 0 < worst <= 2 * sigma * lam * (2 * K / Delta) ** w / math.factorial(w)


class TestAttacks:
    """Classical attack study (paper, Section VIII): cost models, decay laws and
    Proposition 39."""

    def test_extent_formula_matches_l1_minimisation(self):
        from scipy.optimize import minimize

        from certified_majorana_circuits.crypto.attacks import rotation_extent

        s2 = np.sqrt(2)
        stabs = [np.array(v, complex) for v in ([1, 0], [0, 1], [1 / s2, 1 / s2], [1 / s2, -1 / s2],
                                                [1 / s2, 1j / s2], [1 / s2, -1j / s2])]
        rng = np.random.default_rng(0)
        for phi in (np.pi / 8, np.pi / 4, np.pi / 3):
            psi = np.array([1, np.exp(1j * phi)]) / s2  # magic state of R(phi) ~ exp(-i (phi/2) Z)
            cons = [{"type": "ineq", "fun": (lambda v, f=f: 1 - abs(np.vdot(f, v[:2] + 1j * v[2:])) ** 2)}
                    for f in stabs]
            best = 0.0  # dual of the l1 problem: xi = (max Re<y|psi> s.t. |<phi_j|y>| <= 1)^2
            for _ in range(20):
                r = minimize(lambda v: -np.real(np.vdot(v[:2] + 1j * v[2:], psi)), rng.normal(size=4),
                             constraints=cons, method="SLSQP", options={"maxiter": 500, "ftol": 1e-12})
                if r.success and all(c["fun"](r.x) > -1e-9 for c in cons):
                    best = max(best, -r.fun)
            assert abs(best ** 2 - rotation_extent(phi / 2)) < 1e-6
        assert np.allclose(rotation_extent(np.arange(8) * np.pi / 4), 1.0)  # Clifford angles

    def test_fourier_identity_and_exact_two_design(self):
        from certified_majorana_circuits.core import enumerate_stabilizer_descriptions, stabilizer_statevector
        from certified_majorana_circuits.crypto.attacks import fourier_coefficients, xeb_score
        from certified_majorana_circuits.utils.helpers import haar_random_unitary

        rng = np.random.default_rng(1)
        p, q = rng.random(32), rng.random(32)
        p, q = p / p.sum(), q / q.sum()
        assert abs(xeb_score(p, q) - np.dot(fourier_coefficients(q), fourier_coefficients(p))) < 1e-12
        # key step of Proposition 39: E_s[p_hat(S)^2] = 1/(2^n + 1) exactly, for any fixed V
        V = haar_random_unitary(3, seed=3)
        descs = enumerate_stabilizer_descriptions(3)
        acc = sum(fourier_coefficients(np.abs(V @ stabilizer_statevector(d)) ** 2) ** 2 for d in descs) / len(descs)
        assert np.allclose(acc[1:], 1 / 9, rtol=0, atol=1e-12)

    def test_low_degree_spoofers_obey_proposition_fs(self):
        from certified_majorana_circuits.crypto import CertifiedSamplingFamily
        from certified_majorana_circuits.crypto.attacks import (
            fourier_coefficients, low_degree_sampler, low_degree_spoofing_bound, marginal_product, xeb_score,
        )

        fam = CertifiedSamplingFamily(6, n_layers=1, seed=3)
        rng = np.random.default_rng(2)
        adv = {1: [], 2: []}
        for _ in range(10):
            p = fam.output_distribution(fam.sample_instance(rng))
            for k in (1, 2):
                q = low_degree_sampler(p, 6, k)
                assert q.min() >= -1e-15 and abs(q.sum() - 1) < 1e-12
                deg = np.array([bin(S).count("1") for S in range(64)])
                assert np.allclose(fourier_coefficients(q)[deg > k], 0, rtol=0, atol=1e-12)
                adv[k].append(xeb_score(p, q) - 1)
            assert xeb_score(p, marginal_product(p, 6)) < 1.5
        for k in (1, 2):
            assert np.mean(adv[k]) <= low_degree_spoofing_bound(6, k)

    def test_cut_masks_match_jw_formula(self):
        from certified_majorana_circuits.crypto import CertifiedSamplingFamily
        from certified_majorana_circuits.crypto.attacks import cut_masks, jw_kept_fraction

        for n in (6, 7, 8):
            fam = CertifiedSamplingFamily(n, n_layers=1, seed=3)
            for cut in range(1, n):
                a, b = cut_masks(fam.paulis, n, cut)
                assert abs(np.mean(a | b) - jw_kept_fraction(n, cut)) < 1e-12

    def test_decay_laws_match_emulation(self):
        from certified_majorana_circuits.crypto import CertifiedSamplingFamily
        from certified_majorana_circuits.crypto.attacks import run_attack_suite

        fam = CertifiedSamplingFamily(6, n_layers=1, seed=3)
        rng = np.random.default_rng(3)
        M = fam.m
        keeps, sines = (0, M // 4, M // 2), (M // 2,)
        rows = [run_attack_suite(fam, fam.sample_instance(rng), keeps=keeps, sines=sines) for _ in range(100)]
        mean = {k: np.mean([r[k] for r in rows]) for k in rows[0]}
        for key in [f"round_{t}" for t in keeps] + [f"path_{w}" for w in sines]:
            F, Fp = mean["F_" + key], mean["Fpred_" + key]
            if Fp >= 0.1:
                assert abs(F - Fp) <= 0.15 * Fp, (key, F, Fp)
            assert abs(mean[key] - (1 + F)) < 0.35  # sampling attacker: score ~ 1 + F for scrambled outputs
        assert mean["honest"] > 1.8 and mean["omission"] < 1.3 and mean["patch"] < 1.3

    def test_attack_costs_exceed_exact_simulation(self):
        from certified_majorana_circuits.crypto.attacks import attack_cost_table, near_clifford_cost_to_fidelity

        row = attack_cost_table(20, rng=np.random.default_rng(4))
        assert row["M"] == 5985
        assert row["near_clifford_log2_cost"] > 10 * row["statevector_log2_ops"]
        assert row["path_truncation_log2_cost"] > row["M"] / 2
        assert row["omission_log2_fidelity"] < -row["M"] / 2
        assert row["honest_2q_gates_ternary_tree"] < row["honest_2q_gates_jw"]
        plan = near_clifford_cost_to_fidelity(np.random.default_rng(5).uniform(0, 2 * np.pi, 300), 0.5)
        assert plan["log2_fidelity"] >= -1 and plan["rounded"] + plan["kept"] == 300
        assert row["near_clifford_log2_cost_q4"] > 10 * row["statevector_log2_ops"]
        assert row["gaussian_two_term_log2_cost"] > row["near_clifford_log2_cost"]

    def test_gaussian_rounding_and_two_term_cost(self):
        from certified_majorana_circuits.crypto.attacks import (
            GAUSSIAN_STEP, gaussian_two_term_cost_bits, rotation_extent, rounding_offsets,
        )

        th = np.random.default_rng(6).uniform(0, 2 * np.pi, 200000)
        d = rounding_offsets(th, GAUSSIAN_STEP)
        assert np.all(np.abs(d) <= np.pi / 4 + 1e-12)
        # per-gate fidelity loss of Gaussian rounding: E[log2 cos^2 d] = -0.317 (Clifford: -0.075)
        assert abs(np.mean(np.log2(np.cos(d) ** 2)) + 0.3174) < 0.01
        assert abs(np.mean(np.log2(np.cos(rounding_offsets(th)) ** 2)) + 0.0753) < 0.005
        # the natural two-term Gaussian decomposition costs more than the stabilizer extent, gate by gate
        per_gate = np.log2(1 + np.abs(np.sin(2 * th)))
        assert np.all(per_gate >= np.log2(rotation_extent(th)) - 1e-12)
        assert abs(gaussian_two_term_cost_bits(th) / th.size - 0.6825) < 0.01

    def test_q4_grid_near_clifford_law(self):
        from certified_majorana_circuits.crypto import CertifiedSamplingFamily
        from certified_majorana_circuits.crypto.attacks import rounding_offsets, run_attack_suite

        fam = CertifiedSamplingFamily(6, n_layers=1, seed=3, angle_bits=4)
        rng = np.random.default_rng(7)
        F, Fp = [], []
        for _ in range(8):
            inst = fam.sample_instance(rng)
            d = np.abs(rounding_offsets(np.asarray(inst.angles).reshape(-1)))
            assert np.all((d < 1e-12) | (np.abs(d - np.pi / 8) < 1e-12))  # Clifford or T-like
            nT = int(np.sum(d > 1e-9))
            r = run_attack_suite(fam, inst, keeps=(nT // 2, nT))
            assert abs(r[f"F_round_{nT}"] - 1) < 1e-9  # all T-like gates kept: exact
            assert abs(r[f"cost_round_{nT}"] - nT * np.log2(1 / np.cos(np.pi / 8) ** 2)) < 1e-9
            F.append(r[f"F_round_{nT // 2}"])
            Fp.append(r[f"Fpred_round_{nT // 2}"])
        assert abs(np.mean(F) - np.mean(Fp)) <= 0.25 * np.mean(Fp)

    def test_tensor_network_amplitude(self):
        ctg = pytest.importorskip("cotengra")
        from certified_majorana_circuits.crypto import CertifiedSamplingFamily
        from certified_majorana_circuits.crypto.attacks import circuit_tensor_network

        rng = np.random.default_rng(8)
        for n in (5, 6):
            fam = CertifiedSamplingFamily(n, n_layers=1, seed=3)
            inst = fam.sample_instance(rng)
            x = int(rng.integers(2 ** n))
            inputs, output, size_dict, arrays = circuit_tensor_network(fam, inst, x)
            tree = ctg.array_contract_tree(inputs, output, size_dict, optimize="greedy")
            assert abs(complex(tree.contract(arrays)) - fam.output_state(inst)[x]) < 1e-12

    # --- post-selection, full-support samplers and propagation surrogates -----

    def test_jw_mean_weight_matches_generators(self):
        from certified_majorana_circuits.crypto import CertifiedSamplingFamily
        from certified_majorana_circuits.crypto.attacks import jw_mean_weight

        for n in (6, 8, 10):
            fam = CertifiedSamplingFamily(n, n_layers=1, seed=3)
            exact = np.mean([bin(P.x | P.z).count("1") for P in fam.paulis])
            assert abs(exact - jw_mean_weight(n)) < 1e-12

    def test_full_support_sampler_escapes_proposition_fs(self):
        """Scope of Proposition 39: the sign sampler uses only the n one-body
        correlators but outputs a point mass (full Fourier support); at n = 6
        it beats the singleton Proposition 39 bound by ~9 standard errors."""
        from certified_majorana_circuits.crypto import CertifiedSamplingFamily
        from certified_majorana_circuits.crypto.attacks import harmonic_number, low_degree_spoofing_bound, sign_string

        fam = CertifiedSamplingFamily(6, n_layers=1, seed=3)
        rng = np.random.default_rng(11)
        P = [fam.output_distribution(fam.sample_instance(rng)) for _ in range(4000)]
        sign = [64 * p[sign_string(p, 6)] for p in P]
        se = np.std(sign) / np.sqrt(len(sign))
        assert np.mean(sign) > 1 + low_degree_spoofing_bound(6, 1) + 5 * se
        # exact simulation + post-selection scores H_{2^n} ~ n ln 2 + gamma, not ~2
        assert abs(np.mean([64 * p.max() for p in P]) - harmonic_number(64)) < 0.15

    def test_post_selection_and_lp_optimum(self):
        from certified_majorana_circuits.crypto import CertifiedSamplingFamily
        from certified_majorana_circuits.crypto.attacks import (
            fourier_coefficients, low_degree_spoofing_bound, run_attack_suite,
        )

        fam = CertifiedSamplingFamily(6, n_layers=1, seed=3)
        rng = np.random.default_rng(12)
        t = fam.m // 2
        rows = []
        for _ in range(16):
            inst = fam.sample_instance(rng)
            r = run_attack_suite(fam, inst, keeps=(t,), lp=True)
            ph = fourier_coefficients(fam.output_distribution(inst))
            deg = np.array([bin(S).count("1") for S in range(64)])
            for k in (1, 2):
                # LP optimum dominates the implemented degree-<=k sampler, and obeys the pointwise bound
                assert r[f"lp_low_degree_{k}"] >= r[f"low_degree_{k}"] - 1e-9
                assert r[f"lp_low_degree_{k}"] <= 1 + np.sum(np.abs(ph[(deg >= 1) & (deg <= k)])) + 1e-9
            rows.append(r)
        mean = {k: np.mean([r[k] for r in rows]) for k in rows[0]}
        # post-selecting on the same near-Clifford state scores far above sampling from it
        assert mean[f"ps_round_{t}"] > mean[f"round_{t}"] + 1.0
        for k in (1, 2):
            assert mean[f"lp_low_degree_{k}"] - 1 <= low_degree_spoofing_bound(6, k)

    def test_post_selection_cost_table(self):
        from certified_majorana_circuits.crypto.attacks import attack_cost_table, post_selection_fraction

        row = attack_cost_table(60, rng=np.random.default_rng(4))
        assert abs(post_selection_fraction(60) - 0.5 / (60 * np.log(2) + 0.5772156649 - 1)) < 1e-12
        assert row["k_lambda64"] == 2130
        assert abs(row["exact_argmax_log2_ops_lambda64"] - 86.69) < 0.01  # not 2^92 (sampling: 92.05)
        assert abs(row["exact_sampling_log2_ops_lambda64"] - 92.05) < 0.01
        row = attack_cost_table(100, rng=np.random.default_rng(4))
        assert row["exact_argmax_log2_ops_lambda128"] > 128  # 128-bit security needs n ~ 100

    def test_heisenberg_weight_profile(self):
        """Majorana/Pauli propagation (Remark 41): the Majorana-length table is a
        bijection onto all Pauli strings, zero angles give O_S = Z_S (length 2|S|),
        weights sum to 1, and one layer at n = 8 already puts the Haar fraction of
        weight on short monomials."""
        from math import comb

        from certified_majorana_circuits.crypto import CertifiedSamplingFamily
        from certified_majorana_circuits.crypto.attacks import heisenberg_weight_profile, majorana_length_table
        from certified_majorana_circuits.crypto.puzzles import SamplingInstance

        fam = CertifiedSamplingFamily(6, n_layers=1, seed=3)
        tab = majorana_length_table(fam)
        assert np.array_equal(np.bincount(tab), [comb(12, j) for j in range(13)])
        zero = SamplingInstance(None, np.zeros((1, fam.m)), 0)
        for S, length, weight in ((0b100000, 2, 1), (0b000011, 4, 2), (0b101010, 6, 3)):
            pr = heisenberg_weight_profile(fam, zero, S, tab)
            assert abs(pr["by_length"][length] - 1) < 1e-12 and abs(pr["by_weight"][weight] - 1) < 1e-12
        fam8 = CertifiedSamplingFamily(8, n_layers=1, seed=3)
        tab8 = majorana_length_table(fam8)
        rng = np.random.default_rng(9)
        w4, haar4 = [], None
        for _ in range(3):
            pr = heisenberg_weight_profile(fam8, fam8.sample_instance(rng), 1 << int(rng.integers(8)), tab8)
            assert abs(pr["total"] - 1) < 1e-9
            w4.append(pr["by_length"][:5].sum())
            haar4 = pr["count_length"][:5].sum() / (4 ** 8 - 1)
        assert 0.7 * haar4 < np.mean(w4) < 1.3 * haar4


class TestCostBoundedCertificate:
    """The certificate also bounds exact compile costs (paper, Definition 12)."""

    def test_cost_bound_rejects_expensive_instances(self):
        R = RandomKLocalFermionHamiltonian
        good = R(n_modes=5, n_layers=1, seed=1)
        ok, info = good.certify_compilation_cost()
        assert ok and info["max_cost"] == 639 and info["cost_bound"] == 8 * 5 ** 4
        bad = R(n_modes=5, n_layers=1, seed=15)  # passes the full-DLA certificate ...
        assert bad.certify_full_dla()[0]
        ok, info = bad.certify_compilation_cost()  # ... but one Pauli rotation costs ~1.8e6
        assert not ok and info["max_cost"] > 1e6
        # instance generation skips it: seed 15 -> next acceptable seed
        assert R.generate_certified(n_modes=5, seed=15).seed != 15
        assert R.generate_certified(n_modes=5, seed=15, cost_bound=None).seed == 15

    def test_compiled_gate_cost_within_bound(self):
        from certified_majorana_circuits.core import cubic_phase_circuit

        c = RandomKLocalFermionHamiltonian.generate_certified(n_modes=6, seed=1)
        bound = c.compilation_cost_profile()["max_cost"]
        for g in cubic_phase_circuit(4, [(0, 1, 2)], [(0, 3)], [2]) + [("cx", 0, 5), ("x", 4)]:
            assert len(c.compile_gates([g])) <= 9 * bound  # each gate: <= 9 Pauli rotations


    def test_deterministic_generation(self):
        """Corollary 15: no flavour is random, every direct edge exists, and the
        instance passes within the bound 392 n of Lemma 14."""
        import itertools

        n = 17
        c = RandomKLocalFermionHamiltonian.generate_deterministic(n)
        buckets = {}
        for s, m in c._majorana_meta:
            if len(s) == 3:
                for i in range(2 * n):
                    if m >> i & 1:
                        buckets.setdefault(m ^ (1 << i), []).append(1 << i)
        edges = {a | b for lst in buckets.values() for a, b in itertools.combinations(lst, 2)}
        assert len(edges) == 4 * comb(n, 2)
        ok, info = c.certify_compilation_cost()
        assert ok and info["max_single_cost"] <= 15 and info["max_cost"] <= 392 * n <= info["cost_bound"]
        again = RandomKLocalFermionHamiltonian.generate_deterministic(n)
        assert again._majorana_meta == c._majorana_meta

    def test_seed_one_passes_up_to_sixteen_modes(self):
        for n in range(5, 17):
            assert RandomKLocalFermionHamiltonian(n_modes=n, n_layers=1, seed=1).certify_compilation_cost()[0]

    def test_certificate_does_not_depend_on_the_gate_order(self):
        c = RandomKLocalFermionHamiltonian(n_modes=6, n_layers=1, seed=1)
        d = RandomKLocalFermionHamiltonian(n_modes=6, n_layers=1, seed=1, _draws=sorted(c._draws))
        assert [s for s, _ in c._majorana_meta] != [s for s, _ in d._majorana_meta]
        assert c.compilation_cost_profile() == d.compilation_cost_profile()


class TestProofChecks:
    """Machine checks of proof steps (paper, Appendix C): executable
    substitutes for steps a referee would otherwise check by hand."""

    @staticmethod
    def _c1_reduction(n, k, B, c, seed, shift_mask=True):
        """Exact expectations for Theorem 33(ii) on a mask-invariant family
        {(base state i, mask a)} with an ARBITRARY randomized adversary; the
        reduction outputs p_hat = c 2^-n when z_j = w. Returns (improvement =
        E[(p0-2^-n)^2] - E[(p0-p_hat)^2], predicted (c-1)(2S-c-1)2^{-3n})."""
        import itertools

        rng = np.random.default_rng(seed)
        N = 2 ** n
        base = []
        for _ in range(B):
            v = rng.normal(size=N) + 1j * rng.normal(size=N)
            base.append(v / np.linalg.norm(v))
        circuits = [(i, a) for i in range(B) for a in range(N)]
        index = {c: t for t, c in enumerate(circuits)}
        P = np.array([[abs(base[i][x ^ a]) ** 2 for x in range(N)] for i, a in circuits])
        nc = len(circuits)
        outs = list(itertools.product(range(N), repeat=k))
        views = list(itertools.product(range(nc), repeat=k))
        adv = {}
        for view in views:  # adversary: any stochastic map from the view to output tuples
            w = rng.random(len(outs)) ** 3
            adv[view] = w / w.sum()
        # S = E[(1/k) sum_i 2^n p_{C_i}(z_i)] in the real game (C_i i.i.d. uniform)
        S = sum(pz * np.mean([N * P[view[i], z[i]] for i in range(k)])
                for view in views for z, pz in zip(outs, adv[view])) / nc ** k
        imp = 0.0
        for ch in range(nc):  # challenge C, target p0 = p_C(0^n)
            p0 = P[ch, 0]
            i_c, a_c = circuits[ch]
            for j in range(k):  # hidden position
                for w in range(N):  # random output shift: C_j := X^w C
                    cj = index[(i_c, a_c ^ w)] if shift_mask else ch
                    for others in itertools.product(range(nc), repeat=k - 1):
                        view = others[:j] + (cj,) + others[j:]
                        weight = 1.0 / (nc * k * N * nc ** (k - 1))
                        for z, pz in zip(outs, adv[view]):
                            phat = (c if z[j] == w else 1.0) / N
                            imp += weight * pz * ((p0 - 1 / N) ** 2 - (p0 - phat) ** 2)
        return imp, (c - 1) * (2 * S - c - 1) / N ** 3

    def test_c1_reduction_identity_exact(self):
        """The MSE identity of Theorem 33(ii) holds exactly for arbitrary
        adversaries (this checks the hiding claims: w uniform given the view,
        position j hidden)."""
        for n, k, B, seed in ((2, 2, 3, 0), (2, 3, 2, 1), (3, 2, 2, 2)):
            for c in (1.25, 1.5, 2.0, 3.0):  # any estimator scale c (c = 1 + eps is optimal-order)
                imp, pred = self._c1_reduction(n, k, B, c, seed)
                assert abs(imp - pred) < 1e-12, (n, k, c, imp, pred)
        # negative control: without the output shift X^w the identity fails
        imp, pred = self._c1_reduction(2, 2, 3, 1.5, 0, shift_mask=False)
        assert abs(imp - pred) > 1e-6

    def test_xquath_parseval_identity(self):
        """Remark 34: for p0 = 2^-n sum_S (-1)^{S.a} x_S (uniform mask a) and any
        estimator p_hat = 2^-n sum_S (-1)^{S.a} y_S (y_0 = 1), the MSE gain over
        the trivial estimator is exactly 2^-2n sum_{S != 0} (2 x_S y_S - y_S^2);
        knowing one x_z gains 2^-2n x_z^2, whose mean over stabilizer inputs is
        2^-2n / (2^n + 1) (exact 2-design)."""
        from certified_majorana_circuits.core import enumerate_stabilizer_descriptions, stabilizer_statevector
        from certified_majorana_circuits.crypto.attacks import fourier_coefficients, walsh_hadamard
        from certified_majorana_circuits.utils.helpers import haar_random_unitary

        rng = np.random.default_rng(9)
        n = 3
        N = 2 ** n
        psi = rng.normal(size=N) + 1j * rng.normal(size=N)
        psi /= np.linalg.norm(psi)
        x = fourier_coefficients(np.abs(psi) ** 2)  # x_S = <Z_S>
        p0 = np.array([np.abs(psi[a]) ** 2 for a in range(N)])  # p_C(0^n) = |<a|psi>|^2 for mask a
        y = rng.normal(size=N) * 0.1
        y[0] = 1.0
        phat = walsh_hadamard(y) / N  # p_hat(a) = 2^-n sum_S (-1)^{S.a} y_S
        gain = np.mean((p0 - 1 / N) ** 2) - np.mean((p0 - phat) ** 2)
        assert abs(gain - np.sum(2 * x[1:] * y[1:] - y[1:] ** 2) / N ** 2) < 1e-15
        # single-Pauli estimator: mean gain over all stabilizer inputs = 2^-2n / (2^n + 1)
        V = haar_random_unitary(n, seed=4)
        z = 5
        acc = []
        for d in enumerate_stabilizer_descriptions(n):
            xs = fourier_coefficients(np.abs(V @ stabilizer_statevector(d)) ** 2)
            acc.append(xs[z] ** 2 / N ** 2)
        assert abs(np.mean(acc) - 1 / (N ** 2 * (N + 1))) < 1e-15

    def test_w2a_inequalities_exact(self):
        """Theorem 25: (1/2 - 3/(2b)) 8b/(8b-1) <= 1/2 - 1/b, whose gap is exactly
        (7/2 + 1/b)/(8b - 1) (checked in rational arithmetic); and Lemma 24's chain
        KL_j = log(1 + x) <= x = (1-t)^2 (1+u*^2)/(4t) <= (1-t)^2/(2t) <= (1-t)^2."""
        from fractions import Fraction as Fr

        for beta in [Fr(4), Fr(9, 2), Fr(7), Fr(10), Fr(101, 3), Fr(1000), Fr(10 ** 6)]:
            lhs = (Fr(1, 2) - Fr(3, 2) / beta) * 8 * beta / (8 * beta - 1)
            rhs = Fr(1, 2) - 1 / beta
            assert rhs - lhs == (Fr(7, 2) + 1 / beta) / (8 * beta - 1) > 0
        for t in np.linspace(0.5, 1.0, 51):
            for u in np.linspace(-1, 1, 41):
                x = (1 - t) ** 2 * (1 + u * u) / (4 * t)
                assert np.log1p(x) <= x + 1e-15 and x <= (1 - t) ** 2 / (2 * t) + 1e-15
                assert (1 - t) ** 2 / (2 * t) <= (1 - t) ** 2 + 1e-15

    def test_fs_third_moment_and_robust_corollary_exact(self):
        """(a) The mechanism behind full-support samplers beating the
        bound: E_s[p_hat(S) p_hat(T) p_hat(S xor T)] = 2/((2^n+1)(2^n+2)) > 0 for
        every fixed V and mask, exactly over all 1080 stabilizer states at n = 3.
        (b) The Jensen step of Corollary 40: E[sum_x (2^n p)^3] = 6 d^3/((d+1)(d+2)) < 6 d."""
        from certified_majorana_circuits.core import enumerate_stabilizer_descriptions, stabilizer_statevector
        from certified_majorana_circuits.crypto.attacks import fourier_coefficients
        from certified_majorana_circuits.utils.helpers import haar_random_unitary

        d = 8
        V = haar_random_unitary(3, seed=5)
        descs = enumerate_stabilizer_descriptions(3)
        assert len(descs) == 1080
        for mask in (0, 5):
            idx = np.arange(d) ^ mask
            P = np.array([(np.abs(V @ stabilizer_statevector(s)) ** 2)[idx] for s in descs])
            PH = np.array([fourier_coefficients(p) for p in P])
            for S in range(1, d):
                for T in range(1, d):
                    if S != T:
                        m3 = np.mean(PH[:, S] * PH[:, T] * PH[:, S ^ T])
                        assert abs(m3 - 2 / ((d + 1) * (d + 2))) < 1e-12
            m3sum = np.mean(np.sum((d * P) ** 3, axis=1))
            assert abs(m3sum - 6 * d ** 3 / ((d + 1) * (d + 2))) < 1e-9 and m3sum < 6 * d
            assert np.mean(d * P.max(axis=1)) <= m3sum ** (1 / 3)

    def test_remark_mp_subspace_surrogate_gain_exact(self):
        """Remark 41 of the paper: for a fixed U and any surrogate A supported on a set V
        of Pauli strings, the single-correlator XQUATH gain
        E_s[2 <A><O_S> - <A>^2] (times 2^{-2n}) is at most w_V / (2^n + 1), with
        equality at A = Pi_V O_S; exact over all 1080 stabilizer states at n = 3."""
        import itertools

        from certified_majorana_circuits.core import enumerate_stabilizer_descriptions, stabilizer_statevector
        from certified_majorana_circuits.utils.helpers import haar_random_unitary

        d = 8
        I2, X, Y, Z = np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1.0, -1.0])
        paulis = [np.kron(np.kron(a, b), c) for a, b, c in itertools.product((I2, X, Y, Z), repeat=3)][1:]
        U = haar_random_unitary(3, seed=7)
        O = U.conj().T @ np.kron(np.kron(Z, I2), I2) @ U
        c = np.array([np.trace(P @ O).real / d for P in paulis])
        states = [stabilizer_statevector(s) for s in enumerate_stabilizer_descriptions(3)]
        ev = lambda A: np.array([np.vdot(v, A @ v).real for v in states])
        o = ev(O)
        rng = np.random.default_rng(10)
        for size in (1, 5, 20, 63):
            V = rng.choice(63, size, replace=False)
            wV = np.sum(c[V] ** 2)
            proj = ev(sum(c[j] * paulis[j] for j in V))
            assert abs(np.mean(2 * proj * o - proj ** 2) - wV / (d + 1)) < 1e-12
            other = ev(sum(rng.normal() * paulis[j] for j in V))  # any other surrogate on V does no better
            assert np.mean(2 * other * o - other ** 2) <= wV / (d + 1) + 1e-12


if __name__ == "__main__":
    pytest.main([__file__, "-v"])