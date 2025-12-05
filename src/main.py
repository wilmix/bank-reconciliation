from endpoints.reconciliation import get_reconciliation


def format_reconciliation_output(result: dict) -> None:
    """Formatea y muestra el resultado de conciliación"""
    if not result["success"]:
        print(f"✗ Error: {result['error']}")
        return

    summary = result["data"]

    # Mostrar resumen general
    print(f"\n📊 RESUMEN DE CONCILIACIÓN - {summary['period']}")
    print("=" * 70)
    print(f"Bancos totales:        {summary['total_banks']}")
    print(f"Bancos reconciliados:  {summary['balanced_banks']}")
    print(f"Bancos no reconciliados: {summary['unbalanced_banks']}")
    print(f"\nTotal créditos banco:  ${summary['total_bank_credits']:,.2f}")
    print(f"Total débitos diarios: ${summary['total_journal_debits']:,.2f}")
    print(f"Diferencia total:      ${summary['total_difference']:,.2f}")

    status = "✓ RECONCILIADO" if summary['is_fully_reconciled'] else "✗ NO RECONCILIADO"
    print(f"\nEstado: {status}")

    # Mostrar detalles por banco
    print("\n📋 DETALLES POR BANCO")
    print("=" * 70)

    for bank_id, details in summary["details"].items():
        status_icon = "✓" if details["is_balanced"] else "✗"
        print(f"\n{status_icon} Banco {bank_id} (Cuenta: {details['account_code']})")
        print(f"   Créditos banco:    ${details['bank_credits']:>12,.2f}")
        print(f"   Débitos diarios:   ${details['journal_debits']:>12,.2f}")
        print(f"   Diferencia:        ${details['difference']:>12,.2f}")


def main():
    """Función principal"""
    print("Iniciando aplicación de conciliación bancaria...")
    print("-" * 70)

    # Parámetros de búsqueda (ajustar según necesidad)
    year = 2025
    month = 2

    print(f"Realizando conciliación bancaria para: {year}-{month:02d}")
    print("-" * 70)

    # Usar endpoint
    result = get_reconciliation(year, month)
    format_reconciliation_output(result)

    print("\n" + "-" * 70)
    print("Aplicación finalizada")


if __name__ == "__main__":
    main()
