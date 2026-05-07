"""
Generador de reportes en CSV para conciliación bancaria
"""

import csv
from pathlib import Path
from datetime import datetime
from typing import Dict, List


class ReconciliationReportGenerator:
    """Genera reportes CSV de conciliación"""

    def __init__(self, output_dir: str = "reports"):
        """
        Inicializa el generador de reportes

        Args:
            output_dir: Directorio donde guardar los reportes
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_reconciliation_report(
        self, result: Dict, bank_id: int, year: int, month: int
    ) -> str:
        """
        Genera reporte de conciliación con matches

        Args:
            result: Resultado de reconciliation.reconcile_by_bank()
            bank_id: ID del banco
            year: Año
            month: Mes

        Returns:
            Ruta del archivo generado
        """
        filename = (
            self.output_dir
            / f"reconciliation_{year:04d}{month:02d}_banco{bank_id}.csv"
        )

        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            # Encabezado del reporte
            writer.writerow(["REPORTE DE CONCILIACIÓN BANCARIA"])
            writer.writerow([f"Período: {year}-{month:02d}"])
            writer.writerow([f"Banco ID: {bank_id}"])
            writer.writerow([f"Cuenta Contable: {result['account_code']}"])
            writer.writerow([f"Fecha Generación: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"])
            writer.writerow([])

            # Resumen
            summary = result["summary"]
            writer.writerow(["RESUMEN"])
            writer.writerow(["Total Débitos Banco", f"{summary['total_bank_debits']:.2f}"])
            writer.writerow(["Total Créditos Contables", f"{summary['total_journal_credits']:.2f}"])
            writer.writerow(["Diferencia", f"{summary['difference']:.2f}"])
            writer.writerow(["Estado", "RECONCILIADO" if summary["is_balanced"] else "NO RECONCILIADO"])
            writer.writerow([])

            # Transacciones reconciliadas
            writer.writerow(["TRANSACCIONES RECONCILIADAS"])
            writer.writerow([
                "Tipo Match",
                "Fecha Banco",
                "Fecha Journal",
                "Nº Comprobante",
                "Referencia Banco",
                "Monto",
                "Montos Individuales Banco",
            ])

            for match in result["matched_transactions"]:
                journal_number = match.get("journal_number", "")
                if match["type"] == "EXACTO":
                    writer.writerow([
                        "EXACTO",
                        match["bank_date"],
                        match["journal_date"],
                        journal_number,
                        match.get("bank_code", ""),
                        f"{match['amount']:.2f}",
                        "",
                    ])
                elif match["type"] == "SUMA":
                    amounts_str = " + ".join([f"{x:.2f}" for x in match["bank_amounts"]])
                    codes_str = " + ".join(match.get("bank_codes", []))
                    writer.writerow([
                        "SUMA",
                        match["bank_date"],
                        match["journal_date"],
                        journal_number,
                        codes_str,
                        f"{match['amount']:.2f}",
                        amounts_str,
                    ])
                elif match["type"] == "MONTO":
                    writer.writerow([
                        "MONTO",
                        match["bank_date"],
                        match["journal_date"],
                        journal_number,
                        match.get("bank_code", ""),
                        f"{match['amount']:.2f}",
                        "",
                    ])

            writer.writerow([])

            # Transacciones sin reconciliar - Banco
            writer.writerow(["TRANSACCIONES BANCO SIN RECONCILIAR"])
            writer.writerow(["ID", "Fecha", "Código", "Descripción", "Monto"])

            for tx in result["unmatched_bank"]:
                writer.writerow([
                    tx.id,
                    tx.transaction_date,
                    tx.transaction_code,
                    tx.description[:50],
                    f"{tx.debit_amount:.2f}",
                ])

            writer.writerow([])

            # Transacciones sin reconciliar - Contabilidad
            writer.writerow(["TRANSACCIONES CONTABILIDAD SIN RECONCILIAR"])
            writer.writerow(["Journal ID", "Número", "Fecha", "Referencia", "Nota", "Método Pago", "Monto"])

            for tx in result["unmatched_journal"]:
                writer.writerow([
                    tx.journal_id,
                    tx.journal_number,
                    tx.journal_date,
                    tx.reference,
                    tx.note[:50],
                    tx.payment_method,
                    f"{tx.credit_amount:.2f}",
                ])

        return str(filename)

    def generate_detailed_matches_report(
        self, result: Dict, bank_id: int, year: int, month: int
    ) -> str:
        """
        Genera reporte detallado de matches

        Args:
            result: Resultado de reconciliation.reconcile_by_bank()
            bank_id: ID del banco
            year: Año
            month: Mes

        Returns:
            Ruta del archivo generado
        """
        filename = (
            self.output_dir
            / f"matches_{year:04d}{month:02d}_banco{bank_id}.csv"
        )

        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            # Encabezado
            writer.writerow(["DETALLE DE TRANSACCIONES RECONCILIADAS"])
            writer.writerow([f"Período: {year}-{month:02d}"])
            writer.writerow([f"Banco ID: {bank_id}"])
            writer.writerow([])

            # Todas las transacciones bancarias con su estado
            writer.writerow(["TODAS LAS TRANSACCIONES BANCO"])
            writer.writerow([
                "ID",
                "Fecha",
                "Código",
                "Descripción",
                "Monto Débito",
                "Estado",
                "Reconciliado Con (Journal ID)",
            ])

            for tx in result["all_bank_transactions"]:
                status = "RECONCILIADO" if tx.matched else "SIN RECONCILIAR"
                journal_id = tx.matched_journal_id if tx.matched else ""
                writer.writerow([
                    tx.id,
                    tx.transaction_date,
                    tx.transaction_code,
                    tx.description[:50],
                    f"${tx.debit_amount:,.2f}",
                    status,
                    journal_id,
                ])

            writer.writerow([])

            # Todas las transacciones contables con su estado
            writer.writerow(["TODAS LAS TRANSACCIONES CONTABILIDAD"])
            writer.writerow([
                "Journal ID",
                "Número",
                "Fecha Journal",
                "Referencia",
                "Nota",
                "Método Pago",
                "Monto Crédito",
                "Estado",
                "Reconciliado Con (Bank TX ID)",
            ])

            for tx in result["all_journal_transactions"]:
                status = "RECONCILIADO" if tx.matched else "SIN RECONCILIAR"
                bank_id_str = tx.matched_bank_id if tx.matched else ""
                writer.writerow([
                    tx.journal_id,
                    tx.journal_number,
                    tx.journal_date,
                    tx.reference,
                    tx.note[:50],
                    tx.payment_method,
                    f"${tx.credit_amount:,.2f}",
                    status,
                    bank_id_str,
                ])

        return str(filename)

    def generate_debit_report(
        self, result, bank_id: int, year: int, month: int
    ) -> str:
        """
        Genera reporte de conciliación de débitos

        Args:
            result: BankReconciliationResult object
            bank_id: ID del banco
            year: Año
            month: Mes

        Returns:
            Ruta del archivo generado
        """
        filename = (
            self.output_dir
            / f"lado_a_lado_{year:04d}{month:02d}_banco{bank_id}.csv"
        )

        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            # Encabezado del reporte
            writer.writerow(["REPORTE DE CONCILIACIÓN DE DÉBITOS"])
            writer.writerow([f"Período: {year}-{month:02d}"])
            writer.writerow([f"Banco ID: {bank_id} - Cuenta: {result.account_code}"])
            writer.writerow([f"Fecha Generación: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"])
            writer.writerow([])

            # Resumen general
            writer.writerow(["RESUMEN GENERAL"])
            writer.writerow(["Total Débitos Banco", f"${result.bank_amount:,.2f}"])
            writer.writerow(["Total Créditos Contables", f"${result.journal_amount:,.2f}"])
            writer.writerow(["Diferencia", f"${result.difference:,.2f}"])
            status = "✓ RECONCILIADO" if result.is_balanced else "✗ NO RECONCILIADO"
            writer.writerow(["Estado", status])
            writer.writerow([])

        return str(filename)
