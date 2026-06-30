"""
Setup script for Gauge-Robust Quantum Cryptography package.
"""

import os

from setuptools import setup, find_packages

# README now lives at the repository root (one level above this file); fall back
# to a local copy if present so the build works from either location.
_here = os.path.dirname(os.path.abspath(__file__))
_readme_candidates = [
    os.path.join(_here, "README.md"),
    os.path.join(_here, os.pardir, "README.md"),
]
long_description = ""
for _path in _readme_candidates:
    if os.path.exists(_path):
        with open(_path, "r", encoding="utf-8") as fh:
            long_description = fh.read()
        break

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [
        line.strip() for line in fh.readlines()
        if line.strip() and not line.startswith("#")
    ]

setup(
    name="gauge-robust-quantum-crypto",
    version="0.1.0",
    author="Abdullah Al Shafin, S.M. Yousuf Iqbal Tomal",
    author_email="abdullah.alshafin@bracu.ac.bd",
    description="Gauge-Robust Quantum Cryptography: One-Way Functions and Pseudorandom Unitaries from Encoding-Invariant Quantum Resources",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/gauge-robust-quantum-crypto",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Physics",
        "Topic :: Security :: Cryptography",
    ],
    python_requires=">=3.10",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "black>=23.0.0",
            "ruff>=0.1.0",
            "mypy>=1.5.0",
        ],
        "docs": [
            "sphinx>=7.0.0",
            "sphinx-rtd-theme>=1.3.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "grqc-validate=scripts.validate:main",
            "grqc-analyze=scripts.analyze:main",
        ],
    },
)