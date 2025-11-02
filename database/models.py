"""
Modelos de datos para las entidades del sistema.
Representa las clases: Rubro, Empresa, Contacto, ColumnaPersonalizada.
"""

from typing import Optional, Dict, Any
from datetime import datetime


class Rubro:
    """Modelo para representar un rubro empresarial"""
    
    def __init__(self, id: Optional[int] = None, nombre: str = "",
                 activo: bool = True, fecha_creacion: Optional[str] = None):
        """
        Inicializa un objeto Rubro.
        
        Args:
            id: ID único del rubro
            nombre: Nombre del rubro
            activo: Si el rubro está activo (True) o inactivo (False)
            fecha_creacion: Fecha de creación del rubro
        """
        self.id = id
        self.nombre = nombre
        self.activo = activo
        self.fecha_creacion = fecha_creacion
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convierte el objeto a diccionario.
        
        Returns:
            Dict con los datos del rubro
        """
        return {
            'id': self.id,
            'nombre': self.nombre,
            'activo': self.activo,
            'fecha_creacion': self.fecha_creacion
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'Rubro':
        """
        Crea un objeto Rubro desde un diccionario.
        
        Args:
            data: Diccionario con los datos del rubro
            
        Returns:
            Instancia de Rubro
        """
        return Rubro(
            id=data.get('id'),
            nombre=data.get('nombre', ''),
            activo=bool(data.get('activo', True)),
            fecha_creacion=data.get('fecha_creacion')
        )
    
    def __repr__(self):
        return f"Rubro(id={self.id}, nombre='{self.nombre}', activo={self.activo})"


class Empresa:
    """Modelo para representar una empresa"""
    
    def __init__(self, id: Optional[int] = None, nombre_empresa: str = "",
                 id_rubro: Optional[int] = None, localidad: Optional[str] = None,
                 web: Optional[str] = None, fecha_creacion: Optional[str] = None,
                 fecha_modificacion: Optional[str] = None):
        """
        Inicializa un objeto Empresa.
        
        Args:
            id: ID único de la empresa
            nombre_empresa: Nombre de la empresa
            id_rubro: ID del rubro al que pertenece
            localidad: Localidad de la empresa
            web: Sitio web de la empresa
            fecha_creacion: Fecha de creación del registro
            fecha_modificacion: Fecha de última modificación
        """
        self.id = id
        self.nombre_empresa = nombre_empresa
        self.id_rubro = id_rubro
        self.localidad = localidad
        self.web = web
        self.fecha_creacion = fecha_creacion
        self.fecha_modificacion = fecha_modificacion
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convierte el objeto a diccionario.
        
        Returns:
            Dict con los datos de la empresa
        """
        return {
            'id': self.id,
            'nombre_empresa': self.nombre_empresa,
            'id_rubro': self.id_rubro,
            'localidad': self.localidad,
            'web': self.web,
            'fecha_creacion': self.fecha_creacion,
            'fecha_modificacion': self.fecha_modificacion
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'Empresa':
        """
        Crea un objeto Empresa desde un diccionario.
        
        Args:
            data: Diccionario con los datos de la empresa
            
        Returns:
            Instancia de Empresa
        """
        return Empresa(
            id=data.get('id'),
            nombre_empresa=data.get('nombre_empresa', ''),
            id_rubro=data.get('id_rubro'),
            localidad=data.get('localidad'),
            web=data.get('web'),
            fecha_creacion=data.get('fecha_creacion'),
            fecha_modificacion=data.get('fecha_modificacion')
        )
    
    def __repr__(self):
        return f"Empresa(id={self.id}, nombre='{self.nombre_empresa}', rubro_id={self.id_rubro})"


class Contacto:
    """Modelo para representar un contacto empresarial"""
    
    def __init__(self, id: Optional[int] = None, id_empresa: int = 0,
                 nombre: Optional[str] = None, apellido: Optional[str] = None,
                 cargo: Optional[str] = None, mail: Optional[str] = None,
                 telefono: Optional[str] = None, redes_sociales: Optional[str] = None,
                 fecha_creacion: Optional[str] = None, fecha_modificacion: Optional[str] = None):
        """
        Inicializa un objeto Contacto.
        
        Args:
            id: ID único del contacto
            id_empresa: ID de la empresa a la que pertenece (obligatorio)
            nombre: Nombre del contacto
            apellido: Apellido del contacto
            cargo: Cargo del contacto
            mail: Email del contacto
            telefono: Teléfono del contacto
            redes_sociales: Información de redes sociales
            fecha_creacion: Fecha de creación del registro
            fecha_modificacion: Fecha de última modificación
        """
        self.id = id
        self.id_empresa = id_empresa
        self.nombre = nombre
        self.apellido = apellido
        self.cargo = cargo
        self.mail = mail
        self.telefono = telefono
        self.redes_sociales = redes_sociales
        self.fecha_creacion = fecha_creacion
        self.fecha_modificacion = fecha_modificacion
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convierte el objeto a diccionario.
        
        Returns:
            Dict con los datos del contacto
        """
        return {
            'id': self.id,
            'id_empresa': self.id_empresa,
            'nombre': self.nombre,
            'apellido': self.apellido,
            'cargo': self.cargo,
            'mail': self.mail,
            'telefono': self.telefono,
            'redes_sociales': self.redes_sociales,
            'fecha_creacion': self.fecha_creacion,
            'fecha_modificacion': self.fecha_modificacion
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'Contacto':
        """
        Crea un objeto Contacto desde un diccionario.
        
        Args:
            data: Diccionario con los datos del contacto
            
        Returns:
            Instancia de Contacto
        """
        return Contacto(
            id=data.get('id'),
            id_empresa=data.get('id_empresa', 0),
            nombre=data.get('nombre'),
            apellido=data.get('apellido'),
            cargo=data.get('cargo'),
            mail=data.get('mail'),
            telefono=data.get('telefono'),
            redes_sociales=data.get('redes_sociales'),
            fecha_creacion=data.get('fecha_creacion'),
            fecha_modificacion=data.get('fecha_modificacion')
        )
    
    def nombre_completo(self) -> str:
        """
        Retorna el nombre completo del contacto.
        
        Returns:
            Nombre completo o "Sin nombre" si no tiene datos
        """
        partes = []
        if self.nombre:
            partes.append(self.nombre)
        if self.apellido:
            partes.append(self.apellido)
        
        return ' '.join(partes) if partes else 'Sin nombre'
    
    def __repr__(self):
        return f"Contacto(id={self.id}, empresa_id={self.id_empresa}, nombre='{self.nombre_completo()}')"


class ColumnaPersonalizada:
    """Modelo para representar una columna personalizada"""
    
    def __init__(self, id: Optional[int] = None, nombre_columna: str = "",
                 tipo_dato: str = "TEXT", activo: bool = True,
                 fecha_creacion: Optional[str] = None):
        """
        Inicializa un objeto ColumnaPersonalizada.
        
        Args:
            id: ID único de la columna
            nombre_columna: Nombre de la columna
            tipo_dato: Tipo de dato (TEXT, NUMBER, DATE, URL)
            activo: Si la columna está activa (True) o inactiva (False)
            fecha_creacion: Fecha de creación
        """
        self.id = id
        self.nombre_columna = nombre_columna
        self.tipo_dato = tipo_dato
        self.activo = activo
        self.fecha_creacion = fecha_creacion
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convierte el objeto a diccionario.
        
        Returns:
            Dict con los datos de la columna
        """
        return {
            'id': self.id,
            'nombre_columna': self.nombre_columna,
            'tipo_dato': self.tipo_dato,
            'activo': self.activo,
            'fecha_creacion': self.fecha_creacion
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'ColumnaPersonalizada':
        """
        Crea un objeto ColumnaPersonalizada desde un diccionario.
        
        Args:
            data: Diccionario con los datos de la columna
            
        Returns:
            Instancia de ColumnaPersonalizada
        """
        return ColumnaPersonalizada(
            id=data.get('id'),
            nombre_columna=data.get('nombre_columna', ''),
            tipo_dato=data.get('tipo_dato', 'TEXT'),
            activo=bool(data.get('activo', True)),
            fecha_creacion=data.get('fecha_creacion')
        )
    
    def __repr__(self):
        return f"ColumnaPersonalizada(id={self.id}, nombre='{self.nombre_columna}', tipo='{self.tipo_dato}')"
