"""
Diálogo para agregar y editar contactos.
Incluye validaciones en tiempo real y campos personalizados dinámicos.
"""

import logging
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QLineEdit, QComboBox, QGroupBox,
                             QTextEdit, QMessageBox, QDialogButtonBox,
                             QGridLayout)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QIcon, QPixmap

from database.repository import Repository
from utils.validators import Validadores
from utils.helpers import limpiar_texto

logger = logging.getLogger(__name__)


class ContactoDialog(QDialog):
    """Diálogo para agregar/editar contactos"""
    
    # Señal emitida cuando se guarda exitosamente
    contacto_guardado = pyqtSignal()
    
    def __init__(self, parent=None, contacto_id=None, empresa_id=None):
        super().__init__(parent)
        self.repo = Repository()
        self.validator = Validadores()
        self.contacto_id = contacto_id
        self.empresa_id = empresa_id
        self.campos_personalizados = {}
        self.init_ui()
        
        if contacto_id:
            self.cargar_contacto()
        else:
            self.cargar_empresas()
            self.cargar_campos_personalizados()
    
    def init_ui(self):
        """Inicializa la interfaz del diálogo"""
        modo = "Editar" if self.contacto_id else "Agregar"
        self.setWindowTitle(f"{modo} Contacto")
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout()
        
        # Grupo: Empresa
        grupo_empresa = QGroupBox("Empresa*")
        empresa_layout = QVBoxLayout()
        
        self.empresa_combo = QComboBox()
        self.empresa_combo.setEditable(True)
        self.empresa_combo.lineEdit().setPlaceholderText("Buscar empresa...")
        
        # Conectar señal de cambio de texto para autocompletar
        self.empresa_combo.lineEdit().textChanged.connect(self.filtrar_empresas)
        
        empresa_layout.addWidget(self.empresa_combo)
        
        # Si se pasó empresa_id, preseleccionarla
        if self.empresa_id and not self.contacto_id:
            index = self.empresa_combo.findData(self.empresa_id)
            if index >= 0:
                self.empresa_combo.setCurrentIndex(index)
                self.empresa_combo.setEnabled(False)  # No permitir cambiar
        
        grupo_empresa.setLayout(empresa_layout)
        layout.addWidget(grupo_empresa)
        
        # Grupo: Datos del Contacto
        grupo_datos = QGroupBox("Datos del Contacto")
        datos_layout = QGridLayout()
        
        # Nombre
        datos_layout.addWidget(QLabel("Nombre:"), 0, 0)
        self.nombre_input = QLineEdit()
        datos_layout.addWidget(self.nombre_input, 0, 1)
        
        # Apellido
        datos_layout.addWidget(QLabel("Apellido:"), 1, 0)
        self.apellido_input = QLineEdit()
        datos_layout.addWidget(self.apellido_input, 1, 1)
        
        # Cargo
        datos_layout.addWidget(QLabel("Cargo:"), 2, 0)
        self.cargo_input = QLineEdit()
        self.cargo_input.setPlaceholderText("Ej: Gerente, Director, etc.")
        datos_layout.addWidget(self.cargo_input, 2, 1)
        
        # Email con validación en tiempo real
        datos_layout.addWidget(QLabel("Email:"), 3, 0)
        email_layout = QHBoxLayout()
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("ejemplo@empresa.com")
        self.email_input.textChanged.connect(self.validar_email_tiempo_real)
        email_layout.addWidget(self.email_input)
        self.email_indicator = QLabel()
        self.email_indicator.setMaximumWidth(20)
        email_layout.addWidget(self.email_indicator)
        datos_layout.addLayout(email_layout, 3, 1)
        
        # Teléfono
        datos_layout.addWidget(QLabel("Teléfono:"), 4, 0)
        self.telefono_input = QLineEdit()
        self.telefono_input.setPlaceholderText("+54 376 4123456")
        datos_layout.addWidget(self.telefono_input, 4, 1)
        
        # Redes Sociales (multilínea)
        datos_layout.addWidget(QLabel("Redes Sociales:"), 5, 0)
        self.redes_input = QTextEdit()
        self.redes_input.setMaximumHeight(80)
        self.redes_input.setPlaceholderText("LinkedIn, Twitter, Facebook, etc.")
        datos_layout.addWidget(self.redes_input, 5, 1)
        
        grupo_datos.setLayout(datos_layout)
        layout.addWidget(grupo_datos)
        
        # Grupo: Campos Personalizados (se crea dinámicamente)
        self.grupo_personalizados = QGroupBox("Campos Personalizados")
        self.personalizados_layout = QVBoxLayout()
        self.grupo_personalizados.setLayout(self.personalizados_layout)
        layout.addWidget(self.grupo_personalizados)
        
        # Botones principales
        button_box = QDialogButtonBox(
            QDialogButtonBox.Save | QDialogButtonBox.Cancel
        )
        button_box.accepted.connect(self.guardar)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
    
    def cargar_empresas(self):
        """Carga todas las empresas en el ComboBox"""
        try:
            empresas = self.repo.obtener_todas_empresas()
            self.empresa_combo.clear()
            self.empresa_combo.addItem("-- Seleccione una empresa --", None)
            
            self.todas_empresas = []
            for empresa in empresas:
                texto = f"{empresa.nombre_empresa}"
                if empresa.localidad:
                    texto += f" ({empresa.localidad})"
                self.empresa_combo.addItem(texto, empresa.id)
                self.todas_empresas.append(empresa)
        except Exception as e:
            logger.error(f"Error al cargar empresas: {str(e)}")
    
    def filtrar_empresas(self, texto):
        """Filtra empresas según el texto ingresado"""
        # Esta función se puede mejorar con un QCompleter
        pass
    
    def cargar_contacto(self):
        """Carga los datos del contacto para edición"""
        try:
            contacto = self.repo.obtener_contacto_por_id(self.contacto_id)
            if not contacto:
                QMessageBox.warning(self, "Error", "Contacto no encontrado")
                self.reject()
                return
            
            # Cargar datos básicos
            self.nombre_input.setText(contacto.nombre or "")
            self.apellido_input.setText(contacto.apellido or "")
            self.cargo_input.setText(contacto.cargo or "")
            self.email_input.setText(contacto.mail or "")
            self.telefono_input.setText(contacto.telefono or "")
            self.redes_input.setPlainText(contacto.redes_sociales or "")
            
            # Cargar empresa
            self.empresa_id = contacto.id_empresa
            self.cargar_empresas()
            index = self.empresa_combo.findData(contacto.id_empresa)
            if index >= 0:
                self.empresa_combo.setCurrentIndex(index)
            self.empresa_combo.setEnabled(False)  # No permitir cambiar empresa
            
            # Cargar campos personalizados
            self.cargar_campos_personalizados()
            self.cargar_valores_personalizados()
            
        except Exception as e:
            logger.error(f"Error al cargar contacto: {str(e)}")
            QMessageBox.critical(self, "Error", f"Error al cargar contacto:\n{str(e)}")
    
    def cargar_campos_personalizados(self):
        """Carga y crea los campos personalizados activos"""
        try:
            columnas = self.repo.obtener_todas_columnas_personalizadas(solo_activas=True)
            
            # Limpiar layout anterior
            while self.personalizados_layout.count():
                child = self.personalizados_layout.takeAt(0)
                if child.widget():
                    child.widget().deleteLater()
            
            self.campos_personalizados = {}
            
            if not columnas:
                self.grupo_personalizados.hide()
                return
            
            self.grupo_personalizados.show()
            
            for columna in columnas:
                label = QLabel(f"{columna.nombre_columna}:")
                widget = None
                
                if columna.tipo_dato == "NUMBER":
                    widget = QLineEdit()
                    widget.setPlaceholderText("Número")
                elif columna.tipo_dato == "DATE":
                    widget = QLineEdit()
                    widget.setPlaceholderText("DD/MM/YYYY")
                elif columna.tipo_dato == "URL":
                    widget = QLineEdit()
                    widget.setPlaceholderText("https://ejemplo.com")
                else:  # TEXT
                    widget = QLineEdit()
                    widget.setPlaceholderText("Texto")
                
                layout_item = QHBoxLayout()
                layout_item.addWidget(label)
                layout_item.addWidget(widget)
                self.personalizados_layout.addLayout(layout_item)
                
                self.campos_personalizados[columna.id] = {
                    'widget': widget,
                    'columna': columna
                }
            
        except Exception as e:
            logger.error(f"Error al cargar campos personalizados: {str(e)}")
    
    def cargar_valores_personalizados(self):
        """Carga los valores de campos personalizados del contacto"""
        if not self.contacto_id:
            return
        
        try:
            datos = self.repo.obtener_datos_personalizados_por_contacto(self.contacto_id)
            
            for columna_id, valor in datos.items():
                if columna_id in self.campos_personalizados:
                    widget = self.campos_personalizados[columna_id]['widget']
                    widget.setText(valor or "")
        except Exception as e:
            logger.error(f"Error al cargar valores personalizados: {str(e)}")
    
    def validar_email_tiempo_real(self):
        """Valida el email en tiempo real mientras se escribe"""
        email = self.email_input.text().strip()
        if not email:
            self.email_indicator.clear()
            return
        
        valido, _ = self.validator.validar_email(email)
        if valido:
            self.email_indicator.setText("✓")
            self.email_indicator.setStyleSheet("color: green;")
        else:
            self.email_indicator.setText("✗")
            self.email_indicator.setStyleSheet("color: red;")
    
    def validar(self) -> bool:
        """Valida los datos del formulario"""
        # Validar empresa
        empresa_id = self.empresa_combo.currentData()
        if not empresa_id:
            QMessageBox.warning(self, "Validación", "Debe seleccionar una empresa")
            self.empresa_combo.setFocus()
            return False
        
        # Validar que al menos nombre o apellido esté completo
        nombre = self.nombre_input.text().strip()
        apellido = self.apellido_input.text().strip()
        
        if not nombre and not apellido:
            QMessageBox.warning(self, "Validación", 
                              "Debe ingresar al menos el nombre o el apellido")
            self.nombre_input.setFocus()
            return False
        
        # Validar email si se ingresó
        email = self.email_input.text().strip()
        if email:
            valido, mensaje = self.validator.validar_email(email)
            if not valido:
                QMessageBox.warning(self, "Validación", f"Email inválido: {mensaje}")
                self.email_input.setFocus()
                return False
        
        # Validar teléfono si se ingresó
        telefono = self.telefono_input.text().strip()
        if telefono:
            valido, mensaje = self.validator.validar_telefono(telefono)
            if not valido:
                QMessageBox.warning(self, "Validación", f"Teléfono inválido: {mensaje}")
                self.telefono_input.setFocus()
                return False
        
        # Validar campos personalizados de tipo DATE
        for columna_id, campo_data in self.campos_personalizados.items():
            columna = campo_data['columna']
            widget = campo_data['widget']
            
            if columna.tipo_dato == "DATE":
                valor_fecha = widget.text().strip()
                if valor_fecha:
                    # Validar formato de fecha DD/MM/YYYY o YYYY-MM-DD
                    from datetime import datetime
                    formatos_validos = ["%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"]
                    fecha_valida = False
                    
                    for formato in formatos_validos:
                        try:
                            datetime.strptime(valor_fecha, formato)
                            fecha_valida = True
                            break
                        except ValueError:
                            continue
                    
                    if not fecha_valida:
                        QMessageBox.warning(
                            self,
                            "Validación",
                            f"Fecha inválida en '{columna.nombre_columna}'. "
                            f"Use el formato DD/MM/YYYY (ej: 15/05/1985)"
                        )
                        widget.setFocus()
                        return False
        
        return True
    
    def guardar(self):
        """Guarda los datos del contacto"""
        if not self.validar():
            return
        
        try:
            empresa_id = self.empresa_combo.currentData()
            nombre = limpiar_texto(self.nombre_input.text()) or None
            apellido = limpiar_texto(self.apellido_input.text()) or None
            cargo = limpiar_texto(self.cargo_input.text()) or None
            mail = limpiar_texto(self.email_input.text()) or None
            telefono = limpiar_texto(self.telefono_input.text()) or None
            redes = limpiar_texto(self.redes_input.toPlainText()) or None
            
            if self.contacto_id:
                # Actualizar contacto existente
                exito, mensaje = self.repo.actualizar_contacto(
                    self.contacto_id, nombre, apellido, cargo, mail, telefono, redes
                )
            else:
                # Crear nuevo contacto
                exito, contacto, mensaje = self.repo.crear_contacto(
                    empresa_id, nombre, apellido, cargo, mail, telefono, redes
                )
                if exito:
                    self.contacto_id = contacto.id
            
            if exito:
                # Guardar campos personalizados
                self.guardar_campos_personalizados()
                
                QMessageBox.information(self, "Éxito", mensaje)
                self.contacto_guardado.emit()
                self.accept()
            else:
                QMessageBox.warning(self, "Error", mensaje)
                
        except Exception as e:
            logger.error(f"Error al guardar contacto: {str(e)}")
            QMessageBox.critical(self, "Error", f"Error al guardar contacto:\n{str(e)}")
    
    def guardar_campos_personalizados(self):
        """Guarda los valores de campos personalizados"""
        if not self.contacto_id:
            return
        
        try:
            for columna_id, campo_data in self.campos_personalizados.items():
                widget = campo_data['widget']
                valor = widget.text().strip() or None
                
                if valor is not None:
                    self.repo.guardar_dato_personalizado(
                        self.contacto_id, columna_id, valor
                    )
        except Exception as e:
            logger.error(f"Error al guardar campos personalizados: {str(e)}")
