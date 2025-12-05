"""
Servicio de conciliación bancaria
Compara créditos bancarios contra débitos contables
"""

from database.connection import DatabaseConnection
from database.queries import BANK_TO_ACCOUNT_MAP, GET_BANK_CREDITS, GET_JOURNAL_DEBITS


class BankReconciliationService:
    """Servicio para reconciliar transacciones bancarias con comprobantes contables"""

    def __init__(self, db_connection: DatabaseConnection):
        self.db = db_connection

    def get_bank_credits(self, year: int, month: int, bank_ids: list = None) -> dict:
        """
        Obtiene los créditos totales por banco para un período

        Args:
            year: Año (ej: 2025)
            month: Mes (1-12)
            bank_ids: Lista de IDs de bancos (default: todos)

        Returns:
            dict: {bank_id: total_credits}
        """
        if bank_ids is None:
            bank_ids = list(BANK_TO_ACCOUNT_MAP.keys())

        placeholders = ", ".join(["%s"] * len(bank_ids))
        query = GET_BANK_CREDITS.format(banks=placeholders)

        params = [year, month] + bank_ids
        results = self.db.execute_query(query, tuple(params))

        return {row["bank_id"]: row["total_credits"] for row in results}

    def get_journal_debits(self, year: int, month: int, account_codes: list = None) -> dict:
        """
        Obtiene los débitos totales por cuenta contable para un período

        Args:
            year: Año (ej: 2025)
            month: Mes (1-12)
            account_codes: Lista de códigos de cuenta (default: todas)

        Returns:
            dict: {account_code: total_debits}
        """
        if account_codes is None:
            account_codes = list(BANK_TO_ACCOUNT_MAP.values())

        placeholders = ", ".join(["%s"] * len(account_codes))
        query = GET_JOURNAL_DEBITS.format(accounts=placeholders)

        params = [year, month] + account_codes
        results = self.db.execute_query(query, tuple(params))

        return {row["account_code"]: row["total_debits"] for row in results}

    def reconcile(self, year: int, month: int) -> dict:
        """
        Realiza la conciliación completa para todos los bancos en un período

        Args:
            year: Año (ej: 2025)
            month: Mes (1-12)

        Returns:
            dict: Resultados de conciliación por banco
        """
        # Obtener datos de ambas fuentes
        bank_credits = self.get_bank_credits(year, month)
        journal_debits = self.get_journal_debits(year, month)

        # Procesar conciliación
        reconciliation = {}

        for bank_id, account_code in BANK_TO_ACCOUNT_MAP.items():
            credits = bank_credits.get(bank_id, 0)
            debits = journal_debits.get(account_code, 0)
            difference = credits - debits

            reconciliation[bank_id] = {
                "bank_id": bank_id,
                "account_code": account_code,
                "bank_credits": float(credits) if credits else 0,
                "journal_debits": float(debits) if debits else 0,
                "difference": float(difference) if difference else 0,
                "is_balanced": difference == 0,
            }

        return reconciliation

    def get_reconciliation_summary(self, year: int, month: int) -> dict:
        """
        Obtiene un resumen de la conciliación

        Args:
            year: Año
            month: Mes

        Returns:
            dict: Resumen con totales y estado general
        """
        reconciliation = self.reconcile(year, month)

        total_credits = sum(r["bank_credits"] for r in reconciliation.values())
        total_debits = sum(r["journal_debits"] for r in reconciliation.values())
        total_difference = total_credits - total_debits

        balanced_banks = sum(1 for r in reconciliation.values() if r["is_balanced"])
        total_banks = len(reconciliation)

        return {
            "period": f"{year}-{month:02d}",
            "total_banks": total_banks,
            "balanced_banks": balanced_banks,
            "unbalanced_banks": total_banks - balanced_banks,
            "total_bank_credits": total_credits,
            "total_journal_debits": total_debits,
            "total_difference": total_difference,
            "is_fully_reconciled": total_difference == 0,
            "details": reconciliation,
        }
