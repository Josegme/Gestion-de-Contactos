"""
Configuración del sistema.
Este archivo está preparado para funcionar tanto como script Python
como ejecutable compilado con PyInstaller.
"""

import os
import sys
import logging
from datetime import datetime

# Detectar si está corriendo como .exe compilado o como script Python
if getattr(sys, 'frozen', False):
    # Corriendo como .exe compilado con PyInstaller
    BASE_DIR = os.path.dirname(sys.executable)
    RUNNING_AS_EXE = True
else:
    # Corriendo como script Python normal
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    RUNNING_AS_EXE = False

# Directorios de la aplicación
DATA_DIR = os.path.join(BASE_DIR, 'data')
EXPORTS_DIR = os.path.join(BASE_DIR, 'exports')
BACKUPS_DIR = os.path.join(BASE_DIR, 'backups')
LOGS_DIR = os.path.join(BASE_DIR, 'logs')

# Archivos
DB_PATH = os.path.join(DATA_DIR, 'contactos.db')
LOG_FILE = os.path.join(LOGS_DIR, f'app_{datetime.now().strftime("%Y%m%d")}.log')

# Crear directorios si no existen
for directory in [DATA_DIR, EXPORTS_DIR, BACKUPS_DIR, LOGS_DIR]:
    os.makedirs(directory, exist_ok=True)

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# Información de la aplicación
APP_NAME = "Gestión de Contactos Empresariales"
APP_VERSION = "1.0.0"
APP_AUTHOR = "José Gustavo M. Escobar"
APP_DESCRIPTION = "Sistema de gestión de contactos empresariales"

# Configuración de backup
MAX_BACKUPS = 10  # Mantener solo los últimos 10 backups

# Configuración de búsqueda
SEARCH_DEBOUNCE_MS = 300  # Milisegundos de espera antes de buscar

# Configuración de exportación
EXCEL_MAX_COL_WIDTH = 50  # Ancho máximo de columnas en Excel
PDF_FONT_SIZE_MIN = 6     # Tamaño mínimo de fuente en PDF
PDF_FONT_SIZE_MAX = 10    # Tamaño máximo de fuente en PDF

# Configuración de base de datos
DB_TIMEOUT = 10  # Segundos de timeout para operaciones de BD

# Rubros predefinidos (se insertan automáticamente en la primera ejecución)
RUBROS_INICIALES = [
    "Agroindustria",
    "Comercio",
    "Construcción",
    "Inmobiliarias",
    "Forestal",
    "Industrias",
    "Transporte y Servicios",
    "Automotriz",
    "Turismo",
    "Tecnología",
    "Salud",
    "VARIOS (Ambiente y Sustentabilidad, Profesionales, Instituciones, Educación)"
]

# Obtener logger para este módulo
logger = logging.getLogger(__name__)
logger.info(f"Aplicación iniciada. Modo: {'EXE' if RUNNING_AS_EXE else 'Script Python'}")
logger.info(f"Directorio base: {BASE_DIR}")

