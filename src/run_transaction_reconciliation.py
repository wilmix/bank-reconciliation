"""
Script para ejecutar conciliación detallada de transacciones
Débitos bancarios vs Créditos contables con matching automático
"""

import sys
from typing import Dict
from database.connection import DatabaseConnection
from reconciliation.transaction_reconciliation import TransactionReconciliation
from reports.csv_report import ReconciliationReportGenerator
from reports.side_by_side_report import SideBySideReportGenerator


def format_transaction_list(transactions, tx_type: str) -> None:
    """Formatea una lista de transacciones sin reconciliar"""
    if not transactions:
        print(f"✓ Todas las transacciones de {tx_type} fueron reconciliadas")
        return

    print(f"\n⚠ {tx_type} SIN RECONCILIAR ({len(transactions)})")
    print("-" * 100)

    if tx_type == "BANCO":
        print(f"{'Fecha':<12} {'Código':<15} {'Monto':<15} {'Descripción':<50}")
        print("-" * 100)
        for tx in transactions:
            print(
                f"{tx.transaction_date} {tx.transaction_code:<15} "
                f"${tx.debit_amount:>12,.2f}  {tx.description[:45]}"
            )
    else:  # CONTABILIDAD
        print(
            f"{'Fecha':<12} {'Referencia':<15} {'Monto':<15} "
            f"{'Método':<15} {'Nota':<35}"
        )
        print("-" * 100)
        for tx in transactions:
            print(
                f"{tx.journal_date} {tx.reference:<15} ${tx.credit_amount:>12,.2f}  "
                f"{tx.payment_method:<15} {tx.note[:30]}"
            )


def format_result(result: Dict) -> None:
    """Formatea y muestra el resultado de la conciliación"""
    if not result["success"]:
        print(f"✗ Error: {result['error']}")
        return

    summary = result["summary"]
    bank_id = result["bank_id"]
    account_code = result["account_code"]
    period = result["period"]

    # Encabezado
    print(f"\n📋 CONCILIACIÓN DE DÉBITOS - {period}")
    print(f"Banco {bank_id} (Cuenta: {account_code})")
    print("=" * 100)

    # Resumen
    print(f"\nResumen:")
    print(f"  Total débitos banco:        ${summary['total_bank_debits']:>15,.2f}")
    print(f"  Total créditos contables:   ${summary['total_journal_credits']:>15,.2f}")
    print(f"  Diferencia:                 ${summary['difference']:>15,.2f}")
    print(f"  Transacciones banco:        {summary['bank_transaction_count']}")
    print(f"  Transacciones contables:    {summary['journal_transaction_count']}")
    print(f"  Transacciones reconciliadas:{summary['matched_count']}")

    status = "✓ RECONCILIADO" if summary["is_balanced"] else "✗ NO RECONCILIADO"
    print(f"\n  Estado: {status}")

    # Si está balanceado, mostrar resumen de matches
    if summary["is_balanced"]:
        print("\n✓ Todas las transacciones fueron reconciliadas")
        if result["matched_transactions"]:
            print(f"\nDetalles de matches:")
            for match in result["matched_transactions"][:10]:  # Primeros 10
                if match['type'] == 'SUMA':
                    amounts_str = " + ".join([f"${x:,.2f}" for x in match['bank_amounts']])
                    print(
                        f"  - {match['type']}: {amounts_str} = ${match['amount']:,.2f} "
                        f"({match['bank_transactions_count']} transacciones)"
                    )
                else:
                    print(
                        f"  - {match['type']}: ${match['amount']:,.2f} "
                        f"({match['bank_date']} → {match['journal_date']})"
                    )
            if len(result["matched_transactions"]) > 10:
                print(f"  ... y {len(result['matched_transactions']) - 10} más")
    else:
        # Mostrar transacciones sin reconciliar
        print("\n" + "=" * 100)
        print("DETALLE DE TRANSACCIONES SIN RECONCILIAR")
        print("=" * 100)

        format_transaction_list(result["unmatched_bank"], "BANCO")
        format_transaction_list(result["unmatched_journal"], "CONTABILIDAD")


def main(year: int, month: int, bank_id: int) -> None:
    """
    Ejecuta conciliación detallada

    Args:
        year: Año
        month: Mes (1-12)
        bank_id: ID del banco (1-4)
    """
    if not 1 <= month <= 12:
        print("✗ Error: El mes debe estar entre 1 y 12")
        sys.exit(1)

    if not 1 <= bank_id <= 4:
        print("✗ Error: El banco debe estar entre 1 y 4")
        sys.exit(1)

    db = DatabaseConnection()

    if not db.connect():
        print("✗ Error: No se pudo conectar a la base de datos")
        print("  Verifica las credenciales en el archivo .env")
        sys.exit(1)

    try:
        reconciliation = TransactionReconciliation(db)
        result = reconciliation.reconcile_by_bank(year, month, bank_id)
        format_result(result)

        # Generar reportes CSV
        print("\n" + "=" * 100)
        print("GENERANDO REPORTES CSV")
        print("=" * 100)

        report_gen = ReconciliationReportGenerator()
        side_by_side_gen = SideBySideReportGenerator()

        # Reporte lado a lado (PRINCIPAL)
        report_path0 = side_by_side_gen.generate_side_by_side_report(
            result, bank_id, year, month
        )
        print(f"✓ Reporte LADO A LADO: {report_path0}")

        # Reporte principal
        report_path1 = report_gen.generate_reconciliation_report(
            result, bank_id, year, month
        )
        print(f"✓ Reporte de conciliación: {report_path1}")

        # Reporte detallado
        report_path2 = report_gen.generate_detailed_matches_report(
            result, bank_id, year, month
        )
        print(f"✓ Reporte detallado de matches: {report_path2}")

    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        db.disconnect()


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Uso: uv run reconcile_transactions.py <año> <mes> <banco_id>")
        print("Ejemplo: uv run reconcile_transactions.py 2025 2 1")
        print("\nBancos disponibles:")
        print("  1 = BNB-1")
        print("  2 = BNB-2")
        print("  3 = BCP")
        print("  4 = UNION")
        sys.exit(1)

    try:
        year = int(sys.argv[1])
        month = int(sys.argv[2])
        bank_id = int(sys.argv[3])
        main(year, month, bank_id)
    except ValueError:
        print("✗ Error: Año, mes y banco deben ser números")
        sys.exit(1)
