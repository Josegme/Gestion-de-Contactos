"""
Módulo de funciones auxiliares.
Contiene funciones de formateo y conversión de datos.
"""

from datetime import datetime
from typing import Any, Optional, Dict, List, Tuple


def formatear_fecha(fecha: Optional[str], formato_salida: str = "%d/%m/%Y") -> str:
    """
    Formatea una fecha desde formato ISO a formato legible.
    
    Args:
        fecha: Fecha en formato ISO (YYYY-MM-DD HH:MM:SS) o None
        formato_salida: Formato de salida deseado
        
    Returns:
        Fecha formateada o cadena vacía si fecha es None
    """
    if not fecha:
        return ""
    
    try:
        # Intentar parsear diferentes formatos
        formatos_entrada = [
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d",
            "%d/%m/%Y",
            "%d/%m/%Y %H:%M:%S"
        ]
        
        fecha_obj = None
        for formato in formatos_entrada:
            try:
                fecha_obj = datetime.strptime(fecha, formato)
                break
            except ValueError:
                continue
        
        if fecha_obj:
            return fecha_obj.strftime(formato_salida)
        else:
            return fecha  # Retornar original si no se pudo parsear
            
    except Exception:
        return fecha


def formatear_telefono(telefono: Optional[str]) -> str:
    """
    Formatea un teléfono para mostrar de manera más legible.
    
    Args:
        telefono: Teléfono en formato crudo
        
    Returns:
        Teléfono formateado
    """
    if not telefono:
        return ""
    
    # Eliminar caracteres no numéricos excepto +
    numeros = ''.join(c for c in telefono if c.isdigit() or c == '+')
    
    # Si tiene código de país (+54), formatear diferente
    if numeros.startswith('+54'):
        # Formato: +54 376 4123456
        sin_codigo = numeros[3:]
        if len(sin_codigo) >= 6:
            return f"+54 {sin_codigo[:3]} {sin_codigo[3:]}"
        return f"+54 {sin_codigo}"
    elif numeros.startswith('54'):
        # Sin el +, agregar
        sin_codigo = numeros[2:]
        if len(sin_codigo) >= 6:
            return f"+54 {sin_codigo[:3]} {sin_codigo[3:]}"
        return f"+54 {sin_codigo}"
    else:
        # Formato local
        if len(numeros) >= 6:
            return f"{numeros[:4]} {numeros[4:]}"
        return numeros


def formatear_url(url: Optional[str]) -> str:
    """
    Asegura que una URL tenga el protocolo http:// o https://.
    
    Args:
        url: URL a formatear
        
    Returns:
        URL con protocolo
    """
    if not url:
        return ""
    
    url = url.strip()
    if url and not url.startswith(('http://', 'https://')):
        return f'https://{url}'
    
    return url


def limpiar_texto(texto: Optional[str]) -> str:
    """
    Limpia un texto eliminando espacios extras y caracteres de control.
    
    Args:
        texto: Texto a limpiar
        
    Returns:
        Texto limpio
    """
    if not texto:
        return ""
    
    # Eliminar espacios extras
    texto = ' '.join(texto.split())
    
    # Eliminar caracteres de control
    texto = ''.join(c for c in texto if ord(c) >= 32 or c in '\n\t')
    
    return texto.strip()


def convertir_valor_a_tipo(valor: Any, tipo_dato: str) -> Any:
    """
    Convierte un valor al tipo de dato especificado.
    
    Args:
        valor: Valor a convertir
        tipo_dato: Tipo de dato deseado (TEXT, NUMBER, DATE, URL)
        
    Returns:
        Valor convertido al tipo apropiado
    """
    if valor is None or valor == "":
        return None
    
    try:
        if tipo_dato == "NUMBER":
            # Intentar convertir a int primero, luego float
            try:
                return int(valor)
            except ValueError:
                return float(valor)
        elif tipo_dato == "DATE":
            # Intentar parsear como fecha
            formatos = ["%Y-%m-%d", "%d/%m/%Y", "%Y-%m-%d %H:%M:%S"]
            for formato in formatos:
                try:
                    return datetime.strptime(str(valor), formato).date()
                except ValueError:
                    continue
            return str(valor)  # Si no se puede parsear, retornar como string
        elif tipo_dato == "URL":
            return formatear_url(str(valor))
        else:  # TEXT o cualquier otro
            return str(valor)
            
    except Exception:
        return str(valor)  # Si falla, retornar como string


