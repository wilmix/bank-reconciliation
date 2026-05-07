#!/usr/bin/env python3
"""
Script para probar la conexión a la base de datos MySQL
"""

import sys
from pathlib import Path

# Agregar el directorio src al path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from database.connection import DatabaseConnection
from config.settings import get_config


def test_database_connection():
    """Prueba la conexión a la base de datos usando la configuración del .env"""

    print("🔍 Probando conexión a la base de datos...")
    print("=" * 50)

    # Obtener configuración
    config = get_config()

    print(f"📍 Host: {config.DB_HOST}")
    print(f"🔌 Puerto: {config.DB_PORT}")
    print(f"👤 Usuario: {config.DB_USER}")
    print(f"🗄️  Base de datos: {config.DB_NAME}")
    print(f"🔧 Debug: {config.APP_DEBUG}")
    print()

    # Crear conexión
    db = DatabaseConnection()

    try:
        # Intentar conectar
        print("⏳ Intentando conectar...")
        if db.connect():
            print("✅ ¡Conexión exitosa!")

            # Probar una consulta simple
            print("⏳ Probando consulta SELECT...")
            result = db.execute_query("SELECT VERSION() as version")
            if result:
                version = result[0]['version']
                print(f"✅ Consulta exitosa - MySQL versión: {version}")

                # Probar consulta en la base de datos específica
                print("⏳ Probando acceso a tablas...")
                tables_result = db.execute_query("SHOW TABLES")
                if tables_result:
                    print(f"✅ Acceso a tablas exitoso - {len(tables_result)} tablas encontradas")

                    # Mostrar algunas tablas como ejemplo
                    table_names = [row['Tables_in_' + config.DB_NAME] for row in tables_result[:5]]
                    print(f"📋 Primeras tablas: {', '.join(table_names)}")
                else:
                    print("⚠️  No se pudieron listar las tablas")

            else:
                print("❌ Error en consulta de prueba")

        else:
            print("❌ Error de conexión")
            return False

    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        return False

    finally:
        # Cerrar conexión
        db.disconnect()
        print("🔌 Conexión cerrada")

    print()
    print("🎉 ¡Prueba de conexión completada exitosamente!")
    return True


if __name__ == "__main__":
    success = test_database_connection()
    sys.exit(0 if success else 1)