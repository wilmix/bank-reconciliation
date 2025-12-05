"""
Script para ejecutar conciliación de créditos
Créditos bancarios vs Débitos contables
"""

import sys
from database.connection import DatabaseConnection
from reconciliation.credit_reconciliation import CreditReconciliation


def _format_result(summary) -> None:
    """Formatea y muestra el resultado de conciliación"""
    print(f"\n📊 CONCILIACIÓN DE CRÉDITOS - {summary.period}")
    print("=" * 80)
    print(f"Bancos totales:             {summary.total_banks}")
    print(f"Bancos reconciliados:       {summary.balanced_banks}")
    print(f"Bancos con diferencia:      {summary.unbalanced_banks}")
    print(f"\nTotal créditos banco:       ${summary.total_bank_amount:>15,.2f}")
    print(f"Total débitos contables:    ${summary.total_journal_amount:>15,.2f}")
    print(f"Diferencia:                 ${summary.total_difference:>15,.2f}")

    status = "✓ RECONCILIADO" if summary.is_fully_reconciled else "✗ NO RECONCILIADO"
    print(f"\nEstado general: {status}")

    print("\n📋 DETALLES POR BANCO")
    print("=" * 80)

    for bank_id, result in summary.details.items():
        icon = "✓" if result.is_balanced else "✗"
        print(f"\n{icon} Banco {bank_id} (Cuenta: {result.account_code})")
        print(f"   Créditos banco:         ${result.bank_amount:>13,.2f}")
        print(f"   Débitos contables:      ${result.journal_amount:>13,.2f}")
        print(f"   Diferencia:             ${result.difference:>13,.2f}")


def main(year: int, month: int) -> None:
    """
    Ejecuta conciliación de créditos

    Args:
        year: Año
        month: Mes (1-12)
    """
    if not 1 <= month <= 12:
        print("✗ Error: El mes debe estar entre 1 y 12")
        sys.exit(1)

    db = DatabaseConnection()

    if not db.connect():
        print("✗ Error: No se pudo conectar a la base de datos")
        print("  Verifica las credenciales en el archivo .env")
        sys.exit(1)

    try:
        reconciliation = CreditReconciliation(db)
        summary = reconciliation.get_summary(year, month, debug=True)
        _format_result(summary)
    except Exception as e:
        print(f"✗ Error: {e}")
        sys.exit(1)
    finally:
        db.disconnect()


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
