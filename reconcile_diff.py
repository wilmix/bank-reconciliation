#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from run_diff_reconciliation import main

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Uso: uv run reconcile_diff.py <año> <mes> <banco_id>")
        print("Ejemplo: uv run reconcile_diff.py 2025 10 2")
        print("\nBancos disponibles: 1=BNB-1  2=BNB-2  3=BCP  4=UNION")
        sys.exit(1)

    try:
        year = int(sys.argv[1])
        month = int(sys.argv[2])
        bank_id = int(sys.argv[3])
        main(year, month, bank_id)
    except ValueError:
        print("✗ Error: Año, mes y banco deben ser números")
        sys.exit(1)
