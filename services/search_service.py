"""
Servicio de búsqueda y filtrado.
Implementa búsqueda general y aplicación de filtros combinados.
"""

import logging
from typing import List, Dict, Any, Optional

from utils.validators import Validadores

logger = logging.getLogger(__name__)


class SearchService:
    """
    Servicio para búsqueda y filtrado de contactos y empresas.
    Proporciona búsqueda de texto libre y filtros combinados.
    """
    
    def __init__(self):
        """Inicializa el servicio de búsqueda"""
        self.validator = Validadores()
    
    def buscar(self, termino: str, datos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Búsqueda de texto libre en todos los campos relevantes.
        
        Args:
            termino: Texto a buscar (case-insensitive)
            datos: Lista completa de datos a buscar
            
        Returns:
            Lista filtrada de datos que coinciden con el término
        """
        if not termino or not termino.strip():
            return datos
        
        termino_normalizado = self.validator.normalizar_texto(termino)
        resultados = []
        
        for dato in datos:
            if self._coincide_busqueda(dato, termino_normalizado):
                resultados.append(dato)
        
        logger.debug(f"Búsqueda '{termino}': {len(resultados)} resultados de {len(datos)} totales")
        return resultados
    
    def _coincide_busqueda(self, dato: Dict[str, Any], termino_normalizado: str) -> bool:
        """
        Verifica si un dato coincide con el término de búsqueda.
        
        Args:
            dato: Diccionario con los datos a verificar
            termino_normalizado: Término de búsqueda normalizado
            
        Returns:
            True si coincide, False en caso contrario
        """
        # Campos donde buscar
        campos_busqueda = [
            'nombre_empresa',
            'localidad',
            'nombre',
            'apellido',
            'cargo',
            'mail',
            'telefono',
            'redes_sociales',
            'web',
            'rubro_nombre'
        ]
        
        # Buscar en cada campo
        for campo in campos_busqueda:
            valor = dato.get(campo)
            if valor and isinstance(valor, str):
                valor_normalizado = self.validator.normalizar_texto(valor)
                if termino_normalizado in valor_normalizado:
                    return True
        
        # Buscar también en campos personalizados (claves dinámicas)
        for clave, valor in dato.items():
            if clave not in campos_busqueda and clave not in ['id', 'contacto_id', 'empresa_id', 'rubro_id']:
                if valor and isinstance(valor, str):
                    valor_normalizado = self.validator.normalizar_texto(valor)
                    if termino_normalizado in valor_normalizado:
                        return True
        
        return False
    
    def aplicar_filtros(self, datos: List[Dict[str, Any]], filtros: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Aplica múltiples filtros combinados con operador AND.
        
        Args:
            datos: Lista completa de datos
            filtros: Dict con keys: 'rubros', 'localidad', 'busqueda'
                    - 'rubros': Lista de IDs de rubros (OR entre ellos)
                    - 'localidad': Nombre de localidad específica
                    - 'busqueda': Término de búsqueda general
        
        Returns:
            Lista filtrada de datos
        """
        resultados = datos.copy()
        
        # Aplicar filtro por rubros (OR entre rubros, AND con otros)
        if filtros.get('rubros'):
            rubros_filtro = filtros['rubros']
            if isinstance(rubros_filtro, list) and len(rubros_filtro) > 0:
                resultados = [
                    dato for dato in resultados
                    if dato.get('rubro_id') in rubros_filtro
                ]
        
        # Aplicar filtro por localidad
        if filtros.get('localidad'):
            localidad_filtro = filtros['localidad'].strip()
            if localidad_filtro:
                resultados = [
                    dato for dato in resultados
                    if dato.get('localidad', '').strip().lower() == localidad_filtro.lower()
                ]
        
        # Aplicar búsqueda general (último para optimizar)
        if filtros.get('busqueda'):
            termino = filtros['busqueda'].strip()
            if termino:
                resultados = self.buscar(termino, resultados)
        
        logger.debug(
            f"Filtros aplicados: {len(resultados)} resultados de {len(datos)} totales. "
            f"Filtros: rubros={filtros.get('rubros')}, localidad={filtros.get('localidad')}, "
            f"búsqueda={filtros.get('busqueda')}"
        )
        
        return resultados
    
    def obtener_campos_unicos(self, datos: List[Dict[str, Any]], campo: str) -> List[str]:
        """
        Obtiene valores únicos de un campo específico.
        
        Args:
            datos: Lista de datos
            campo: Nombre del campo
            
        Returns:
            Lista de valores únicos ordenados alfabéticamente
        """
        valores = set()
        for dato in datos:
            valor = dato.get(campo)
            if valor and isinstance(valor, str) and valor.strip():
                valores.add(valor.strip())
        
        return sorted(list(valores))
    
    def contar_resultados_por_campo(self, datos: List[Dict[str, Any]], campo: str) -> Dict[str, int]:
        """
        Cuenta la cantidad de resultados agrupados por un campo.
        
        Args:
            datos: Lista de datos
            campo: Nombre del campo para agrupar
            
        Returns:
            Dict con valor del campo como key y cantidad como value
        """
        conteo = {}
        for dato in datos:
            valor = dato.get(campo)
            if valor:
                if isinstance(valor, str):
                    valor = valor.strip()
                if valor:
                    conteo[valor] = conteo.get(valor, 0) + 1
        
        return conteo
    
    def ordenar_datos(self, datos: List[Dict[str, Any]], campo: str, 
                     ascendente: bool = True) -> List[Dict[str, Any]]:
        """
        Ordena una lista de datos por un campo específico.
        
        Args:
            datos: Lista de datos a ordenar
            campo: Campo por el cual ordenar
            ascendente: True para orden ascendente, False para descendente
            
        Returns:
            Lista ordenada
        """
        try:
            resultados = sorted(
                datos,
                key=lambda x: self._obtener_valor_ordenamiento(x, campo),
                reverse=not ascendente
            )
            return resultados
        except Exception as e:
            logger.error(f"Error al ordenar datos por {campo}: {str(e)}")
            return datos
    
    def _obtener_valor_ordenamiento(self, dato: Dict[str, Any], campo: str) -> Any:
        """
        Obtiene el valor de un campo para ordenamiento.
        
        Args:
            dato: Diccionario con datos
            campo: Campo a obtener
            
        Returns:
            Valor para ordenamiento (normalizado)
        """
        valor = dato.get(campo)
        
        if valor is None:
            return ""
        
        if isinstance(valor, str):
            # Normalizar para ordenamiento consistente
            return self.validator.normalizar_texto(valor).lower()
        
        return valor
    
    def filtrar_por_rango_fecha(self, datos: List[Dict[str, Any]], campo_fecha: str,
                                fecha_inicio: Optional[str] = None,
                                fecha_fin: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Filtra datos por rango de fechas.
        
        Args:
            datos: Lista de datos
            campo_fecha: Nombre del campo que contiene la fecha
            fecha_inicio: Fecha de inicio (formato YYYY-MM-DD)
            fecha_fin: Fecha de fin (formato YYYY-MM-DD)
            
        Returns:
            Lista filtrada
        """
        if not fecha_inicio and not fecha_fin:
            return datos
        
        from datetime import datetime
        
        try:
            if fecha_inicio:
                fecha_inicio_obj = datetime.strptime(fecha_inicio, "%Y-%m-%d").date()
            else:
                fecha_inicio_obj = None
            
            if fecha_fin:
                fecha_fin_obj = datetime.strptime(fecha_fin, "%Y-%m-%d").date()
            else:
                fecha_fin_obj = None
            
            resultados = []
            for dato in datos:
                fecha_str = dato.get(campo_fecha)
                if fecha_str:
                    try:
                        # Intentar parsear diferentes formatos
                        formatos = ["%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%d/%m/%Y"]
                        fecha_obj = None
                        
                        for formato in formatos:
                            try:
                                fecha_obj = datetime.strptime(fecha_str, formato).date()
                                break
                            except ValueError:
                                continue
                        
                        if fecha_obj:
                            if fecha_inicio_obj and fecha_obj < fecha_inicio_obj:
                                continue
                            if fecha_fin_obj and fecha_obj > fecha_fin_obj:
                                continue
                            resultados.append(dato)
                    except Exception:
                        # Si no se puede parsear, incluir de todas formas
                        resultados.append(dato)
                else:
                    # Si no tiene fecha, excluir del filtro
                    pass
            
            return resultados
            
        except Exception as e:
            logger.error(f"Error al filtrar por fecha: {str(e)}")
            return datos
