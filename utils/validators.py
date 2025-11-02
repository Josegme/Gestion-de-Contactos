"""
Módulo de validadores.
Contiene validaciones para email, teléfono, URL y otros campos.
"""

import re
from typing import Tuple


class Validadores:
    """Clase con métodos estáticos para validación de datos"""
    
    @staticmethod
    def validar_email(email: str) -> Tuple[bool, str]:
        """
        Valida formato de email.
        
        Args:
            email: Email a validar
            
        Returns:
            Tuple(válido: bool, mensaje_error: str)
        """
        if not email:
            return True, ""  # Email opcional
        
        patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if re.match(patron, email):
            return True, ""
        else:
            return False, "Formato de email inválido"
    
    @staticmethod
    def validar_telefono(telefono: str) -> Tuple[bool, str]:
        """
        Valida formato de teléfono (flexible).
        Acepta: +54, 0376, (0376), etc.
        
        Args:
            telefono: Teléfono a validar
            
        Returns:
            Tuple(válido: bool, mensaje_error: str)
        """
        if not telefono:
            return True, ""  # Teléfono opcional
        
        # Eliminar espacios, guiones, paréntesis
        tel_limpio = re.sub(r'[\s\-\(\)]', '', telefono)
        
        # Debe contener solo dígitos y opcionalmente + al inicio
        patron = r'^\+?\d{6,15}$'
        if re.match(patron, tel_limpio):
            return True, ""
        else:
            return False, "Formato de teléfono inválido"
    
    @staticmethod
    def validar_url(url: str) -> Tuple[bool, str]:
        """
        Valida formato de URL.
        
        Args:
            url: URL a validar
            
        Returns:
            Tuple(válido: bool, mensaje_error: str)
        """
        if not url:
            return True, ""  # URL opcional
        
        patron = r'^https?://[^\s]+$'
        if re.match(patron, url):
            return True, ""
        else:
            # Intentar agregar https:// si no lo tiene
            if not url.startswith(('http://', 'https://')):
                return True, ""  # Se agregará automáticamente en el guardado
            return False, "Formato de URL inválido"
    
    @staticmethod
    def limpiar_url(url: str) -> str:
        """
        Limpia y normaliza URL agregando https:// si es necesario.
        
        Args:
            url: URL a limpiar
            
        Returns:
            URL normalizada
        """
        if not url:
            return url
        
        if not url.startswith(('http://', 'https://')):
            return f'https://{url}'
        return url
    
    @staticmethod
    def normalizar_texto(texto: str) -> str:
        """
        Normaliza texto eliminando espacios extras y caracteres especiales
        para búsquedas más flexibles (sin acentos).
        
        Args:
            texto: Texto a normalizar
            
        Returns:
            Texto normalizado
        """
        if not texto:
            return ""
        
        # Eliminar espacios extras
        texto = ' '.join(texto.split())
        
        # Convertir a minúsculas
        texto = texto.lower()
        
        # Reemplazar caracteres acentuados
        reemplazos = {
            'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u', 'ñ': 'n',
            'Á': 'a', 'É': 'e', 'Í': 'i', 'Ó': 'o', 'Ú': 'u', 'Ñ': 'n'
        }
        
        for acento, sin_acento in reemplazos.items():
            texto = texto.replace(acento, sin_acento)
        
        return texto
