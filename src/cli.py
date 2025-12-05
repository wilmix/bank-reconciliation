"""
Interfaz CLI para consultar conciliación bancaria
"""

import sys
from database.connection import DatabaseConnection
from services.bank_reconciliation import BankReconciliationService
from database.queries import BANK_TO_ACCOUNT_MAP


def print_header(text: str):
    """Imprime un encabezado"""
    print("\n" + "=" * 70)
    print(text)
    print("=" * 70)


def reconcile_month(year: int, month: int):
    """Ejecuta conciliación para un mes específico"""
    db = DatabaseConnection()

    if not db.connect():
        print("✗ Error: No se pudo conectar a la base de datos")
        return

    service = BankReconciliationService(db)

    print_header(f"CONCILIACIÓN BANCARIA - {year}-{month:02d}")

    try:
        summary = service.get_reconciliation_summary(year, month)

        # Resumen general
        print(f"\n📊 RESUMEN GENERAL")
        print(f"  Bancos totales:           {summary['total_banks']}")
        print(f"  Bancos reconciliados:     {summary['balanced_banks']}")
        print(f"  Bancos no reconciliados:  {summary['unbalanced_banks']}")
        print(f"\n  Total créditos banco:     ${summary['total_bank_credits']:>12,.2f}")
        print(f"  Total débitos contables:  ${summary['total_journal_debits']:>12,.2f}")
        print(f"  Diferencia total:         ${summary['total_difference']:>12,.2f}")

        status = "✓ RECONCILIADO" if summary['is_fully_reconciled'] else "✗ NO RECONCILIADO"
        print(f"\n  Estado: {status}")

        # Detalles por banco
        print("\n📋 DETALLES POR BANCO")
        for bank_id, detail in summary["details"].items():
            status_icon = "✓" if detail["is_balanced"] else "✗"
            print(f"\n{status_icon} Banco {bank_id} (Cuenta: {detail['account_code']})")
            print(f"   Créditos:      ${detail['bank_credits']:>12,.2f}")
            print(f"   Débitos:       ${detail['journal_debits']:>12,.2f}")
            print(f"   Diferencia:    ${detail['difference']:>12,.2f}")

    except Exception as e:
        print(f"✗ Error: {e}")
    finally:
        db.disconnect()


def get_bank_details(year: int, month: int, bank_id: int):
    """Obtiene detalles de un banco específico"""
    if bank_id not in BANK_TO_ACCOUNT_MAP:
        print(f"✗ Error: Banco {bank_id} no existe")
        return

    db = DatabaseConnection()

    if not db.connect():
        print("✗ Error: No se pudo conectar a la base de datos")
        return

    service = BankReconciliationService(db)
    account_code = BANK_TO_ACCOUNT_MAP[bank_id]

    print_header(f"DETALLES BANCO {bank_id} - {year}-{month:02d}")

    try:
        credits = service.get_bank_credits(year, month, [bank_id])
        debits = service.get_journal_debits(year, month, [account_code])

        bank_credit = credits.get(bank_id, 0)
        account_debit = debits.get(account_code, 0)
        difference = bank_credit - account_debit

        print(f"\n  Banco ID:           {bank_id}")
        print(f"  Cuenta contable:    {account_code}")
        print(f"  Período:            {year}-{month:02d}")
        print(f"\n  Créditos banco:     ${bank_credit:>12,.2f}")
        print(f"  Débitos contables:  ${account_debit:>12,.2f}")
        print(f"  Diferencia:         ${difference:>12,.2f}")

        status = "✓ RECONCILIADO" if difference == 0 else "✗ NO RECONCILIADO"
        print(f"\n  Estado: {status}")

    except Exception as e:
        print(f"✗ Error: {e}")
    finally:
        db.disconnect()


def list_banks():
    """Lista todos los bancos y sus cuentas"""
    print_header("MAPEO DE BANCOS A CUENTAS CONTABLES")
    print("\nBanco  | Cuenta Contable")
    print("-------|----------------")
    for bank_id, account_code in sorted(BANK_TO_ACCOUNT_MAP.items()):
        print(f"  {bank_id}    | {account_code}")


def show_help():
    """Muestra ayuda"""
    print_header("AYUDA - Comandos Disponibles")
    print("""
  reconcile <year> <month>
    Ejecuta conciliación completa para el período
    Ejemplo: reconcile 2025 2

  bank <year> <month> <bank_id>
    Muestra detalles de un banco específico
    Ejemplo: bank 2025 2 1

  list-banks
    Lista todos los bancos disponibles

  help
    Muestra esta ayuda

  exit
    Salir de la aplicación
    """)


def main():
    """Función principal del CLI"""
    print("🏦 APLICACIÓN DE CONCILIACIÓN BANCARIA")
    print("Ingrese 'help' para ver los comandos disponibles")

    while True:
        try:
            command = input("\n> ").strip().lower()

            if not command:
                continue

            parts = command.split()
            action = parts[0]

            if action == "exit":
                print("Hasta luego!")
                break

            elif action == "help":
                show_help()

            elif action == "list-banks":
                list_banks()

            elif action == "reconcile":
                if len(parts) < 3:
                    print("✗ Uso: reconcile <year> <month>")
                    continue
                try:
                    year = int(parts[1])
                    month = int(parts[2])
                    if not 1 <= month <= 12:
                        print("✗ Mes debe estar entre 1 y 12")
                        continue
                    reconcile_month(year, month)
                except ValueError:
                    print("✗ Año y mes deben ser números")

            elif action == "bank":
                if len(parts) < 4:
                    print("✗ Uso: bank <year> <month> <bank_id>")
                    continue
                try:
                    year = int(parts[1])
                    month = int(parts[2])
                    bank_id = int(parts[3])
                    if not 1 <= month <= 12:
                        print("✗ Mes debe estar entre 1 y 12")
                        continue
                    get_bank_details(year, month, bank_id)
                except ValueError:
                    print("✗ Parámetros inválidos")

            else:
                print(f"✗ Comando no reconocido: {action}")
                print("  Ingrese 'help' para ver los comandos")

        except KeyboardInterrupt:
            print("\n\nAplicación interrumpida. ¡Hasta luego!")
            break
        except Exception as e:
            print(f"✗ Error inesperado: {e}")


if __name__ == "__main__":
    main()
