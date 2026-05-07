"""
Muestra la diferencia detallada entre banco y contabilidad.
Usa TODAS las transacciones (cheques + neteadas incluidos) igual que reconcile_debits.py,
pero a nivel transacción para ver qué causa la diferencia.
"""

import sys
from database.connection import DatabaseConnection
from reconciliation.transaction_reconciliation import TransactionReconciliation


def format_result(result: dict) -> None:
    if not result["success"]:
        print(f"✗ Error: {result['error']}")
        return

    summary = result["summary"]
    bank_id = result["bank_id"]
    account_code = result["account_code"]
    period = result["period"]
    unmatched_bank = result["unmatched_bank"]
    unmatched_journal = result["unmatched_journal"]

    is_balanced = summary["is_balanced"]
    status = "✓ RECONCILIADO" if is_balanced else "✗ NO RECONCILIADO"

    print(f"\n📊 DIFERENCIA DETALLADA - {period}")
    print(f"Banco {bank_id} (Cuenta: {account_code})")
    print("=" * 90)
    print(f"  Total débitos banco:        ${summary['total_bank_debits']:>15,.2f}")
    print(f"  Total créditos contables:   ${summary['total_journal_credits']:>15,.2f}")
    print(f"  Diferencia:                 ${summary['difference']:>15,.2f}")
    print(f"  Transacciones banco:        {summary['bank_transaction_count']}")
    print(f"  Transacciones contables:    {summary['journal_transaction_count']}")
    print(f"  Reconciliadas:              {summary['matched_count']}")
    print(f"\n  Estado: {status}")

    if is_balanced:
        print("\n✓ No hay diferencias.")
        return

    print("\n" + "=" * 90)
    print("TRANSACCIONES SIN CONCILIAR (causantes de la diferencia)")
    print("=" * 90)

    if unmatched_bank:
        total_unmatched_bank = sum(tx.debit_amount for tx in unmatched_bank)
        print(f"\n⚠  BANCO - Sin conciliar ({len(unmatched_bank)} transacciones | Total: ${total_unmatched_bank:,.2f})")
        print("-" * 90)
        print(f"  {'Fecha':<12} {'Código':<15} {'Monto':>14}  {'Descripción'}")
        print("-" * 90)
        for tx in unmatched_bank:
            print(f"  {str(tx.transaction_date):<12} {tx.transaction_code:<15} ${tx.debit_amount:>13,.2f}  {tx.description[:45]}")
        print("-" * 90)
        print(f"  {'SUBTOTAL':<28} ${total_unmatched_bank:>13,.2f}")
    else:
        print("\n✓ Banco: Todas las transacciones fueron conciliadas")

    if unmatched_journal:
        total_unmatched_journal = sum(tx.credit_amount for tx in unmatched_journal)
        print(f"\n⚠  CONTABILIDAD - Sin conciliar ({len(unmatched_journal)} asientos | Total: ${total_unmatched_journal:,.2f})")
        print("-" * 90)
        print(f"  {'Fecha':<12} {'Método':<12} {'Referencia':<15} {'Monto':>14}  {'Nota'}")
        print("-" * 90)
        for tx in unmatched_journal:
            print(
                f"  {str(tx.journal_date):<12} {tx.payment_method:<12} "
                f"{tx.reference:<15} ${tx.credit_amount:>13,.2f}  {tx.note[:35]}"
            )
        print("-" * 90)
        print(f"  {'SUBTOTAL':<40} ${total_unmatched_journal:>13,.2f}")
    else:
        print("\n✓ Contabilidad: Todos los asientos fueron conciliados")

    # Resumen de la brecha
    bank_side = sum(tx.debit_amount for tx in unmatched_bank)
    journal_side = sum(tx.credit_amount for tx in unmatched_journal)
    print(f"\n  Banco sin conciliar:        ${bank_side:>15,.2f}")
    print(f"  Contabilidad sin conciliar: ${journal_side:>15,.2f}")
    print(f"  Brecha explicada:           ${bank_side - journal_side:>15,.2f}")
    print(f"  Diferencia total:           ${summary['difference']:>15,.2f}")


def main(year: int, month: int, bank_id: int) -> None:
    if not 1 <= month <= 12:
        print("✗ Error: El mes debe estar entre 1 y 12")
        sys.exit(1)

    db = DatabaseConnection()
    if not db.connect():
        print("✗ Error: No se pudo conectar a la base de datos")
        sys.exit(1)

    try:
        reconciliation = TransactionReconciliation(db)
        result = reconciliation.reconcile_by_bank_full(year, month, bank_id)
        format_result(result)
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        db.disconnect()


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
