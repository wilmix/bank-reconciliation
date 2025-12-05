#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from run_credit_reconciliation import main

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: uv run reconcile_credits.py <año> <mes>")
        print("Ejemplo: uv run reconcile_credits.py 2025 2")
        sys.exit(1)

    try:
        year = int(sys.argv[1])
        month = int(sys.argv[2])
        main(year, month)
    except ValueError:
        print("✗ Error: Año y mes deben ser números")
        sys.exit(1)
