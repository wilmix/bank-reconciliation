"""
Conciliación de débitos bancarios contra créditos contables
Débitos del banco = Créditos en contabilidad
"""

from typing import Dict
from database.connection import DatabaseConnection
from database.queries import (
    BANK_ACCOUNT_MAP,
    QUERY_BANK_DEBITS,
    QUERY_JOURNAL_CREDITS,
)
from reconciliation.models import BankReconciliationResult, ReconciliationSummary


class DebitReconciliation:
    """Concilia débitos bancarios contra créditos contables"""

    def __init__(self, db_connection: DatabaseConnection):
        """
        Inicializa el módulo de conciliación

        Args:
            db_connection: Conexión a la base de datos
        """
        self.db = db_connection

    def get_bank_debits(self, year: int, month: int) -> Dict[int, float]:
        """
        Obtiene débitos totales por banco

        Args:
            year: Año
            month: Mes (1-12)

        Returns:
            Diccionario {bank_id: total_debits}
        """
        bank_ids = list(BANK_ACCOUNT_MAP.keys())
        placeholders = ", ".join(["%s"] * len(bank_ids))
        query = QUERY_BANK_DEBITS.format(bank_ids=placeholders)

        params = (year, month) + tuple(bank_ids)
        results = self.db.execute_query(query, params)

        return {row["bank_id"]: row["total_amount"] or 0 for row in results}

    def get_journal_credits(self, year: int, month: int) -> Dict[int, float]:
        """
        Obtiene créditos totales por cuenta contable

        Args:
            year: Año
            month: Mes (1-12)

        Returns:
            Diccionario {account_code: total_credits}
        """
        account_codes = list(BANK_ACCOUNT_MAP.values())
        placeholders = ", ".join(["%s"] * len(account_codes))
        query = QUERY_JOURNAL_CREDITS.format(account_codes=placeholders)

        # Convertir account_codes a strings para la BD
        params = (year, month) + tuple(str(code) for code in account_codes)
        results = self.db.execute_query(query, params)

        return {int(row["account_code"]): row["total_amount"] or 0 for row in results}

    def reconcile(self, year: int, month: int) -> Dict[int, BankReconciliationResult]:
        """
        Realiza la conciliación entre débitos y créditos

        Args:
            year: Año
            month: Mes (1-12)

        Returns:
            Diccionario con resultados por banco
        """
        bank_debits = self.get_bank_debits(year, month)
        journal_credits = self.get_journal_credits(year, month)

        results = {}

        for bank_id, account_code in BANK_ACCOUNT_MAP.items():
            debit = bank_debits.get(bank_id, 0)
            credit = journal_credits.get(account_code, 0)
            difference = debit - credit
            is_balanced = difference == 0

            results[bank_id] = BankReconciliationResult(
                bank_id=bank_id,
                account_code=account_code,
                bank_amount=debit,
                journal_amount=credit,
                difference=difference,
                is_balanced=is_balanced,
            )

        return results

    def get_summary(self, year: int, month: int) -> ReconciliationSummary:
        """
        Obtiene un resumen ejecutivo de la conciliación

        Args:
            year: Año
            month: Mes (1-12)

        Returns:
            Resumen con métricas generales y detalles por banco
        """
        results = self.reconcile(year, month)

        total_banks = len(results)
        balanced_banks = sum(1 for r in results.values() if r.is_balanced)
        unbalanced_banks = total_banks - balanced_banks

        total_bank_amount = sum(r.bank_amount for r in results.values())
        total_journal_amount = sum(r.journal_amount for r in results.values())
        total_difference = total_bank_amount - total_journal_amount

        is_fully_reconciled = total_difference == 0

        return ReconciliationSummary(
            period=f"{year}-{month:02d}",
            total_banks=total_banks,
            balanced_banks=balanced_banks,
            unbalanced_banks=unbalanced_banks,
            total_bank_amount=total_bank_amount,
            total_journal_amount=total_journal_amount,
            total_difference=total_difference,
            is_fully_reconciled=is_fully_reconciled,
            details=results,
        )
