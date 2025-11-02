"""
Servicio de backup y restauración.
Gestiona copias de seguridad automáticas y restauración de backups.
"""

import os
import shutil
import logging
import zipfile
from datetime import datetime
from typing import Tuple, List, Dict, Any
from pathlib import Path

import config

logger = logging.getLogger(__name__)


class BackupService:
    """
    Servicio para gestión de backups de la base de datos.
    Permite crear, restaurar y listar backups.
    """
    
    def __init__(self):
        """Inicializa el servicio de backup"""
        self.backups_dir = config.BACKUPS_DIR
        self.max_backups = config.MAX_BACKUPS
        self.db_path = config.DB_PATH
    
    def crear_backup(self) -> Tuple[bool, str]:
        """
        Crea copia de seguridad de la base de datos.
        
        Returns:
            Tuple(éxito: bool, mensaje/ruta_archivo: str)
        """
        try:
            # Verificar que existe la base de datos
            if not os.path.exists(self.db_path):
                error_msg = "No se encontró la base de datos para hacer backup"
                logger.error(error_msg)
                return False, error_msg
            
            # Generar nombre de archivo con timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"backup_{timestamp}.db"
            backup_path = os.path.join(self.backups_dir, backup_filename)
            
            # Copiar archivo de base de datos
            shutil.copy2(self.db_path, backup_path)
            logger.info(f"Backup creado: {backup_path}")
            
            # Si el archivo es grande (> 10MB), comprimir
            tamaño_mb = os.path.getsize(backup_path) / (1024 * 1024)
            if tamaño_mb > 10:
                zip_path = backup_path.replace('.db', '.zip')
                with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    zipf.write(backup_path, backup_filename)
                
                # Eliminar el .db sin comprimir
                os.remove(backup_path)
                backup_path = zip_path
                logger.info(f"Backup comprimido: {backup_path}")
            
            # Limpiar backups antiguos
            self._limpiar_backups_antiguos()
            
            return True, backup_path
            
        except Exception as e:
            error_msg = f"Error al crear backup: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return False, error_msg
    
    def restaurar_backup(self, ruta_backup: str) -> Tuple[bool, str]:
        """
        Restaura base de datos desde un backup.
        
        Args:
            ruta_backup: Ruta del archivo de backup (.db o .zip)
            
        Returns:
            Tuple(éxito: bool, mensaje: str)
        """
        try:
            # Verificar que existe el backup
            if not os.path.exists(ruta_backup):
                error_msg = f"El archivo de backup no existe: {ruta_backup}"
                logger.error(error_msg)
                return False, error_msg
            
            # Crear backup de la BD actual antes de restaurar
            backup_previo, mensaje = self.crear_backup()
            if backup_previo:
                logger.info(f"Backup previo creado antes de restaurar: {mensaje}")
            else:
                logger.warning(f"No se pudo crear backup previo: {mensaje}")
            
            # Si es un ZIP, extraer primero
            archivo_db_temp = None
            if ruta_backup.endswith('.zip'):
                # Extraer el .db del ZIP
                with zipfile.ZipFile(ruta_backup, 'r') as zipf:
                    # Obtener el nombre del archivo dentro del ZIP
                    archivos_en_zip = zipf.namelist()
                    if not archivos_en_zip:
                        return False, "El archivo ZIP está vacío"
                    
                    # Extraer a un archivo temporal
                    archivo_db_temp = os.path.join(self.backups_dir, f"temp_restore_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db")
                    with zipf.open(archivos_en_zip[0]) as source, open(archivo_db_temp, 'wb') as target:
                        target.write(source.read())
                    
                    ruta_backup_real = archivo_db_temp
            else:
                ruta_backup_real = ruta_backup
            
            # Cerrar conexiones a la BD si están abiertas
            from database.connection import DatabaseConnection
            db = DatabaseConnection()
            db.close()
            
            # Esperar un momento para asegurar que se cerró
            import time
            time.sleep(0.5)
            
            # Copiar el backup sobre la BD actual
            shutil.copy2(ruta_backup_real, self.db_path)
            
            # Limpiar archivo temporal si se creó
            if archivo_db_temp and os.path.exists(archivo_db_temp):
                try:
                    os.remove(archivo_db_temp)
                except Exception:
                    pass
            
            # Verificar integridad de la BD restaurada
            if not self._verificar_integridad_bd():
                # Si falla, intentar restaurar el backup previo
                if backup_previo:
                    logger.warning("BD restaurada no es válida, restaurando backup previo...")
                    self.restaurar_backup(mensaje)
                return False, "La base de datos restaurada no es válida"
            
            logger.info(f"Backup restaurado exitosamente desde: {ruta_backup}")
            return True, "Backup restaurado exitosamente"
            
        except Exception as e:
            error_msg = f"Error al restaurar backup: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return False, error_msg
    
    def listar_backups(self) -> List[Dict[str, Any]]:
        """
        Lista todos los backups disponibles con información.
        
        Returns:
            Lista de Dict con: ruta, fecha, tamaño, válido
        """
        backups = []
        
        try:
            if not os.path.exists(self.backups_dir):
                return backups
            
            for archivo in os.listdir(self.backups_dir):
                if not (archivo.endswith('.db') or archivo.endswith('.zip')):
                    continue
                
                ruta_completa = os.path.join(self.backups_dir, archivo)
                
                try:
                    # Obtener información del archivo
                    stat = os.stat(ruta_completa)
                    tamaño = stat.st_size
                    fecha_creacion = datetime.fromtimestamp(stat.st_mtime)
                    
                    # Extraer fecha del nombre si es posible
                    fecha_str = fecha_creacion.strftime("%Y-%m-%d %H:%M:%S")
                    
                    # Verificar si es válido (si es .db)
                    es_valido = True
                    if archivo.endswith('.db'):
                        # Verificar que sea un archivo SQLite válido
                        es_valido = self._verificar_archivo_db(ruta_completa)
                    elif archivo.endswith('.zip'):
                        # Verificar que el ZIP contiene un .db válido
                        es_valido = self._verificar_zip_backup(ruta_completa)
                    
                    backups.append({
                        'ruta': ruta_completa,
                        'nombre': archivo,
                        'fecha': fecha_str,
                        'fecha_timestamp': stat.st_mtime,
                        'tamaño': tamaño,
                        'tamaño_formateado': self._formatear_tamaño(tamaño),
                        'valido': es_valido
                    })
                    
                except Exception as e:
                    logger.warning(f"Error al procesar backup {archivo}: {str(e)}")
                    continue
            
            # Ordenar por fecha (más recientes primero)
            backups.sort(key=lambda x: x['fecha_timestamp'], reverse=True)
            
        except Exception as e:
            logger.error(f"Error al listar backups: {str(e)}")
        
        return backups
    
    def _limpiar_backups_antiguos(self):
        """
        Elimina backups antiguos manteniendo solo los últimos N backups.
        """
        try:
            backups = self.listar_backups()
            
            if len(backups) > self.max_backups:
                # Eliminar los más antiguos
                backups_a_eliminar = backups[self.max_backups:]
                for backup in backups_a_eliminar:
                    try:
                        os.remove(backup['ruta'])
                        logger.info(f"Backup antiguo eliminado: {backup['nombre']}")
                    except Exception as e:
                        logger.warning(f"No se pudo eliminar backup {backup['nombre']}: {str(e)}")
                        
        except Exception as e:
            logger.error(f"Error al limpiar backups antiguos: {str(e)}")
    
    def _verificar_integridad_bd(self) -> bool:
        """
        Verifica la integridad de la base de datos.
        
        Returns:
            True si la BD es válida, False en caso contrario
        """
        try:
            import sqlite3
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Verificar integridad
            cursor.execute("PRAGMA integrity_check")
            result = cursor.fetchone()
            
            conn.close()
            
            # Si el resultado es 'ok', la BD es válida
            return result[0] == 'ok'
            
        except Exception as e:
            logger.error(f"Error al verificar integridad de BD: {str(e)}")
            return False
    
    def _verificar_archivo_db(self, ruta: str) -> bool:
        """
        Verifica que un archivo sea una base de datos SQLite válida.
        
        Args:
            ruta: Ruta del archivo
            
        Returns:
            True si es válido
        """
        try:
            import sqlite3
            conn = sqlite3.connect(ruta)
            cursor = conn.cursor()
            
            # Intentar leer una tabla
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' LIMIT 1")
            cursor.fetchone()
            
            conn.close()
            return True
            
        except Exception:
            return False
    
    def _verificar_zip_backup(self, ruta: str) -> bool:
        """
        Verifica que un ZIP contenga un backup válido.
        
        Args:
            ruta: Ruta del archivo ZIP
            
        Returns:
            True si es válido
        """
        try:
            with zipfile.ZipFile(ruta, 'r') as zipf:
                archivos = zipf.namelist()
                if not archivos:
                    return False
                
                # Extraer temporalmente y verificar
                archivo_temp = os.path.join(self.backups_dir, f"temp_verify_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db")
                
                try:
                    with zipf.open(archivos[0]) as source, open(archivo_temp, 'wb') as target:
                        target.write(source.read())
                    
                    es_valido = self._verificar_archivo_db(archivo_temp)
                    
                    # Limpiar
                    if os.path.exists(archivo_temp):
                        os.remove(archivo_temp)
                    
                    return es_valido
                except Exception:
                    if os.path.exists(archivo_temp):
                        os.remove(archivo_temp)
                    return False
                    
        except Exception:
            return False
    
    def _formatear_tamaño(self, tamaño_bytes: int) -> str:
        """
        Formatea el tamaño en unidades legibles.
        
        Args:
            tamaño_bytes: Tamaño en bytes
            
        Returns:
            String formateado
        """
        if tamaño_bytes < 1024:
            return f"{tamaño_bytes} B"
        elif tamaño_bytes < 1024 * 1024:
            return f"{tamaño_bytes / 1024:.1f} KB"
        elif tamaño_bytes < 1024 * 1024 * 1024:
            return f"{tamaño_bytes / (1024 * 1024):.1f} MB"
        else:
            return f"{tamaño_bytes / (1024 * 1024 * 1024):.1f} GB"
