"""
Script para ejecutar conciliación de débitos
Débitos bancarios vs Créditos contables
"""

import sys
from pathlib import Path
from database.connection import DatabaseConnection
from reconciliation.debit_reconciliation import DebitReconciliation
from reports.side_by_side_report import SideBySideReportGenerator


def _format_result(summary) -> None:
    """Formatea y muestra el resultado de conciliación"""
    print(f"\n📊 CONCILIACIÓN DE DÉBITOS - {summary.period}")
    print("=" * 80)
    print(f"Bancos totales:             {summary.total_banks}")
    print(f"Bancos reconciliados:       {summary.balanced_banks}")
    print(f"Bancos con diferencia:      {summary.unbalanced_banks}")
    print(f"\nTotal débitos banco:        ${summary.total_bank_amount:>15,.2f}")
    print(f"Total créditos contables:   ${summary.total_journal_amount:>15,.2f}")
    print(f"Diferencia:                 ${summary.total_difference:>15,.2f}")

    status = "✓ RECONCILIADO" if summary.is_fully_reconciled else "✗ NO RECONCILIADO"
    print(f"\nEstado general: {status}")

    print("\n📋 DETALLES POR BANCO")
    print("=" * 80)

    for bank_id, result in summary.details.items():
        icon = "✓" if result.is_balanced else "✗"
        print(f"\n{icon} Banco {bank_id} (Cuenta: {result.account_code})")
        print(f"   Débitos banco:          ${result.bank_amount:>13,.2f}")
        print(f"   Créditos contables:     ${result.journal_amount:>13,.2f}")
        print(f"   Diferencia:             ${result.difference:>13,.2f}")


def main(year: int, month: int) -> None:
    """
    Ejecuta conciliación de débitos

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
        reconciliation = DebitReconciliation(db)
        summary = reconciliation.get_summary(year, month)
        _format_result(summary)
        
        # Generar reportes CSV
        report_dir = Path(__file__).parent.parent / "reports"
        generator = ReconciliationReportGenerator(output_dir=str(report_dir))
        
        for bank_id, result in summary.details.items():
            filename = generator.generate_debit_report(
                result=result,
                bank_id=bank_id,
                year=year,
                month=month
            )
            print(f"\n✓ Reporte guardado: {filename}")
            
    except Exception as e:
        print(f"✗ Error: {e}")
        sys.exit(1)
    finally:
        db.disconnect()


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: uv run reconcile_debits.py <año> <mes>")
        print("Ejemplo: uv run reconcile_debits.py 2025 2")
        sys.exit(1)

    try:
        year = int(sys.argv[1])
        month = int(sys.argv[2])
        main(year, month)
    except ValueError:
        print("✗ Error: Año y mes deben ser números")
        sys.exit(1)
