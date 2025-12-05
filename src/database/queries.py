"""
Consultas SQL optimizadas para conciliación bancaria
"""

# Mapeo de bancos (ID) a cuentas contables (account_code)
# Basado en la estructura actual de la BD sas_local
BANK_ACCOUNT_MAP = {
    1: 1120002,  # BNB-1 → BANCO NACIONAL DE BOLIVIA
    2: 1120004,  # BNB-2 → BANCO NACIONAL DE BOLIVIA S.A. CTA-2
    3: 1120003,  # BCP → BANCO DE CREDITO
    4: 1120006,  # UNION → BANCO UNION S.A.
    # 5: 1120022 se usa solo si existe bank_id=5 en la tabla banks
}


# Créditos bancarios (ingresos al banco)
QUERY_BANK_CREDITS = """
SELECT
    bt.bank_id,
    SUM(bt.credit_amount) as total_amount
FROM
    bank_transactions bt
WHERE
    YEAR(bt.transaction_date) = %s
    AND MONTH(bt.transaction_date) = %s
    AND bt.bank_id IN ({bank_ids})
GROUP BY
    bt.bank_id
ORDER BY
    bt.bank_id
"""

# Débitos bancarios (egresos del banco)
QUERY_BANK_DEBITS = """
SELECT
    bt.bank_id,
    SUM(bt.debit_amount) as total_amount
FROM
    bank_transactions bt
WHERE
    YEAR(bt.transaction_date) = %s
    AND MONTH(bt.transaction_date) = %s
    AND bt.bank_id IN ({bank_ids})
GROUP BY
    bt.bank_id
ORDER BY
    bt.bank_id
"""

# Débitos en contabilidad (cargos a cuentas bancarias)
QUERY_JOURNAL_DEBITS = """
SELECT
    jd.account_code,
    SUM(jd.debit) as total_amount
FROM
    journal_details jd
    INNER JOIN journals j ON j.id = jd.journal_id
WHERE
    YEAR(j.date) = %s
    AND MONTH(j.date) = %s
    AND jd.account_code IN ({account_codes})
    AND jd.debit > 0
GROUP BY
    jd.account_code
ORDER BY
    jd.account_code
"""

# Créditos en contabilidad (abonos a cuentas bancarias)
QUERY_JOURNAL_CREDITS = """
SELECT
    jd.account_code,
    SUM(jd.credit) as total_amount
FROM
    journal_details jd
    INNER JOIN journals j ON j.id = jd.journal_id
WHERE
    YEAR(j.date) = %s
    AND MONTH(j.date) = %s
    AND jd.account_code IN ({account_codes})
    AND jd.credit > 0
GROUP BY
    jd.account_code
ORDER BY
    jd.account_code
"""
