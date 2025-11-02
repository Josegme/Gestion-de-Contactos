"""
Repositorio con operaciones CRUD para todas las entidades.
Manejo de transacciones y operaciones de base de datos.
"""

import sqlite3
import logging
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime

from database.connection import DatabaseConnection
from database.models import Rubro, Empresa, Contacto, ColumnaPersonalizada

logger = logging.getLogger(__name__)


class Repository:
    """
    Repositorio principal para operaciones CRUD.
    Proporciona métodos para todas las entidades del sistema.
    """
    
    def __init__(self):
        """Inicializa el repositorio con la conexión a la base de datos"""
        self.db = DatabaseConnection()
    
    # ========== OPERACIONES CON RUBROS ==========
    
    def crear_rubro(self, nombre: str, activo: bool = True) -> Tuple[bool, Optional[Rubro], str]:
        """
        Crea un nuevo rubro.
        
        Args:
            nombre: Nombre del rubro
            activo: Si el rubro está activo
            
        Returns:
            Tuple(éxito: bool, rubro: Rubro | None, mensaje: str)
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "INSERT INTO rubros (nombre, activo) VALUES (?, ?)",
                (nombre.strip(), 1 if activo else 0)
            )
            conn.commit()
            
            rubro_id = cursor.lastrowid
            logger.info(f"Rubro creado: {nombre} (ID: {rubro_id})")
            
            # Recuperar el rubro creado
            rubro = self.obtener_rubro_por_id(rubro_id)
            return True, rubro, "Rubro creado exitosamente"
            
        except sqlite3.IntegrityError:
            error_msg = f"Ya existe un rubro con el nombre '{nombre}'"
            logger.warning(error_msg)
            return False, None, error_msg
        except sqlite3.Error as e:
            logger.error(f"Error al crear rubro: {str(e)}")
            if conn:
                conn.rollback()
            return False, None, f"Error al crear rubro: {str(e)}"
    
    def obtener_rubro_por_id(self, rubro_id: int) -> Optional[Rubro]:
        """
        Obtiene un rubro por su ID.
        
        Args:
            rubro_id: ID del rubro
            
        Returns:
            Rubro o None si no existe
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM rubros WHERE id = ?", (rubro_id,))
            row = cursor.fetchone()
            
            if row:
                return Rubro(
                    id=row['id'],
                    nombre=row['nombre'],
                    activo=bool(row['activo']),
                    fecha_creacion=row['fecha_creacion']
                )
            return None
            
        except sqlite3.Error as e:
            logger.error(f"Error al obtener rubro: {str(e)}")
            return None
    
    def obtener_todos_rubros(self, solo_activos: bool = False) -> List[Rubro]:
        """
        Obtiene todos los rubros.
        
        Args:
            solo_activos: Si es True, solo retorna rubros activos
            
        Returns:
            Lista de rubros
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            if solo_activos:
                cursor.execute("SELECT * FROM rubros WHERE activo = 1 ORDER BY nombre")
            else:
                cursor.execute("SELECT * FROM rubros ORDER BY nombre")
            
            rubros = []
            for row in cursor.fetchall():
                rubros.append(Rubro(
                    id=row['id'],
                    nombre=row['nombre'],
                    activo=bool(row['activo']),
                    fecha_creacion=row['fecha_creacion']
                ))
            
            return rubros
            
        except sqlite3.Error as e:
            logger.error(f"Error al obtener rubros: {str(e)}")
            return []
    
    def actualizar_rubro(self, rubro_id: int, nombre: str) -> Tuple[bool, str]:
        """
        Actualiza el nombre de un rubro.
        
        Args:
            rubro_id: ID del rubro
            nombre: Nuevo nombre
            
        Returns:
            Tuple(éxito: bool, mensaje: str)
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "UPDATE rubros SET nombre = ? WHERE id = ?",
                (nombre.strip(), rubro_id)
            )
            conn.commit()
            
            if cursor.rowcount > 0:
                logger.info(f"Rubro actualizado: ID {rubro_id}")
                return True, "Rubro actualizado exitosamente"
            else:
                return False, "Rubro no encontrado"
                
        except sqlite3.IntegrityError:
            error_msg = f"Ya existe un rubro con el nombre '{nombre}'"
            logger.warning(error_msg)
            return False, error_msg
        except sqlite3.Error as e:
            logger.error(f"Error al actualizar rubro: {str(e)}")
            if conn:
                conn.rollback()
            return False, f"Error al actualizar rubro: {str(e)}"
    
    def toggle_rubro_activo(self, rubro_id: int) -> Tuple[bool, str]:
        """
        Cambia el estado activo/inactivo de un rubro.
        
        Args:
            rubro_id: ID del rubro
            
        Returns:
            Tuple(éxito: bool, mensaje: str)
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Obtener estado actual
            cursor.execute("SELECT activo FROM rubros WHERE id = ?", (rubro_id,))
            row = cursor.fetchone()
            
            if not row:
                return False, "Rubro no encontrado"
            
            nuevo_estado = 0 if row['activo'] else 1
            
            cursor.execute(
                "UPDATE rubros SET activo = ? WHERE id = ?",
                (nuevo_estado, rubro_id)
            )
            conn.commit()
            
            estado_texto = "activado" if nuevo_estado else "desactivado"
            logger.info(f"Rubro {estado_texto}: ID {rubro_id}")
            return True, f"Rubro {estado_texto} exitosamente"
            
        except sqlite3.Error as e:
            logger.error(f"Error al cambiar estado del rubro: {str(e)}")
            if conn:
                conn.rollback()
            return False, f"Error: {str(e)}"
    
    def contar_empresas_por_rubro(self, rubro_id: int) -> int:
        """
        Cuenta cuántas empresas usan un rubro.
        
        Args:
            rubro_id: ID del rubro
            
        Returns:
            Cantidad de empresas
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT COUNT(*) FROM empresas WHERE id_rubro = ?",
                (rubro_id,)
            )
            return cursor.fetchone()[0]
            
        except sqlite3.Error as e:
            logger.error(f"Error al contar empresas por rubro: {str(e)}")
            return 0
    
    def eliminar_rubro(self, rubro_id: int) -> Tuple[bool, str]:
        """
        Elimina permanentemente un rubro de la base de datos.
        
        Solo puede eliminarse si:
        - No tiene empresas asociadas
        - Está desactivado (por seguridad)
        
        Args:
            rubro_id: ID del rubro a eliminar
            
        Returns:
            Tuple(éxito: bool, mensaje: str)
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Verificar si existe
            rubro = self.obtener_rubro_por_id(rubro_id)
            if not rubro:
                return False, "Rubro no encontrado"
            
            # Verificar si está activo (por seguridad, solo eliminar desactivados)
            if rubro.activo:
                return False, "No se puede eliminar un rubro activo. Debe desactivarlo primero."
            
            # Verificar si tiene empresas asociadas
            cantidad = self.contar_empresas_por_rubro(rubro_id)
            if cantidad > 0:
                return False, f"No se puede eliminar el rubro porque tiene {cantidad} empresa(s) asociada(s)."
            
            # Eliminar el rubro
            cursor.execute("DELETE FROM rubros WHERE id = ?", (rubro_id,))
            conn.commit()
            
            logger.info(f"Rubro eliminado permanentemente: ID {rubro_id} - {rubro.nombre}")
            return True, f"Rubro '{rubro.nombre}' eliminado permanentemente"
            
        except sqlite3.Error as e:
            logger.error(f"Error al eliminar rubro: {str(e)}")
            if conn:
                conn.rollback()
            return False, f"Error al eliminar rubro: {str(e)}"
    
    # ========== OPERACIONES CON EMPRESAS ==========
    
    def crear_empresa(self, nombre_empresa: str, id_rubro: Optional[int] = None,
                     localidad: Optional[str] = None, web: Optional[str] = None) -> Tuple[bool, Optional[Empresa], str]:
        """
        Crea una nueva empresa.
        
        Args:
            nombre_empresa: Nombre de la empresa
            id_rubro: ID del rubro
            localidad: Localidad de la empresa
            web: Sitio web
            
        Returns:
            Tuple(éxito: bool, empresa: Empresa | None, mensaje: str)
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                """INSERT INTO empresas (nombre_empresa, id_rubro, localidad, web)
                   VALUES (?, ?, ?, ?)""",
                (nombre_empresa.strip(), id_rubro, localidad, web)
            )
            conn.commit()
            
            empresa_id = cursor.lastrowid
            logger.info(f"Empresa creada: {nombre_empresa} (ID: {empresa_id})")
            
            empresa = self.obtener_empresa_por_id(empresa_id)
            return True, empresa, "Empresa creada exitosamente"
            
        except sqlite3.Error as e:
            logger.error(f"Error al crear empresa: {str(e)}")
            if conn:
                conn.rollback()
            return False, None, f"Error al crear empresa: {str(e)}"
    
    def obtener_empresa_por_id(self, empresa_id: int) -> Optional[Empresa]:
        """
        Obtiene una empresa por su ID.
        
        Args:
            empresa_id: ID de la empresa
            
        Returns:
            Empresa o None si no existe
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM empresas WHERE id = ?", (empresa_id,))
            row = cursor.fetchone()
            
            if row:
                return Empresa(
                    id=row['id'],
                    nombre_empresa=row['nombre_empresa'],
                    id_rubro=row['id_rubro'],
                    localidad=row['localidad'],
                    web=row['web'],
                    fecha_creacion=row['fecha_creacion'],
                    fecha_modificacion=row['fecha_modificacion']
                )
            return None
            
        except sqlite3.Error as e:
            logger.error(f"Error al obtener empresa: {str(e)}")
            return None
    
    def obtener_todas_empresas(self) -> List[Empresa]:
        """
        Obtiene todas las empresas.
        
        Returns:
            Lista de empresas
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM empresas ORDER BY nombre_empresa")
            
            empresas = []
            for row in cursor.fetchall():
                empresas.append(Empresa(
                    id=row['id'],
                    nombre_empresa=row['nombre_empresa'],
                    id_rubro=row['id_rubro'],
                    localidad=row['localidad'],
                    web=row['web'],
                    fecha_creacion=row['fecha_creacion'],
                    fecha_modificacion=row['fecha_modificacion']
                ))
            
            return empresas
            
        except sqlite3.Error as e:
            logger.error(f"Error al obtener empresas: {str(e)}")
            return []
    
    def actualizar_empresa(self, empresa_id: int, nombre_empresa: str,
                          id_rubro: Optional[int] = None, localidad: Optional[str] = None,
                          web: Optional[str] = None) -> Tuple[bool, str]:
        """
        Actualiza una empresa.
        
        Args:
            empresa_id: ID de la empresa
            nombre_empresa: Nombre de la empresa
            id_rubro: ID del rubro
            localidad: Localidad
            web: Sitio web
            
        Returns:
            Tuple(éxito: bool, mensaje: str)
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                """UPDATE empresas 
                   SET nombre_empresa = ?, id_rubro = ?, localidad = ?, web = ?,
                       fecha_modificacion = CURRENT_TIMESTAMP
                   WHERE id = ?""",
                (nombre_empresa.strip(), id_rubro, localidad, web, empresa_id)
            )
            conn.commit()
            
            if cursor.rowcount > 0:
                logger.info(f"Empresa actualizada: ID {empresa_id}")
                return True, "Empresa actualizada exitosamente"
            else:
                return False, "Empresa no encontrada"
                
        except sqlite3.Error as e:
            logger.error(f"Error al actualizar empresa: {str(e)}")
            if conn:
                conn.rollback()
            return False, f"Error al actualizar empresa: {str(e)}"
    
    def eliminar_empresa(self, empresa_id: int) -> Tuple[bool, str]:
        """
        Elimina una empresa y todos sus contactos (CASCADE).
        
        Args:
            empresa_id: ID de la empresa
            
        Returns:
            Tuple(éxito: bool, mensaje: str)
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM empresas WHERE id = ?", (empresa_id,))
            conn.commit()
            
            if cursor.rowcount > 0:
                logger.info(f"Empresa eliminada: ID {empresa_id}")
                return True, "Empresa eliminada exitosamente"
            else:
                return False, "Empresa no encontrada"
                
        except sqlite3.Error as e:
            logger.error(f"Error al eliminar empresa: {str(e)}")
            if conn:
                conn.rollback()
            return False, f"Error al eliminar empresa: {str(e)}"
    
    def buscar_empresas_por_nombre(self, termino: str) -> List[Empresa]:
        """
        Busca empresas por nombre (búsqueda parcial, case-insensitive).
        
        Args:
            termino: Término de búsqueda
            
        Returns:
            Lista de empresas encontradas
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT * FROM empresas WHERE nombre_empresa LIKE ? ORDER BY nombre_empresa",
                (f"%{termino}%",)
            )
            
            empresas = []
            for row in cursor.fetchall():
                empresas.append(Empresa(
                    id=row['id'],
                    nombre_empresa=row['nombre_empresa'],
                    id_rubro=row['id_rubro'],
                    localidad=row['localidad'],
                    web=row['web'],
                    fecha_creacion=row['fecha_creacion'],
                    fecha_modificacion=row['fecha_modificacion']
                ))
            
            return empresas
            
        except sqlite3.Error as e:
            logger.error(f"Error al buscar empresas: {str(e)}")
            return []
    
    def obtener_empresas_por_rubro(self, rubro_id: int) -> List[Empresa]:
        """
        Obtiene todas las empresas de un rubro específico.
        
        Args:
            rubro_id: ID del rubro
            
        Returns:
            Lista de empresas
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT * FROM empresas WHERE id_rubro = ? ORDER BY nombre_empresa",
                (rubro_id,)
            )
            
            empresas = []
            for row in cursor.fetchall():
                empresas.append(Empresa(
                    id=row['id'],
                    nombre_empresa=row['nombre_empresa'],
                    id_rubro=row['id_rubro'],
                    localidad=row['localidad'],
                    web=row['web'],
                    fecha_creacion=row['fecha_creacion'],
                    fecha_modificacion=row['fecha_modificacion']
                ))
            
            return empresas
            
        except sqlite3.Error as e:
            logger.error(f"Error al obtener empresas por rubro: {str(e)}")
            return []
    
    def obtener_localidades_unicas(self) -> List[str]:
        """
        Obtiene lista de localidades únicas.
        
        Returns:
            Lista de localidades ordenadas alfabéticamente
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT DISTINCT localidad FROM empresas WHERE localidad IS NOT NULL AND localidad != '' ORDER BY localidad"
            )
            
            return [row[0] for row in cursor.fetchall()]
            
        except sqlite3.Error as e:
            logger.error(f"Error al obtener localidades: {str(e)}")
            return []
    
    # ========== OPERACIONES CON CONTACTOS ==========
    
    def crear_contacto(self, id_empresa: int, nombre: Optional[str] = None,
                      apellido: Optional[str] = None, cargo: Optional[str] = None,
                      mail: Optional[str] = None, telefono: Optional[str] = None,
                      redes_sociales: Optional[str] = None) -> Tuple[bool, Optional[Contacto], str]:
        """
        Crea un nuevo contacto.
        
        Args:
            id_empresa: ID de la empresa (obligatorio)
            nombre: Nombre del contacto
            apellido: Apellido del contacto
            cargo: Cargo del contacto
            mail: Email del contacto
            telefono: Teléfono del contacto
            redes_sociales: Redes sociales
            
        Returns:
            Tuple(éxito: bool, contacto: Contacto | None, mensaje: str)
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                """INSERT INTO contactos 
                   (id_empresa, nombre, apellido, cargo, mail, telefono, redes_sociales)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (id_empresa, nombre, apellido, cargo, mail, telefono, redes_sociales)
            )
            conn.commit()
            
            contacto_id = cursor.lastrowid
            logger.info(f"Contacto creado: ID {contacto_id}")
            
            contacto = self.obtener_contacto_por_id(contacto_id)
            return True, contacto, "Contacto creado exitosamente"
            
        except sqlite3.Error as e:
            logger.error(f"Error al crear contacto: {str(e)}")
            if conn:
                conn.rollback()
            return False, None, f"Error al crear contacto: {str(e)}"
    
    def obtener_contacto_por_id(self, contacto_id: int) -> Optional[Contacto]:
        """
        Obtiene un contacto por su ID.
        
        Args:
            contacto_id: ID del contacto
            
        Returns:
            Contacto o None si no existe
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM contactos WHERE id = ?", (contacto_id,))
            row = cursor.fetchone()
            
            if row:
                return Contacto(
                    id=row['id'],
                    id_empresa=row['id_empresa'],
                    nombre=row['nombre'],
                    apellido=row['apellido'],
                    cargo=row['cargo'],
                    mail=row['mail'],
                    telefono=row['telefono'],
                    redes_sociales=row['redes_sociales'],
                    fecha_creacion=row['fecha_creacion'],
                    fecha_modificacion=row['fecha_modificacion']
                )
            return None
            
        except sqlite3.Error as e:
            logger.error(f"Error al obtener contacto: {str(e)}")
            return None
    
    def obtener_contactos_por_empresa(self, empresa_id: int) -> List[Contacto]:
        """
        Obtiene todos los contactos de una empresa.
        
        Args:
            empresa_id: ID de la empresa
            
        Returns:
            Lista de contactos
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT * FROM contactos WHERE id_empresa = ? ORDER BY apellido, nombre",
                (empresa_id,)
            )
            
            contactos = []
            for row in cursor.fetchall():
                contactos.append(Contacto(
                    id=row['id'],
                    id_empresa=row['id_empresa'],
                    nombre=row['nombre'],
                    apellido=row['apellido'],
                    cargo=row['cargo'],
                    mail=row['mail'],
                    telefono=row['telefono'],
                    redes_sociales=row['redes_sociales'],
                    fecha_creacion=row['fecha_creacion'],
                    fecha_modificacion=row['fecha_modificacion']
                ))
            
            return contactos
            
        except sqlite3.Error as e:
            logger.error(f"Error al obtener contactos por empresa: {str(e)}")
            return []
    
    def obtener_todos_contactos(self) -> List[Contacto]:
        """
        Obtiene todos los contactos.
        
        Returns:
            Lista de contactos
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM contactos ORDER BY apellido, nombre")
            
            contactos = []
            for row in cursor.fetchall():
                contactos.append(Contacto(
                    id=row['id'],
                    id_empresa=row['id_empresa'],
                    nombre=row['nombre'],
                    apellido=row['apellido'],
                    cargo=row['cargo'],
                    mail=row['mail'],
                    telefono=row['telefono'],
                    redes_sociales=row['redes_sociales'],
                    fecha_creacion=row['fecha_creacion'],
                    fecha_modificacion=row['fecha_modificacion']
                ))
            
            return contactos
            
        except sqlite3.Error as e:
            logger.error(f"Error al obtener contactos: {str(e)}")
            return []
    
    def actualizar_contacto(self, contacto_id: int, nombre: Optional[str] = None,
                           apellido: Optional[str] = None, cargo: Optional[str] = None,
                           mail: Optional[str] = None, telefono: Optional[str] = None,
                           redes_sociales: Optional[str] = None) -> Tuple[bool, str]:
        """
        Actualiza un contacto.
        
        Args:
            contacto_id: ID del contacto
            nombre: Nombre del contacto
            apellido: Apellido del contacto
            cargo: Cargo del contacto
            mail: Email del contacto
            telefono: Teléfono del contacto
            redes_sociales: Redes sociales
            
        Returns:
            Tuple(éxito: bool, mensaje: str)
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                """UPDATE contactos 
                   SET nombre = ?, apellido = ?, cargo = ?, mail = ?, 
                       telefono = ?, redes_sociales = ?, fecha_modificacion = CURRENT_TIMESTAMP
                   WHERE id = ?""",
                (nombre, apellido, cargo, mail, telefono, redes_sociales, contacto_id)
            )
            conn.commit()
            
            if cursor.rowcount > 0:
                logger.info(f"Contacto actualizado: ID {contacto_id}")
                return True, "Contacto actualizado exitosamente"
            else:
                return False, "Contacto no encontrado"
                
        except sqlite3.Error as e:
            logger.error(f"Error al actualizar contacto: {str(e)}")
            if conn:
                conn.rollback()
            return False, f"Error al actualizar contacto: {str(e)}"
    
    def eliminar_contacto(self, contacto_id: int) -> Tuple[bool, str]:
        """
        Elimina un contacto.
        
        Args:
            contacto_id: ID del contacto
            
        Returns:
            Tuple(éxito: bool, mensaje: str)
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM contactos WHERE id = ?", (contacto_id,))
            conn.commit()
            
            if cursor.rowcount > 0:
                logger.info(f"Contacto eliminado: ID {contacto_id}")
                return True, "Contacto eliminado exitosamente"
            else:
                return False, "Contacto no encontrado"
                
        except sqlite3.Error as e:
            logger.error(f"Error al eliminar contacto: {str(e)}")
            if conn:
                conn.rollback()
            return False, f"Error al eliminar contacto: {str(e)}"
    
    def obtener_cargos_unicos(self) -> List[str]:
        """
        Obtiene lista de cargos únicos.
        
        Returns:
            Lista de cargos ordenados alfabéticamente
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT DISTINCT cargo FROM contactos WHERE cargo IS NOT NULL AND cargo != '' ORDER BY cargo"
            )
            
            return [row[0] for row in cursor.fetchall()]
            
        except sqlite3.Error as e:
            logger.error(f"Error al obtener cargos: {str(e)}")
            return []
    
    # ========== OPERACIONES CON DATOS PERSONALIZADOS ==========
    
    def obtener_contactos_con_datos_completos(self) -> List[Dict[str, Any]]:
        """
        Obtiene todos los contactos con datos de empresa, rubro y campos personalizados.
        
        Returns:
            Lista de diccionarios con todos los datos combinados
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            query = """
                SELECT 
                    c.id as contacto_id,
                    c.nombre, c.apellido, c.cargo, c.mail, c.telefono, c.redes_sociales,
                    e.id as empresa_id,
                    e.nombre_empresa,
                    e.localidad,
                    e.web,
                    r.id as rubro_id,
                    r.nombre as rubro_nombre
                FROM contactos c
                INNER JOIN empresas e ON c.id_empresa = e.id
                LEFT JOIN rubros r ON e.id_rubro = r.id
                ORDER BY e.nombre_empresa, c.apellido, c.nombre
            """
            
            cursor.execute(query)
            resultados = []
            
            for row in cursor.fetchall():
                resultado = {
                    'contacto_id': row['contacto_id'],
                    'nombre': row['nombre'],
                    'apellido': row['apellido'],
                    'cargo': row['cargo'],
                    'mail': row['mail'],
                    'telefono': row['telefono'],
                    'redes_sociales': row['redes_sociales'],
                    'empresa_id': row['empresa_id'],
                    'nombre_empresa': row['nombre_empresa'],
                    'localidad': row['localidad'],
                    'web': row['web'],
                    'rubro_id': row['rubro_id'],
                    'rubro_nombre': row['rubro_nombre']
                }
                
                # Agregar campos personalizados si existen
                cursor_personalizados = conn.cursor()
                cursor_personalizados.execute("""
                    SELECT cp.nombre_columna, dp.valor
                    FROM datos_personalizados dp
                    INNER JOIN columnas_personalizadas cp ON dp.id_columna = cp.id
                    WHERE dp.id_contacto = ? AND cp.activo = 1
                """, (row['contacto_id'],))
                
                for campo in cursor_personalizados.fetchall():
                    resultado[campo['nombre_columna']] = campo['valor']
                
                resultados.append(resultado)
            
            return resultados
            
        except sqlite3.Error as e:
            logger.error(f"Error al obtener contactos con datos completos: {str(e)}")
            return []
    
    # ========== OPERACIONES CON COLUMNAS PERSONALIZADAS ==========
    
    def crear_columna_personalizada(self, nombre_columna: str, tipo_dato: str = "TEXT",
                                   activo: bool = True) -> Tuple[bool, Optional[ColumnaPersonalizada], str]:
        """
        Crea una nueva columna personalizada.
        
        Args:
            nombre_columna: Nombre de la columna
            tipo_dato: Tipo de dato (TEXT, NUMBER, DATE, URL)
            activo: Si la columna está activa
            
        Returns:
            Tuple(éxito: bool, columna: ColumnaPersonalizada | None, mensaje: str)
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "INSERT INTO columnas_personalizadas (nombre_columna, tipo_dato, activo) VALUES (?, ?, ?)",
                (nombre_columna.strip(), tipo_dato, 1 if activo else 0)
            )
            conn.commit()
            
            columna_id = cursor.lastrowid
            logger.info(f"Columna personalizada creada: {nombre_columna} (ID: {columna_id})")
            
            columna = self.obtener_columna_personalizada_por_id(columna_id)
            return True, columna, "Columna personalizada creada exitosamente"
            
        except sqlite3.IntegrityError:
            error_msg = f"Ya existe una columna con el nombre '{nombre_columna}'"
            logger.warning(error_msg)
            return False, None, error_msg
        except sqlite3.Error as e:
            logger.error(f"Error al crear columna personalizada: {str(e)}")
            if conn:
                conn.rollback()
            return False, None, f"Error al crear columna personalizada: {str(e)}"
    
    def obtener_columna_personalizada_por_id(self, columna_id: int) -> Optional[ColumnaPersonalizada]:
        """
        Obtiene una columna personalizada por su ID.
        
        Args:
            columna_id: ID de la columna
            
        Returns:
            ColumnaPersonalizada o None si no existe
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM columnas_personalizadas WHERE id = ?", (columna_id,))
            row = cursor.fetchone()
            
            if row:
                return ColumnaPersonalizada(
                    id=row['id'],
                    nombre_columna=row['nombre_columna'],
                    tipo_dato=row['tipo_dato'],
                    activo=bool(row['activo']),
                    fecha_creacion=row['fecha_creacion']
                )
            return None
            
        except sqlite3.Error as e:
            logger.error(f"Error al obtener columna personalizada: {str(e)}")
            return None
    
    def obtener_todas_columnas_personalizadas(self, solo_activas: bool = False) -> List[ColumnaPersonalizada]:
        """
        Obtiene todas las columnas personalizadas.
        
        Args:
            solo_activas: Si es True, solo retorna columnas activas
            
        Returns:
            Lista de columnas personalizadas
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            if solo_activas:
                cursor.execute("SELECT * FROM columnas_personalizadas WHERE activo = 1 ORDER BY nombre_columna")
            else:
                cursor.execute("SELECT * FROM columnas_personalizadas ORDER BY nombre_columna")
            
            columnas = []
            for row in cursor.fetchall():
                columnas.append(ColumnaPersonalizada(
                    id=row['id'],
                    nombre_columna=row['nombre_columna'],
                    tipo_dato=row['tipo_dato'],
                    activo=bool(row['activo']),
                    fecha_creacion=row['fecha_creacion']
                ))
            
            return columnas
            
        except sqlite3.Error as e:
            logger.error(f"Error al obtener columnas personalizadas: {str(e)}")
            return []
    
    def actualizar_columna_personalizada(self, columna_id: int, nombre_columna: str) -> Tuple[bool, str]:
        """
        Actualiza el nombre de una columna personalizada.
        
        Args:
            columna_id: ID de la columna
            nombre_columna: Nuevo nombre
            
        Returns:
            Tuple(éxito: bool, mensaje: str)
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "UPDATE columnas_personalizadas SET nombre_columna = ? WHERE id = ?",
                (nombre_columna.strip(), columna_id)
            )
            conn.commit()
            
            if cursor.rowcount > 0:
                logger.info(f"Columna personalizada actualizada: ID {columna_id}")
                return True, "Columna personalizada actualizada exitosamente"
            else:
                return False, "Columna personalizada no encontrada"
                
        except sqlite3.IntegrityError:
            error_msg = f"Ya existe una columna con el nombre '{nombre_columna}'"
            logger.warning(error_msg)
            return False, error_msg
        except sqlite3.Error as e:
            logger.error(f"Error al actualizar columna personalizada: {str(e)}")
            if conn:
                conn.rollback()
            return False, f"Error al actualizar columna personalizada: {str(e)}"
    
    def toggle_columna_personalizada_activa(self, columna_id: int) -> Tuple[bool, str]:
        """
        Cambia el estado activo/inactivo de una columna personalizada.
        
        Args:
            columna_id: ID de la columna
            
        Returns:
            Tuple(éxito: bool, mensaje: str)
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Obtener estado actual
            cursor.execute("SELECT activo FROM columnas_personalizadas WHERE id = ?", (columna_id,))
            row = cursor.fetchone()
            
            if not row:
                return False, "Columna personalizada no encontrada"
            
            nuevo_estado = 0 if row['activo'] else 1
            
            cursor.execute(
                "UPDATE columnas_personalizadas SET activo = ? WHERE id = ?",
                (nuevo_estado, columna_id)
            )
            conn.commit()
            
            estado_texto = "activada" if nuevo_estado else "desactivada"
            logger.info(f"Columna personalizada {estado_texto}: ID {columna_id}")
            return True, f"Columna personalizada {estado_texto} exitosamente"
            
        except sqlite3.Error as e:
            logger.error(f"Error al cambiar estado de la columna: {str(e)}")
            if conn:
                conn.rollback()
            return False, f"Error: {str(e)}"
    
    def contar_datos_por_columna(self, columna_id: int) -> int:
        """
        Cuenta cuántos contactos tienen datos en una columna personalizada.
        
        Args:
            columna_id: ID de la columna
            
        Returns:
            Cantidad de registros con datos
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT COUNT(*) FROM datos_personalizados WHERE id_columna = ?",
                (columna_id,)
            )
            return cursor.fetchone()[0]
            
        except sqlite3.Error as e:
            logger.error(f"Error al contar datos por columna: {str(e)}")
            return 0
    
    def eliminar_columna_personalizada(self, columna_id: int) -> Tuple[bool, str]:
        """
        Elimina permanentemente una columna personalizada de la base de datos.
        
        ⚠️ ADVERTENCIA: Esto eliminará TODOS los datos personalizados asociados
        a esta columna en todos los contactos (CASCADE automático).
        
        Args:
            columna_id: ID de la columna a eliminar
            
        Returns:
            Tuple(éxito: bool, mensaje: str)
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Verificar si existe
            columna = self.obtener_columna_personalizada_por_id(columna_id)
            if not columna:
                return False, "Columna personalizada no encontrada"
            
            # Contar datos asociados (solo informativo, igual se eliminará)
            cantidad = self.contar_datos_por_columna(columna_id)
            
            # Eliminar la columna (los datos se eliminarán automáticamente por CASCADE)
            cursor.execute("DELETE FROM columnas_personalizadas WHERE id = ?", (columna_id,))
            conn.commit()
            
            logger.info(f"Columna personalizada eliminada permanentemente: ID {columna_id} - {columna.nombre_columna} (con {cantidad} datos asociados)")
            
            if cantidad > 0:
                mensaje = f"Columna '{columna.nombre_columna}' eliminada. Se eliminaron {cantidad} dato(s) asociado(s)."
            else:
                mensaje = f"Columna '{columna.nombre_columna}' eliminada permanentemente"
            
            return True, mensaje
            
        except sqlite3.Error as e:
            logger.error(f"Error al eliminar columna personalizada: {str(e)}")
            if conn:
                conn.rollback()
            return False, f"Error al eliminar columna personalizada: {str(e)}"
    
    def guardar_dato_personalizado(self, contacto_id: int, columna_id: int, valor: str) -> Tuple[bool, str]:
        """
        Guarda o actualiza un dato personalizado para un contacto.
        
        Args:
            contacto_id: ID del contacto
            columna_id: ID de la columna personalizada
            valor: Valor a guardar
            
        Returns:
            Tuple(éxito: bool, mensaje: str)
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Intentar actualizar primero
            cursor.execute(
                """UPDATE datos_personalizados 
                   SET valor = ? 
                   WHERE id_contacto = ? AND id_columna = ?""",
                (valor, contacto_id, columna_id)
            )
            
            # Si no se actualizó, insertar
            if cursor.rowcount == 0:
                cursor.execute(
                    """INSERT INTO datos_personalizados (id_contacto, id_columna, valor)
                       VALUES (?, ?, ?)""",
                    (contacto_id, columna_id, valor)
                )
            
            conn.commit()
            logger.debug(f"Dato personalizado guardado: contacto_id={contacto_id}, columna_id={columna_id}")
            return True, "Dato personalizado guardado exitosamente"
            
        except sqlite3.Error as e:
            logger.error(f"Error al guardar dato personalizado: {str(e)}")
            if conn:
                conn.rollback()
            return False, f"Error al guardar dato personalizado: {str(e)}"
    
    def obtener_datos_personalizados_por_contacto(self, contacto_id: int) -> Dict[int, str]:
        """
        Obtiene todos los datos personalizados de un contacto.
        
        Args:
            contacto_id: ID del contacto
            
        Returns:
            Dict con id_columna como key y valor como value
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT id_columna, valor FROM datos_personalizados WHERE id_contacto = ?",
                (contacto_id,)
            )
            
            datos = {}
            for row in cursor.fetchall():
                datos[row['id_columna']] = row['valor']
            
            return datos
            
        except sqlite3.Error as e:
            logger.error(f"Error al obtener datos personalizados: {str(e)}")
            return {}
