"""
Generador de reportes lado a lado para fácil lectura
Muestra banco y contabilidad sincronizados con sus matches
"""

import csv
from pathlib import Path
from datetime import datetime
from typing import Dict, List


class SideBySideReportGenerator:
    """Genera reportes lado a lado de conciliación"""

    def __init__(self, output_dir: str = "reports"):
        """
        Inicializa el generador de reportes

        Args:
            output_dir: Directorio donde guardar los reportes
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_side_by_side_report(
        self, result: Dict, bank_id: int, year: int, month: int
    ) -> str:
        """
        Genera reporte lado a lado para análisis visual

        Args:
            result: Resultado de reconciliation.reconcile_by_bank()
            bank_id: ID del banco
            year: Año
            month: Mes

        Returns:
            Ruta del archivo generado
        """
        filename = (
            self.output_dir / f"lado_a_lado_{year:04d}{month:02d}_banco{bank_id}.csv"
        )

        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            # Encabezado del reporte
            writer.writerow(["REPORTE DE CONCILIACIÓN LADO A LADO"])
            writer.writerow([f"Período: {year}-{month:02d}"])
            writer.writerow([f"Banco ID: {bank_id} - Cuenta: {result['account_code']}"])
            writer.writerow([f"Fecha Generación: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"])
            writer.writerow([])

            # Resumen
            summary = result["summary"]
            writer.writerow(["RESUMEN GENERAL"])
            writer.writerow(["Total Débitos Banco", f"${summary['total_bank_debits']:,.2f}"])
            writer.writerow(["Total Créditos Contables", f"${summary['total_journal_credits']:,.2f}"])
            writer.writerow(["Diferencia", f"${summary['difference']:,.2f}"])
            writer.writerow([
                "Estado",
                "✓ RECONCILIADO" if summary["is_balanced"] else "✗ NO RECONCILIADO",
            ])
            writer.writerow([f"Matches realizados", summary.get("matched_count", 0)])
            writer.writerow([])

            # Crear mapeo de transacciones por match type
            writer.writerow(["TRANSACCIONES RECONCILIADAS"])
            writer.writerow([])

            # Agrupar transacciones por su reconciliación
            bank_by_journal = {}  # journal_id -> lista de bank_txs
            journal_reconciled = set()

            for bank_tx in result["all_bank_transactions"]:
                if bank_tx.matched and bank_tx.matched_journal_id:
                    if bank_tx.matched_journal_id not in bank_by_journal:
                        bank_by_journal[bank_tx.matched_journal_id] = []
                    bank_by_journal[bank_tx.matched_journal_id].append(bank_tx)
                    journal_reconciled.add(bank_tx.matched_journal_id)

            # Mostrar matches
            for bank_tx in result["all_bank_transactions"]:
                if bank_tx.matched:
                    continue  # Ya procesada en el loop anterior

            for journal_tx in result["all_journal_transactions"]:
                if journal_tx.journal_id not in journal_reconciled:
                    continue

                bank_txs = bank_by_journal.get(journal_tx.journal_id, [])

                # Encabezado de match
                if len(bank_txs) == 1:
                    match_type = "EXACTO"
                else:
                    match_type = "SUMA"

                writer.writerow([f"MATCH {match_type}"])
                writer.writerow([])

                # Lado BANCO
                writer.writerow([
                    "BANCO",
                    "Fecha",
                    "Código",
                    "Descripción",
                    "Monto",
                    "",
                    "CONTABILIDAD",
                    "Fecha",
                    "Número",
                    "Referencia",
                    "Nota",
                    "Método",
                    "Monto",
                ])

                # Si es múltiples transacciones banco
                if len(bank_txs) > 1:
                    for i, bank_tx in enumerate(bank_txs):
                        if i == 0:
                            writer.writerow([
                                "",
                                bank_tx.transaction_date,
                                bank_tx.transaction_code,
                                bank_tx.description[:30],
                                f"${bank_tx.debit_amount:,.2f}",
                                "→",
                                "",
                                journal_tx.journal_date,
                                journal_tx.journal_number,
                                journal_tx.reference,
                                journal_tx.note[:30],
                                journal_tx.payment_method,
                                f"${journal_tx.credit_amount:,.2f}",
                            ])
                        else:
                            writer.writerow([
                                "",
                                bank_tx.transaction_date,
                                bank_tx.transaction_code,
                                bank_tx.description[:30],
                                f"${bank_tx.debit_amount:,.2f}",
                                "+",
                                "",
                                "",
                                "",
                                "",
                                "",
                                "",
                                "",
                            ])

                    # Línea de suma
                    total_bank = sum(tx.debit_amount for tx in bank_txs)
                    writer.writerow([
                        "",
                        "",
                        "",
                        "SUMA",
                        f"${total_bank:,.2f}",
                        "=",
                        "",
                        "",
                        "",
                        "",
                        "",
                        "",
                        f"${journal_tx.credit_amount:,.2f}",
                    ])
                else:
                    # Una transacción banco
                    bank_tx = bank_txs[0]
                    writer.writerow([
                        "",
                        bank_tx.transaction_date,
                        bank_tx.transaction_code,
                        bank_tx.description[:30],
                        f"${bank_tx.debit_amount:,.2f}",
                        "=",
                        "",
                        journal_tx.journal_date,
                        journal_tx.journal_number,
                        journal_tx.reference,
                        journal_tx.note[:30],
                        journal_tx.payment_method,
                        f"${journal_tx.credit_amount:,.2f}",
                    ])

                writer.writerow([])
                writer.writerow([])

            # Transacciones sin reconciliar
            writer.writerow(["TRANSACCIONES SIN RECONCILIAR"])
            writer.writerow([])

            unmatched_bank = [tx for tx in result["all_bank_transactions"] if not tx.matched]
            unmatched_journal = [tx for tx in result["all_journal_transactions"] if not tx.matched]

            if unmatched_bank or unmatched_journal:
                writer.writerow([
                    "BANCO",
                    "Fecha",
                    "Código",
                    "Descripción",
                    "Monto",
                    "",
                    "CONTABILIDAD",
                    "Fecha",
                    "Número",
                    "Referencia",
                    "Nota",
                    "Método",
                    "Monto",
                ])

                # Mostrar transacciones sin reconciliar lado a lado
                max_rows = max(len(unmatched_bank), len(unmatched_journal))

                for i in range(max_rows):
                    bank_tx = unmatched_bank[i] if i < len(unmatched_bank) else None
                    journal_tx = unmatched_journal[i] if i < len(unmatched_journal) else None

                    if bank_tx:
                        writer.writerow([
                            "⚠",
                            bank_tx.transaction_date,
                            bank_tx.transaction_code,
                            bank_tx.description[:30],
                            f"${bank_tx.debit_amount:,.2f}",
                            "?",
                            "⚠" if journal_tx else "",
                            journal_tx.journal_date if journal_tx else "",
                            journal_tx.journal_number if journal_tx else "",
                            journal_tx.reference if journal_tx else "",
                            journal_tx.note[:30] if journal_tx else "",
                            journal_tx.payment_method if journal_tx else "",
                            f"${journal_tx.credit_amount:,.2f}" if journal_tx else "",
                        ])
                    elif journal_tx:
                        writer.writerow([
                            "",
                            "",
                            "",
                            "",
                            "",
                            "?",
                            "⚠",
                            journal_tx.journal_date,
                            journal_tx.journal_number,
                            journal_tx.reference,
                            journal_tx.note[:30],
                            journal_tx.payment_method,
                            f"${journal_tx.credit_amount:,.2f}",
                        ])

        return str(filename)
