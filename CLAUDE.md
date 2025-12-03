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
│   ├── main.py                 # Punto de entrada de la aplicación
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py         # Configuración centralizada
│   ├── database/
│   │   ├── __init__.py
│   │   └── connection.py       # Manejo de conexión a MySQL
│   └── services/
│       └── (servicios futuros)
├── .env                        # Variables de entorno (NO versionado)
├── .env.example               # Plantilla de variables de entorno
├── .gitignore                 # Exclusiones de git
├── pyproject.toml             # Configuración de uv
└── CLAUDE.md                  # Esta documentación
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

Para ejecutar la aplicación y verificar la conexión:

```bash
uv run src/main.py
```

Esto mostrará:
- ✓ Conexión exitosa a la base de datos (con detalles)
- ✗ Error si no se puede conectar

## Arquitectura y Principios

### Config (src/config/settings.py)
- **Responsabilidad única**: Gestionar configuración
- **Patrón**: Centralización de variables
- Carga automática de `.env`

### Database (src/database/connection.py)
- **Responsabilidad única**: Manejar conexión a BD
- **Métodos principales**:
  - `connect()`: Establece conexión
  - `disconnect()`: Cierra conexión
  - `is_connected()`: Verifica estado
  - `execute_query()`: Ejecuta consultas preparadas

### Main (src/main.py)
- Orquesta el flujo de la aplicación
- Punto de entrada simple y clara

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

## Próximos Pasos

1. **Crear modelos de datos**: Entidades para transacciones, cuentas, etc.
2. **Implementar servicios**: Lógica de conciliación
3. **Agregar repositorios**: Acceso a datos para cada entidad
4. **Crear CLI o API**: Interfaz de usuario
5. **Tests unitarios**: Cobertura de pruebas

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

