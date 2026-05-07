"""
Conciliación detallada de transacciones
Débitos bancarios vs Créditos contables (con matching de transacciones)
"""

from typing import Dict, List, Tuple
from dataclasses import dataclass
from datetime import date
from itertools import combinations
from database.connection import DatabaseConnection
from database.queries import BANK_ACCOUNT_MAP


@dataclass
class BankTransaction:
    """Transacción bancaria"""
    id: int
    bank_id: int
    transaction_date: date
    transaction_code: str
    description: str
    debit_amount: float
    matched: bool = False
    matched_journal_id: int = None


@dataclass
class JournalTransaction:
    """Transacción contable"""
    journal_id: int
    journal_number: int
    account_code: int
    payment_method: str
    journal_date: date
    reference: str
    note: str
    credit_amount: float
    matched: bool = False
    matched_bank_id: int = None


class TransactionReconciliation:
    """Concilia transacciones bancarias con asientos contables"""

    def __init__(self, db_connection: DatabaseConnection):
        self.db = db_connection

    def _filter_netted_transactions(
        self, transactions: List[BankTransaction]
    ) -> Tuple[List[BankTransaction], List[Tuple[BankTransaction, BankTransaction]]]:
        """
        Filtra transacciones que se netean (débito seguido de devolución).
        
        Identifica pares donde:
        - Misma fecha
        - Mismo monto absoluto pero signos opuestos
        - Se consideran "neteadas" y se excluyen de la conciliación
        
        Args:
            transactions: Lista de transacciones bancarias (positivas y negativas)
            
        Returns:
            Tupla con:
            - Lista de transacciones válidas para conciliar
            - Lista de pares neteados (para reporte)
        """
        # Separar positivas y negativas
        positivas = [tx for tx in transactions if tx.debit_amount > 0]
        negativas = [tx for tx in transactions if tx.debit_amount < 0]
        
        netted_pairs = []
        positivas_to_remove = set()
        negativas_used = set()
        
        for pos_tx in positivas:
            for neg_tx in negativas:
                if neg_tx.id in negativas_used:
                    continue
                    
                # Verificar si es un par neteado:
                # - Misma fecha
                # - Monto absoluto igual (positivo + negativo = 0)
                if (
                    pos_tx.transaction_date == neg_tx.transaction_date
                    and abs(pos_tx.debit_amount + neg_tx.debit_amount) < 0.01
                ):
                    netted_pairs.append((pos_tx, neg_tx))
                    positivas_to_remove.add(pos_tx.id)
                    negativas_used.add(neg_tx.id)
                    break
        
        # Filtrar las transacciones neteadas
        valid_transactions = [
            tx for tx in positivas 
            if tx.id not in positivas_to_remove
        ]
        
        return valid_transactions, netted_pairs

    def get_bank_debits_detailed(
        self, year: int, month: int, bank_id: int
    ) -> List[BankTransaction]:
        """Obtiene débitos bancarios detallados (sin cheques), filtrando transacciones neteadas"""
        # Obtener todas las transacciones (positivas y negativas)
        query = """
        SELECT
            bt.id,
            bt.bank_id,
            bt.transaction_date,
            bt.transaction_code,
            bt.description,
            bt.debit_amount
        FROM
            bank_transactions bt
        WHERE
            YEAR(bt.transaction_date) = %s
            AND MONTH(bt.transaction_date) = %s
            AND bt.bank_id = %s
            AND bt.debit_amount <> 0
            AND bt.check_number IS NULL
        ORDER BY bt.transaction_date, bt.debit_amount DESC
        """

        results = self.db.execute_query(query, (year, month, bank_id))

        all_transactions = [
            BankTransaction(
                id=row["id"],
                bank_id=row["bank_id"],
                transaction_date=row["transaction_date"],
                transaction_code=row["transaction_code"],
                description=row["description"],
                debit_amount=float(row["debit_amount"]),
            )
            for row in results
        ]
        
        # Filtrar transacciones neteadas (débito + devolución que suman cero)
        valid_transactions, netted_pairs = self._filter_netted_transactions(all_transactions)
        
        # Guardar los pares neteados para reportes (opcional)
        self._last_netted_pairs = netted_pairs
        
        if netted_pairs:
            print(f"\n⚠ Se encontraron {len(netted_pairs)} pares de transacciones neteadas (excluidas de conciliación):")
            for pos_tx, neg_tx in netted_pairs:
                print(f"   {pos_tx.transaction_date} | ${pos_tx.debit_amount:,.2f} ↔ ${neg_tx.debit_amount:,.2f} | {pos_tx.description[:40]}")
        
        return valid_transactions

    def get_journal_credits_detailed(
        self, year: int, month: int, account_code: int
    ) -> List[JournalTransaction]:
        """Obtiene créditos contables detallados (sin cheques)"""
        query = """
        SELECT
            j.id as journal_id,
            j.number as journal_number,
            jd.account_code,
            j.payment_method,
            j.date as journal_date,
            jd.reference,
            jd.note,
            jd.credit
        FROM
            journal_details jd
            INNER JOIN journals j ON j.id = jd.journal_id
        WHERE
            YEAR(j.date) = %s
            AND MONTH(j.date) = %s
            AND jd.account_code = %s
            AND jd.credit > 0
            AND j.payment_method <> %s
        ORDER BY j.date, jd.credit DESC
        """

        results = self.db.execute_query(
            query, (year, month, str(account_code), "cheque")
        )

        return [
            JournalTransaction(
                journal_id=row["journal_id"],
                journal_number=row["journal_number"],
                account_code=int(row["account_code"]),
                payment_method=row["payment_method"],
                journal_date=row["journal_date"],
                reference=row["reference"] or "",
                note=row["note"] or "",
                credit_amount=float(row["credit"]),
            )
            for row in results
        ]

    def get_bank_debits_full(
        self, year: int, month: int, bank_id: int
    ) -> List[BankTransaction]:
        """Obtiene TODOS los débitos bancarios (incluye cheques y neteadas)"""
        query = """
        SELECT
            bt.id,
            bt.bank_id,
            bt.transaction_date,
            bt.transaction_code,
            bt.description,
            bt.debit_amount,
            bt.check_number
        FROM
            bank_transactions bt
        WHERE
            YEAR(bt.transaction_date) = %s
            AND MONTH(bt.transaction_date) = %s
            AND bt.bank_id = %s
            AND bt.debit_amount > 0
        ORDER BY bt.transaction_date, bt.debit_amount DESC
        """
        results = self.db.execute_query(query, (year, month, bank_id))
        return [
            BankTransaction(
                id=row["id"],
                bank_id=row["bank_id"],
                transaction_date=row["transaction_date"],
                transaction_code=row["transaction_code"],
                description=row["description"],
                debit_amount=float(row["debit_amount"]),
            )
            for row in results
        ]

    def get_journal_credits_full(
        self, year: int, month: int, account_code: int
    ) -> List[JournalTransaction]:
        """Obtiene TODOS los créditos contables (incluye cheques)"""
        query = """
        SELECT
            j.id as journal_id,
            j.number as journal_number,
            jd.account_code,
            j.payment_method,
            j.date as journal_date,
            jd.reference,
            jd.note,
            jd.credit
        FROM
            journal_details jd
            INNER JOIN journals j ON j.id = jd.journal_id
        WHERE
            YEAR(j.date) = %s
            AND MONTH(j.date) = %s
            AND jd.account_code = %s
            AND jd.credit > 0
        ORDER BY j.date, jd.credit DESC
        """
        results = self.db.execute_query(query, (year, month, str(account_code)))
        return [
            JournalTransaction(
                journal_id=row["journal_id"],
                journal_number=row["journal_number"],
                account_code=int(row["account_code"]),
                payment_method=row["payment_method"],
                journal_date=row["journal_date"],
                reference=row["reference"] or "",
                note=row["note"] or "",
                credit_amount=float(row["credit"]),
            )
            for row in results
        ]

    def reconcile_by_bank_full(
        self, year: int, month: int, bank_id: int
    ) -> dict:
        """
        Reconcilia un banco usando TODAS las transacciones (cheques + neteadas incluidos).
        Útil para ver la diferencia detallada contra el resumen total.
        """
        account_code = BANK_ACCOUNT_MAP.get(bank_id)
        if not account_code:
            return {"success": False, "error": f"Banco {bank_id} no configurado"}

        bank_txs = self.get_bank_debits_full(year, month, bank_id)
        journal_txs = self.get_journal_credits_full(year, month, account_code)

        total_bank = sum(tx.debit_amount for tx in bank_txs)
        total_journal = sum(tx.credit_amount for tx in journal_txs)
        difference = total_bank - total_journal

        unmatched_bank, unmatched_journal, matches = self.match_transactions(
            bank_txs, journal_txs
        )

        return {
            "success": True,
            "bank_id": bank_id,
            "account_code": account_code,
            "period": f"{year}-{month:02d}",
            "summary": {
                "total_bank_debits": total_bank,
                "total_journal_credits": total_journal,
                "difference": difference,
                "is_balanced": abs(difference) < 0.01,
                "bank_transaction_count": len(bank_txs),
                "journal_transaction_count": len(journal_txs),
                "matched_count": len(matches),
            },
            "matched_transactions": matches,
            "unmatched_bank": unmatched_bank,
            "unmatched_journal": unmatched_journal,
        }

    def match_transactions(
        self,
        bank_transactions: List[BankTransaction],
        journal_transactions: List[JournalTransaction],
    ) -> Tuple[List[BankTransaction], List[JournalTransaction], Dict]:
        """
        Intenta hacer matching automático entre transacciones

        Estrategia:
        1. Match exacto: mismo día, mismo monto
        2. Match por suma: múltiples transacciones banco = una contable (mismo día)
        3. Match por monto: mismo monto (diferentes días)
        4. Match aproximado: dentro de rango (95-105%)
        """
        unmatched_bank = bank_transactions.copy()
        unmatched_journal = journal_transactions.copy()
        matches = []

        # Paso 1: Match exacto (mismo día y monto)
        for bank_tx in unmatched_bank[:]:
            for journal_tx in unmatched_journal[:]:
                if (
                    bank_tx.transaction_date == journal_tx.journal_date
                    and abs(bank_tx.debit_amount - journal_tx.credit_amount) < 0.01
                ):
                    bank_tx.matched = True
                    bank_tx.matched_journal_id = journal_tx.journal_id
                    journal_tx.matched = True
                    journal_tx.matched_bank_id = bank_tx.id

                    matches.append(
                        {
                            "type": "EXACTO",
                            "bank_date": bank_tx.transaction_date,
                            "bank_code": bank_tx.transaction_code,
                            "journal_date": journal_tx.journal_date,
                            "journal_id": journal_tx.journal_id,
                            "journal_number": journal_tx.journal_number,
                            "amount": bank_tx.debit_amount,
                        }
                    )

                    unmatched_bank.remove(bank_tx)
                    unmatched_journal.remove(journal_tx)
                    break

        # Paso 2: Match por suma (múltiples transacciones banco = una contable)
        for journal_tx in unmatched_journal[:]:
            # Buscar transacciones banco del mismo día que sumen el monto contable
            same_day_bank_txs = [
                tx for tx in unmatched_bank
                if tx.transaction_date == journal_tx.journal_date
            ]

            if len(same_day_bank_txs) >= 2:
                # Intentar encontrar combinaciones que sumen el monto contable
                # Buscar desde 2 transacciones hasta todas las disponibles
                found = False
                for combo_size in range(2, len(same_day_bank_txs) + 1):
                    if found:
                        break
                    for combo in combinations(same_day_bank_txs, combo_size):
                        subset_sum = sum(tx.debit_amount for tx in combo)

                        if abs(subset_sum - journal_tx.credit_amount) < 0.01:
                            # Match encontrado
                            for bank_tx in combo:
                                bank_tx.matched = True
                                bank_tx.matched_journal_id = journal_tx.journal_id
                                unmatched_bank.remove(bank_tx)

                            journal_tx.matched = True
                            unmatched_journal.remove(journal_tx)

                            matches.append(
                                {
                                    "type": "SUMA",
                                    "bank_transactions_count": len(combo),
                                    "bank_date": journal_tx.journal_date,
                                    "bank_codes": [tx.transaction_code for tx in combo],
                                    "journal_date": journal_tx.journal_date,
                                    "journal_id": journal_tx.journal_id,
                                    "journal_number": journal_tx.journal_number,
                                    "amount": journal_tx.credit_amount,
                                    "bank_amounts": [tx.debit_amount for tx in combo],
                                }
                            )
                            found = True
                            break

        # Paso 3: Match por monto exacto (diferentes días)
        for bank_tx in unmatched_bank[:]:
            for journal_tx in unmatched_journal[:]:
                if abs(bank_tx.debit_amount - journal_tx.credit_amount) < 0.01:
                    bank_tx.matched = True
                    bank_tx.matched_journal_id = journal_tx.journal_id
                    journal_tx.matched = True
                    journal_tx.matched_bank_id = bank_tx.id

                    matches.append(
                        {
                            "type": "MONTO",
                            "bank_date": bank_tx.transaction_date,
                            "bank_code": bank_tx.transaction_code,
                            "journal_date": journal_tx.journal_date,
                            "journal_id": journal_tx.journal_id,
                            "journal_number": journal_tx.journal_number,
                            "amount": bank_tx.debit_amount,
                            "days_diff": (
                                journal_tx.journal_date - bank_tx.transaction_date
                            ).days,
                        }
                    )

                    unmatched_bank.remove(bank_tx)
                    unmatched_journal.remove(journal_tx)
                    break

        return unmatched_bank, unmatched_journal, matches

    def reconcile_by_bank(
        self, year: int, month: int, bank_id: int
    ) -> Dict:
        """
        Reconcilia un banco específico para un período

        Returns:
            Dict con resumen y detalles de la conciliación
        """
        # Obtener transacciones
        account_code = BANK_ACCOUNT_MAP.get(bank_id)
        if not account_code:
            return {
                "success": False,
                "error": f"Banco {bank_id} no configurado",
            }

        bank_txs = self.get_bank_debits_detailed(year, month, bank_id)
        journal_txs = self.get_journal_credits_detailed(year, month, account_code)

        # Calcular totales
        total_bank = sum(tx.debit_amount for tx in bank_txs)
        total_journal = sum(tx.credit_amount for tx in journal_txs)
        difference = total_bank - total_journal

        # Intentar matching
        unmatched_bank, unmatched_journal, matches = self.match_transactions(
            bank_txs, journal_txs
        )

        return {
            "success": True,
            "bank_id": bank_id,
            "account_code": account_code,
            "period": f"{year}-{month:02d}",
            "summary": {
                "total_bank_debits": total_bank,
                "total_journal_credits": total_journal,
                "difference": difference,
                "is_balanced": abs(difference) < 0.01,
                "bank_transaction_count": len(bank_txs),
                "journal_transaction_count": len(journal_txs),
                "matched_count": len(matches),
            },
            "matched_transactions": matches,
            "unmatched_bank": unmatched_bank,
            "unmatched_journal": unmatched_journal,
            "all_bank_transactions": bank_txs,
            "all_journal_transactions": journal_txs,
        }
