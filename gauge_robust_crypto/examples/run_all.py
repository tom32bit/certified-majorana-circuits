#!/usr/bin/env python3
"""
Run all examples sequentially.
"""

import sys
import subprocess
from pathlib import Path

EXAMPLES = [
    "01_gauge_invariance.py",
    "02_qc_owf.py",
    "03_pru.py",
    "04_security_estimation.py",
    "05_full_validation.py",
    "06_encoding_comparison.py",
]

def run_example(example_file: str) -> bool:
    """Run a single example file."""
    print(f"\n{'='*60}")
    print(f"Running: {example_file}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(
            [sys.executable, example_file],
            cwd=Path(__file__).parent,
            capture_output=True,
            text=True,
            timeout=120,
        )
        print(result.stdout)
        if result.stderr:
            print(f"STDERR: {result.stderr}", file=sys.stderr)
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print(f"TIMEOUT: {example_file} took too long")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def main():
    print("Running all Gauge-Robust Quantum Cryptography examples")
    print("=" * 60)

    passed = 0
    failed = 0

    for example in EXAMPLES:
        success = run_example(example)
        if success:
            passed += 1
            print(f"✓ {example} PASSED")
        else:
            failed += 1
            print(f"✗ {example} FAILED")

    print(f"\n{'='*60}")
    print(f"SUMMARY: {passed} passed, {failed} failed")
    print(f"{'='*60}")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())