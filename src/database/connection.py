import mysql.connector
from mysql.connector import Error
from config.settings import get_config


class DatabaseConnection:
    """Maneja la conexión a MySQL"""

    def __init__(self):
        self.config = get_config()
        self.connection = None

    def connect(self) -> bool:
        """
        Establece conexión con la base de datos

        Returns:
            bool: True si la conexión fue exitosa, False en caso contrario
        """
        try:
            self.connection = mysql.connector.connect(
                host=self.config.DB_HOST,
                port=self.config.DB_PORT,
                user=self.config.DB_USER,
                password=self.config.DB_PASSWORD,
                database=self.config.DB_NAME
            )

            if self.connection.is_connected():
                return True
            return False

        except Error as e:
            if self.config.APP_DEBUG:
                print(f"Error al conectar a la base de datos: {e}")
            return False

    def disconnect(self) -> None:
        """Cierra la conexión con la base de datos"""
        if self.connection and self.connection.is_connected():
            self.connection.close()

    def is_connected(self) -> bool:
        """Verifica si la conexión está activa"""
        if self.connection is None:
            return False
        return self.connection.is_connected()

    def execute_query(self, query: str, params: tuple = None, debug: bool = False):
        """
        Ejecuta una consulta a la base de datos

        Args:
            query: Consulta SQL
            params: Parámetros para la consulta preparada
            debug: Si True, imprime la query y parámetros

        Returns:
            list: Resultados de la consulta
        """
        try:
            if debug or self.config.APP_DEBUG:
                print(f"\n[DEBUG] Query: {query}")
                print(f"[DEBUG] Params: {params}\n")

            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(query, params or ())
            results = cursor.fetchall()
            cursor.close()
            return results
        except Error as e:
            if self.config.APP_DEBUG:
                print(f"Error al ejecutar consulta: {e}")
            return []
