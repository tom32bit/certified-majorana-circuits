"""
Pytest configuration and shared fixtures.
"""

import pytest
import numpy as np


@pytest.fixture
def rng():
    """Provide a seeded random number generator."""
    return np.random.default_rng(42)


@pytest.fixture
def small_circuit():
    """Provide a small test circuit."""
    from certified_majorana_circuits.circuits import FermiHubbardHVA
    return FermiHubbardHVA(n_sites=2, n_layers=1)


@pytest.fixture
def reference_state(small_circuit):
    """Provide a reference state for the test circuit."""
    return small_circuit.get_reference_state()


@pytest.fixture
def pauli_strings():
    """Provide some test Pauli strings."""
    from certified_majorana_circuits.core import PauliString
    return [
        PauliString.from_string("XII"),
        PauliString.from_string("IXI"),
        PauliString.from_string("IIX"),
        PauliString.from_string("ZZI"),
        PauliString.from_string("IZZ"),
        PauliString.from_string("XZX"),
    ]


def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )