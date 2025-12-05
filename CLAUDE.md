# Bank Reconciliation - Automatización de Conciliación Bancaria

## Descripción del Proyecto

Sistema de automatización de conciliación bancaria desarrollado con Python, siguiendo principios de código limpio:
- **KISS** (Keep It Simple, Stupid): Código simple y directo
- **DRY** (Don't Repeat Yourself): Sin duplicación de lógica
- **SOLID**: Diseño orientado a objetos flexible y mantenible

## Stack Tecnológico

- **Python 3.12**: Lenguaje principal
- **uv**: Gestor de dependencias y paquetes
- **MySQL**: Base de datos relacional
- **python-dotenv**: Gestión de variables de entorno
- **mysql-connector-python**: Driver para conexión a MySQL

## Estructura del Proyecto

```
bank-reconciliation/
├── src/
│   ├── __init__.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py             # Configuración centralizada
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py           # Conexión a MySQL
│   │   └── queries.py              # Queries SQL optimizadas
│   ├── reconciliation/
│   │   ├── __init__.py
│   │   ├── models.py               # Modelos de datos (dataclasses)
│   │   ├── credit_reconciliation.py # Créditos vs Débitos
│   │   └── debit_reconciliation.py  # Débitos vs Créditos
│   ├── run_credit_reconciliation.py
│   └── run_debit_reconciliation.py
├── reconcile_credits.py            # Ejecutable: Conciliación de créditos
├── reconcile_debits.py             # Ejecutable: Conciliación de débitos
├── .env                            # Variables de entorno (NO versionado)
├── .env.example                    # Plantilla de variables
├── .gitignore
├── pyproject.toml
└── CLAUDE.md                       # Esta documentación
```

## Configuración Inicial

### 1. Instalación de Dependencias

El proyecto ya incluye las dependencias instaladas con:
```bash
uv add mysql-connector-python python-dotenv
```

### 2. Variables de Entorno

Copia el archivo `.env.example` a `.env` y configura tus credenciales:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=tu_password
DB_NAME=bank_reconciliation
APP_ENV=development
APP_DEBUG=True
```

### 3. Preparar Base de Datos MySQL

Crea la base de datos en MySQL:
```sql
CREATE DATABASE bank_reconciliation;
USE bank_reconciliation;
```

## Ejecución

### 1. Conciliación de Créditos (Créditos Banco vs Débitos Contables)

**Resumen general por banco:**
```bash
uv run reconcile_credits.py 2025 2
```

**Parámetros:**
- `2025` = año
- `2` = mes (1-12)

**Ejemplo:**
```bash
uv run reconcile_credits.py 2025 2    # Febrero 2025
```

**Salida:** Resumen por banco sin reporte CSV

---

### 2. Conciliación de Débitos (Débitos Banco vs Créditos Contables)

**Resumen general por banco:**
```bash
uv run reconcile_debits.py 2025 2
```

**Parámetros:**
- `2025` = año
- `2` = mes (1-12)

**Ejemplo:**
```bash
uv run reconcile_debits.py 2025 2    # Febrero 2025
```

**Salida:** Resumen por banco sin reporte CSV

---

### 3. Conciliación Detallada con Matching (Reporte CSV Lado a Lado)

**Reporte detallado con matching automático de transacciones por banco:**
```bash
uv run src/run_transaction_reconciliation.py 2025 3 1
```

**Parámetros:**
- `2025` = año
- `3` = mes (1-12)
- `1` = bank_id (ID del banco: 1, 2, 3, 4, etc.)

**Ejemplos:**
```bash
uv run src/run_transaction_reconciliation.py 2025 3 1    # Marzo 2025, Banco 1
uv run src/run_transaction_reconciliation.py 2025 2 2    # Febrero 2025, Banco 2
uv run src/run_transaction_reconciliation.py 2025 12 3   # Diciembre 2025, Banco 3
```

**Salida:**
- Resumen de conciliación por banco
- **Reporte CSV:** `lado_a_lado_YYYYMM_bancoN.csv` en carpeta `reports/`
- Detalles de transacciones:
  - **MATCH EXACTO:** Débito banco = Crédito contable (mismo día, monto exacto)
  - **MATCH SUMA:** Múltiples débitos banco suman un crédito contable
  - **MATCH MONTO:** Mismo monto en diferentes días
  - **TRANSACCIONES SIN RECONCILIAR:** Banco vs Contabilidad (diferencias)

**Características:**
- Detecta y excluye transacciones neteadas (débito + devolución = 0 mismo día)
- Matching automático de múltiples criterios
- Reportes CSV con lado a lado para análisis visual
- Muestra todas las transacciones sin conciliar para auditoría

**Reporte CSV incluye:**
```
REPORTE DE CONCILIACIÓN LADO A LADO
Período: 2025-03
Banco ID: 1 - Cuenta: 1120002
Fecha Generación: YYYY-MM-DD HH:MM:SS

RESUMEN GENERAL
Total Débitos Banco: $X,XXX.XX
Total Créditos Contables: $X,XXX.XX
Diferencia: $X,XXX.XX
Estado: ✓ RECONCILIADO / ✗ NO RECONCILIADO
Matches realizados: N

TRANSACCIONES RECONCILIADAS
[Detalle de cada match con transacciones de banco y contabilidad]

TRANSACCIONES SIN RECONCILIAR
[Banco | Contabilidad - Diferencias encontradas]
```

## Conceptos de Conciliación Bancaria

### 1. Conciliación de Créditos
- **Lado Banco:** Créditos (ingresos)
- **Lado Contable:** Débitos en cuentas bancarias
- **Fórmula:** Créditos Banco = Débitos Contables

### 2. Conciliación de Débitos
- **Lado Banco:** Débitos (egresos)
- **Lado Contable:** Créditos en cuentas bancarias
- **Fórmula:** Débitos Banco = Créditos Contables

## Arquitectura y Principios

### Modelos (src/reconciliation/models.py)
Dataclasses para tipado fuerte:
- `BankReconciliationResult`: Resultado por banco
- `ReconciliationSummary`: Resumen general

### Base de Datos (src/database/)
- **connection.py**: Manejo de conexión MySQL
- **queries.py**: Queries SQL optimizadas y mapeo de bancos

### Módulos de Conciliación (src/reconciliation/)
- **credit_reconciliation.py**: Créditos vs Débitos
  - `get_bank_credits()`: Obtiene créditos del banco
  - `get_journal_debits()`: Obtiene débitos contables
  - `reconcile()`: Compara ambos lados
  - `get_summary()`: Resumen ejecutivo

- **debit_reconciliation.py**: Débitos vs Créditos
  - `get_bank_debits()`: Obtiene débitos del banco
  - `get_journal_credits()`: Obtiene créditos contables
  - `reconcile()`: Compara ambos lados
  - `get_summary()`: Resumen ejecutivo

### Ejecutables (src/run_*.py)
- `run_credit_reconciliation.py`: Lógica de ejecución
- `run_debit_reconciliation.py`: Lógica de ejecución

## Principios Aplicados

### KISS
- Clases simples con una responsabilidad clara
- Métodos cortos y directos
- Sin abstracciones innecesarias

### DRY
- Configuración centralizada en `settings.py`
- Lógica de conexión en una sola clase
- Métodos reutilizables

### SOLID

#### Single Responsibility (S)
- `DatabaseConnection`: Solo maneja conexión a BD
- `Config`: Solo proporciona configuración
- `main()`: Solo orquesta el flujo

#### Open/Closed (O)
- Estructura preparada para extensión con nuevas funcionalidades
- Servicios pueden agregarse sin modificar código existente

#### Liskov Substitution (L)
- Métodos siguen contratos consistentes
- `is_connected()` siempre devuelve bool

#### Interface Segregation (I)
- `DatabaseConnection` solo expone lo necesario
- Métodos públicos claros y específicos

#### Dependency Inversion (D)
- `main.py` depende de abstracciones (`DatabaseConnection`)
- No está acoplado a detalles de implementación

## Características Implementadas

✓ Tres módulos de conciliación:
  - Conciliación de Créditos (resumen)
  - Conciliación de Débitos (resumen)
  - Conciliación Detallada (matching con CSV)
✓ Créditos vs Débitos y Débitos vs Créditos
✓ Soporte para múltiples bancos
✓ Consultas SQL optimizadas (GROUP BY, índices)
✓ Modelos con dataclasses para tipado fuerte
✓ Resumen ejecutivo con métricas generales
✓ Detalles por banco con diferencias
✓ **Filtrado de transacciones neteadas** (débito + devolución = 0)
✓ Matching automático de múltiples criterios:
  - Match exacto (mismo día, monto igual)
  - Match por suma (múltiples débitos = un crédito)
  - Match por monto (mismo monto, días diferentes)
  - Match aproximado (rango 95-105%)
✓ Reportes CSV lado a lado para análisis visual
✓ Auditoría completa de transacciones sin conciliar
✓ Búsqueda flexible por año, mes y banco
✓ PEP 8 y buenas prácticas Python

## Estructura de Código

- **Separación de responsabilidades**: Cada módulo una tarea específica
- **Reutilizable**: Clases sin dependencia del main
- **Tipo-safe**: Dataclasses para modelos
- **Testeable**: Fácil de testear cada componente

## Próximos Pasos

1. **Tests unitarios**: Pruebas para cada módulo
2. **Auditoría detallada**: Transacciones individuales sin reconciliar
3. **Exportar reportes**: JSON, CSV, PDF
4. **API REST**: FastAPI con endpoints
5. **Alertas**: Notificaciones automáticas
6. **Histórico**: Guardar reconciliaciones pasadas

## Notas Importantes

- El archivo `.env` NO debe versionarse (está en `.gitignore`)
- Siempre usar `.env.example` como referencia
- Logs en modo debug útiles para desarrollo
- La estructura es escalable sin sobreingeniería

## Troubleshooting

### Error de conexión
- Verifica que MySQL esté corriendo
- Confirma credenciales en `.env`
- Asegúrate que la base de datos existe

### Variables de entorno no cargadas
- Confirma que `.env` existe en la raíz del proyecto
- Reinicia la aplicación
- Verifica ruta relativa del `.env`

