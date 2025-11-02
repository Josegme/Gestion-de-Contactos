"""
Módulo de conexión a la base de datos SQLite.
Implementa patrón Singleton para una única instancia de conexión.
"""

import sqlite3
import logging
from typing import Optional
import config

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """
    Clase Singleton para manejar la conexión a la base de datos SQLite.
    Garantiza una única instancia de conexión en toda la aplicación.
    """
    
    _instance: Optional['DatabaseConnection'] = None
    _connection: Optional[sqlite3.Connection] = None
    
    def __new__(cls):
        """Patrón Singleton: retorna la misma instancia siempre"""
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Inicializa la conexión si no existe"""
        if self._connection is None:
            self.connect()
    
    def connect(self) -> sqlite3.Connection:
        """
        Establece conexión con la base de datos SQLite.
        
        Returns:
            sqlite3.Connection: Objeto de conexión
            
        Raises:
            sqlite3.Error: Si no se puede conectar a la base de datos
        """
        try:
            if self._connection is None:
                self._connection = sqlite3.connect(
                    config.DB_PATH,
                    timeout=config.DB_TIMEOUT,
                    check_same_thread=False
                )
                # Activar claves foráneas
                self._connection.execute("PRAGMA foreign_keys = ON")
                self._connection.row_factory = sqlite3.Row  # Permite acceso por nombre
                logger.info(f"Conexión establecida con: {config.DB_PATH}")
            
            return self._connection
            
        except sqlite3.Error as e:
            logger.error(f"Error al conectar con la base de datos: {str(e)}")
            raise
    
    def get_connection(self) -> sqlite3.Connection:
        """
        Retorna la conexión activa. Si no existe, la crea.
        
        Returns:
            sqlite3.Connection: Objeto de conexión
        """
        if self._connection is None:
            return self.connect()
        return self._connection
    
    def close(self):
        """Cierra la conexión con la base de datos"""
        if self._connection:
            try:
                self._connection.close()
                logger.info("Conexión a la base de datos cerrada")
            except sqlite3.Error as e:
                logger.error(f"Error al cerrar conexión: {str(e)}")
            finally:
                self._connection = None
    
    def initialize_database(self):
        """
        Inicializa la base de datos creando todas las tablas necesarias
        e insertando los datos iniciales (rubros predefinidos).
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            logger.info("Inicializando base de datos...")
            
            # Crear tabla de rubros
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS rubros (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL UNIQUE,
                    activo INTEGER DEFAULT 1,
                    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Crear tabla de empresas
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS empresas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre_empresa TEXT NOT NULL,
                    id_rubro INTEGER,
                    localidad TEXT,
                    web TEXT,
                    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (id_rubro) REFERENCES rubros(id)
                )
            """)
            
            # Crear tabla de contactos
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS contactos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_empresa INTEGER NOT NULL,
                    nombre TEXT,
                    apellido TEXT,
                    cargo TEXT,
                    mail TEXT,
                    telefono TEXT,
                    redes_sociales TEXT,
                    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (id_empresa) REFERENCES empresas(id) ON DELETE CASCADE
                )
            """)
            
            # Crear tabla de columnas personalizadas
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS columnas_personalizadas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre_columna TEXT NOT NULL UNIQUE,
                    tipo_dato TEXT DEFAULT 'TEXT',
                    activo INTEGER DEFAULT 1,
                    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Crear tabla de datos personalizados
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS datos_personalizados (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_contacto INTEGER NOT NULL,
                    id_columna INTEGER NOT NULL,
                    valor TEXT,
                    FOREIGN KEY (id_contacto) REFERENCES contactos(id) ON DELETE CASCADE,
                    FOREIGN KEY (id_columna) REFERENCES columnas_personalizadas(id) ON DELETE CASCADE,
                    UNIQUE(id_contacto, id_columna)
                )
            """)
            
            # Crear índices para optimización
            indices = [
                "CREATE INDEX IF NOT EXISTS idx_empresa_nombre ON empresas(nombre_empresa)",
                "CREATE INDEX IF NOT EXISTS idx_empresa_rubro ON empresas(id_rubro)",
                "CREATE INDEX IF NOT EXISTS idx_contacto_empresa ON contactos(id_empresa)",
                "CREATE INDEX IF NOT EXISTS idx_contacto_mail ON contactos(mail)",
                "CREATE INDEX IF NOT EXISTS idx_contacto_apellido ON contactos(apellido)"
            ]
            
            for indice in indices:
                cursor.execute(indice)
            
            # Confirmar cambios
            conn.commit()
            logger.info("Tablas e índices creados correctamente")
            
            # Insertar rubros iniciales si no existen
            self._insertar_rubros_iniciales(cursor, conn)
            
            logger.info("Base de datos inicializada correctamente")
            
        except sqlite3.Error as e:
            logger.error(f"Error al inicializar base de datos: {str(e)}")
            if conn:
                conn.rollback()
            raise
    
    def _insertar_rubros_iniciales(self, cursor: sqlite3.Cursor, conn: sqlite3.Connection):
        """
        Inserta los rubros predefinidos si no existen.
        
        Args:
            cursor: Cursor de la base de datos
            conn: Conexión a la base de datos
        """
        try:
            # Verificar si ya hay rubros
            cursor.execute("SELECT COUNT(*) FROM rubros")
            count = cursor.fetchone()[0]
            
            if count == 0:
                logger.info("Insertando rubros iniciales...")
                for rubro in config.RUBROS_INICIALES:
                    try:
                        cursor.execute(
                            "INSERT INTO rubros (nombre, activo) VALUES (?, ?)",
                            (rubro, 1)
                        )
                    except sqlite3.IntegrityError:
                        # Si ya existe, continuar
                        logger.debug(f"Rubro '{rubro}' ya existe, omitiendo")
                        continue
                
                conn.commit()
                logger.info(f"Insertados {len(config.RUBROS_INICIALES)} rubros iniciales")
            else:
                logger.debug("Los rubros ya existen, omitiendo inserción")
                
        except sqlite3.Error as e:
            logger.error(f"Error al insertar rubros iniciales: {str(e)}")
            conn.rollback()
            raise
