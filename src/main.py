from database.connection import DatabaseConnection


def main():
    """Función principal"""
    print("Iniciando aplicación de conciliación bancaria...")
    print("-" * 50)

    # Crear conexión a base de datos
    db = DatabaseConnection()

    # Intentar conectar
    print("Conectando a la base de datos...")
    if db.connect():
        print("✓ Conexión exitosa a la base de datos")
        print(f"  Host: {db.config.DB_HOST}")
        print(f"  Puerto: {db.config.DB_PORT}")
        print(f"  Base de datos: {db.config.DB_NAME}")
        db.disconnect()
    else:
        print("✗ Error al conectar a la base de datos")
        print("  Verifica las credenciales en el archivo .env")

    print("-" * 50)


if __name__ == "__main__":
    main()
