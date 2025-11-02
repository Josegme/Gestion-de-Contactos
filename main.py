"""
Punto de entrada principal de la aplicación.
Gestión de Contactos Empresariales.
"""

import sys
import logging
from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtGui import QIcon
from database.connection import DatabaseConnection
from ui.main_window import MainWindow
import config


def main():
    """Función principal de la aplicación"""
    
    # Configurar logging
    logger = logging.getLogger(__name__)
    logger.info("="*50)
    logger.info(f"Iniciando {config.APP_NAME} v{config.APP_VERSION}")
    logger.info("="*50)
    
    try:
        # Crear aplicación Qt
        app = QApplication(sys.argv)
        app.setApplicationName(config.APP_NAME)
        app.setApplicationVersion(config.APP_VERSION)
        app.setOrganizationName(config.APP_AUTHOR)
        
        # Establecer icono de la aplicación (si existe)
        # if os.path.exists('icono.ico'):
        #     app.setWindowIcon(QIcon('icono.ico'))
        
        # Inicializar base de datos
        logger.info("Inicializando base de datos...")
        try:
            db = DatabaseConnection()
            db.initialize_database()
            logger.info("Base de datos inicializada correctamente")
        except Exception as e:
            logger.error(f"Error al inicializar base de datos: {str(e)}")
            QMessageBox.critical(
                None,
                "Error de Base de Datos",
                f"No se pudo inicializar la base de datos:\n{str(e)}\n\n"
                f"La aplicación se cerrará."
            )
            return 1
        
        # Crear y mostrar ventana principal
        logger.info("Creando ventana principal...")
        window = MainWindow()
        window.show()
        
        logger.info("Aplicación lista para usar")
        
        # Ejecutar aplicación
        exit_code = app.exec_()
        
        logger.info(f"Aplicación cerrada con código: {exit_code}")
        return exit_code
        
    except Exception as e:
        logger.exception(f"Error fatal en la aplicación: {str(e)}")
        QMessageBox.critical(
            None,
            "Error Fatal",
            f"Se produjo un error inesperado:\n{str(e)}\n\n"
            f"La aplicación se cerrará.\n\n"
            f"Revise el archivo de log para más detalles."
        )
        return 1


if __name__ == '__main__':
    sys.exit(main())
