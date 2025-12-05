"""
Modelos de datos para conciliación bancaria
"""

from dataclasses import dataclass
from typing import Dict


@dataclass
class BankReconciliationResult:
    """Resultado de conciliación para un banco"""

    bank_id: int
    account_code: int
    bank_amount: float
    journal_amount: float
    difference: float
    is_balanced: bool


@dataclass
class ReconciliationSummary:
    """Resumen completo de conciliación para un período"""

    period: str
    total_banks: int
    balanced_banks: int
    unbalanced_banks: int
    total_bank_amount: float
    total_journal_amount: float
    total_difference: float
    is_fully_reconciled: bool
    details: Dict[int, BankReconciliationResult]