def truncar_texto(texto: str, longitud_maxima: int = 50, sufijo: str = "...") -> str:
    """
    Trunca un texto a una longitud máxima.
    
    Args:
        texto: Texto a truncar
        longitud_maxima: Longitud máxima deseada
        sufijo: Sufijo a agregar si se trunca
        
    Returns:
        Texto truncado si es necesario
    """
    if not texto or len(texto) <= longitud_maxima:
        return texto
    
    return texto[:longitud_maxima - len(sufijo)] + sufijo


def obtener_valor_seguro(diccionario: Dict, clave: str, default: Any = "") -> Any:
    """
    Obtiene un valor de un diccionario de manera segura.
    
    Args:
        diccionario: Diccionario donde buscar
        clave: Clave a buscar
        default: Valor por defecto si no existe
        
    Returns:
        Valor encontrado o default
    """
    return diccionario.get(clave, default) if diccionario else default


def combinar_nombres(nombre: Optional[str], apellido: Optional[str]) -> str:
    """
    Combina nombre y apellido en un nombre completo.
    
    Args:
        nombre: Nombre
        apellido: Apellido
        
    Returns:
        Nombre completo o "Sin nombre" si ambos están vacíos
    """
    partes = []
    if nombre:
        partes.append(nombre)
    if apellido:
        partes.append(apellido)
    
    return ' '.join(partes) if partes else 'Sin nombre'


def generar_nombre_archivo_export(prefijo: str = "Contactos", extension: str = "xlsx") -> str:
    """
    Genera un nombre de archivo único para exportación.
    
    Args:
        prefijo: Prefijo del nombre de archivo
        extension: Extensión del archivo (sin punto)
        
    Returns:
        Nombre de archivo con formato: Prefijo_YYYYMMDD_HHMMSS.extension
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefijo}_{timestamp}.{extension}"


def obtener_tamaño_archivo_formateado(tamaño_bytes: int) -> str:
    """
    Formatea el tamaño de un archivo en unidades legibles.
    
    Args:
        tamaño_bytes: Tamaño en bytes
        
    Returns:
        String formateado (ej: "1.5 MB")
    """
    if tamaño_bytes < 1024:
        return f"{tamaño_bytes} B"
    elif tamaño_bytes < 1024 * 1024:
        return f"{tamaño_bytes / 1024:.1f} KB"
    elif tamaño_bytes < 1024 * 1024 * 1024:
        return f"{tamaño_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{tamaño_bytes / (1024 * 1024 * 1024):.1f} GB"


def validar_campos_obligatorios(datos: Dict[str, Any], campos_obligatorios: List[str]) -> Tuple[bool, Optional[str]]:
    """
    Valida que los campos obligatorios estén presentes y no vacíos.
    
    Args:
        datos: Diccionario con los datos a validar
        campos_obligatorios: Lista de nombres de campos obligatorios
        
    Returns:
        Tuple(éxito: bool, mensaje_error: str | None)
    """
    for campo in campos_obligatorios:
        valor = datos.get(campo)
        if not valor or (isinstance(valor, str) and not valor.strip()):
            return False, f"El campo '{campo}' es obligatorio"
    
    return True, None


def normalizar_nombre_columna(nombre: str) -> str:
    """
    Normaliza un nombre de columna para uso en bases de datos o exportaciones.
    Elimina caracteres especiales y espacios.
    
    Args:
        nombre: Nombre de columna a normalizar
        
    Returns:
        Nombre normalizado
    """
    # Reemplazar espacios y caracteres especiales por guión bajo
    import re
    nombre = re.sub(r'[^\w\s-]', '', nombre)
    nombre = re.sub(r'[-\s]+', '_', nombre)
    nombre = nombre.strip('_')
    
    return nombre
