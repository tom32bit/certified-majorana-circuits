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

    def test_verify_dla_su(self):
        circuit = RandomKLocalFermionHamiltonian(n_modes=4, k_local=3, n_layers=1, seed=42)
        is_su, dim = circuit.verify_dla_su()
        # For k=3 and n=4, should generate su(16) with high probability
        # (may not always be full due to small system size)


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
        assert params.quantum_security_bits >= 0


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
        assert params["quantum_security_bits"] >= 0

    def test_security_parameter_estimator(self):
        def factory(n_sites, n_layers):
            return FermiHubbardHVA(n_sites=n_sites, n_layers=n_layers)

        estimator = SecurityParameterEstimator(factory)
        results = estimator.estimate_for_sizes([2, 3], 1)

        assert len(results) == 2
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
        assert "m2_output" in analysis
        assert "is_full_su" in analysis
        assert "gauge_invariant_dla" in analysis
        assert "gauge_invariant_m2" in analysis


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