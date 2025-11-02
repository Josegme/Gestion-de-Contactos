"""
Diálogo para agregar y editar empresas.
Incluye formulario de datos de empresa y gestión de contactos asociados.
"""

import logging
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QLineEdit, QComboBox, QGroupBox,
                             QTableWidget, QTableWidgetItem, QMessageBox,
                             QDialogButtonBox, QHeaderView)
from PyQt5.QtCore import Qt, pyqtSignal

from database.repository import Repository
from utils.validators import Validadores
from utils.helpers import limpiar_texto, formatear_url

logger = logging.getLogger(__name__)


class EmpresaDialog(QDialog):
    """Diálogo para agregar/editar empresas"""
    
    # Señal emitida cuando se guarda exitosamente
    empresa_guardada = pyqtSignal()
    
    def __init__(self, parent=None, empresa_id=None):
        super().__init__(parent)
        self.repo = Repository()
        self.validator = Validadores()
        self.empresa_id = empresa_id
        self.contactos_modificados = False
        self.init_ui()
        
        if empresa_id:
            self.cargar_empresa()
        else:
            self.cargar_rubros()
    
    def init_ui(self):
        """Inicializa la interfaz del diálogo"""
        modo = "Editar" if self.empresa_id else "Agregar"
        self.setWindowTitle(f"{modo} Empresa")
        self.setMinimumWidth(700)
        self.setMinimumHeight(500)
        
        layout = QVBoxLayout()
        
        # Grupo: Datos de la Empresa
        grupo_datos = QGroupBox("Datos de la Empresa")
        datos_layout = QVBoxLayout()
        
        # Nombre Empresa
        nombre_layout = QHBoxLayout()
        nombre_layout.addWidget(QLabel("Nombre Empresa*:"))
        self.nombre_input = QLineEdit()
        self.nombre_input.setPlaceholderText("Nombre de la empresa (obligatorio)")
        nombre_layout.addWidget(self.nombre_input)
        datos_layout.addLayout(nombre_layout)
        
        # Rubro
        rubro_layout = QHBoxLayout()
        rubro_layout.addWidget(QLabel("Rubro*:"))
        self.rubro_combo = QComboBox()
        self.rubro_combo.setEditable(False)
        rubro_layout.addWidget(self.rubro_combo)
        datos_layout.addLayout(rubro_layout)
        
        # Localidad
        localidad_layout = QHBoxLayout()
        localidad_layout.addWidget(QLabel("Localidad:"))
        self.localidad_input = QLineEdit()
        self.localidad_input.setPlaceholderText("Ciudad o localidad")
        localidad_layout.addWidget(self.localidad_input)
        datos_layout.addLayout(localidad_layout)
        
        # Web
        web_layout = QHBoxLayout()
        web_layout.addWidget(QLabel("Sitio Web:"))
        self.web_input = QLineEdit()
        self.web_input.setPlaceholderText("https://ejemplo.com")
        web_layout.addWidget(self.web_input)
        datos_layout.addLayout(web_layout)
        
        grupo_datos.setLayout(datos_layout)
        layout.addWidget(grupo_datos)
        
        # Grupo: Contactos Asociados
        grupo_contactos = QGroupBox("Contactos Asociados")
        contactos_layout = QVBoxLayout()
        
        # Tabla de contactos
        self.contactos_tabla = QTableWidget()
        self.contactos_tabla.setColumnCount(4)
        self.contactos_tabla.setHorizontalHeaderLabels(["Nombre", "Apellido", "Cargo", "Email"])
        self.contactos_tabla.horizontalHeader().setStretchLastSection(True)
        self.contactos_tabla.setSelectionBehavior(QTableWidget.SelectRows)
        self.contactos_tabla.setEditTriggers(QTableWidget.NoEditTriggers)
        self.contactos_tabla.setMinimumHeight(150)
        contactos_layout.addWidget(self.contactos_tabla)
        
        # Botones de contactos
        btn_contactos_layout = QHBoxLayout()
        
        self.btn_agregar_contacto = QPushButton("Agregar Contacto")
        self.btn_agregar_contacto.clicked.connect(self.agregar_contacto)
        btn_contactos_layout.addWidget(self.btn_agregar_contacto)
        
        self.btn_editar_contacto = QPushButton("Editar")
        self.btn_editar_contacto.clicked.connect(self.editar_contacto)
        btn_contactos_layout.addWidget(self.btn_editar_contacto)
        
        self.btn_eliminar_contacto = QPushButton("Eliminar")
        self.btn_eliminar_contacto.clicked.connect(self.eliminar_contacto)
        btn_contactos_layout.addWidget(self.btn_eliminar_contacto)
        
        btn_contactos_layout.addStretch()
        contactos_layout.addLayout(btn_contactos_layout)
        
        grupo_contactos.setLayout(contactos_layout)
        layout.addWidget(grupo_contactos)
        
        # Botones principales
        button_box = QDialogButtonBox(
            QDialogButtonBox.Save | QDialogButtonBox.Cancel
        )
        
        # Agregar botón Eliminar si está editando
        if self.empresa_id:
            btn_eliminar = QPushButton("Eliminar Empresa")
            btn_eliminar.clicked.connect(self.eliminar_empresa)
            btn_eliminar.setStyleSheet("background-color: #d32f2f; color: white;")
            button_box.addButton(btn_eliminar, QDialogButtonBox.DestructiveRole)
        
        button_box.accepted.connect(self.guardar)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
        
        # Habilitar/deshabilitar botones de contactos
        if not self.empresa_id:
            self.btn_agregar_contacto.setEnabled(False)
            self.btn_editar_contacto.setEnabled(False)
            self.btn_eliminar_contacto.setEnabled(False)
    
    def cargar_rubros(self):
        """Carga los rubros activos en el ComboBox"""
        try:
            rubros = self.repo.obtener_todos_rubros(solo_activos=True)
            self.rubro_combo.clear()
            self.rubro_combo.addItem("-- Seleccione un rubro --", None)
            for rubro in rubros:
                self.rubro_combo.addItem(rubro.nombre, rubro.id)
        except Exception as e:
            logger.error(f"Error al cargar rubros: {str(e)}")
    
    def cargar_empresa(self):
        """Carga los datos de la empresa para edición"""
        try:
            empresa = self.repo.obtener_empresa_por_id(self.empresa_id)
            if not empresa:
                QMessageBox.warning(self, "Error", "Empresa no encontrada")
                self.reject()
                return
            
            # Cargar datos
            self.nombre_input.setText(empresa.nombre_empresa or "")
            self.localidad_input.setText(empresa.localidad or "")
            self.web_input.setText(empresa.web or "")
            
            # Cargar rubros
            self.cargar_rubros()
            
            # Seleccionar rubro actual
            if empresa.id_rubro:
                index = self.rubro_combo.findData(empresa.id_rubro)
                if index >= 0:
                    self.rubro_combo.setCurrentIndex(index)
            
            # Cargar contactos
            self.cargar_contactos()
            
        except Exception as e:
            logger.error(f"Error al cargar empresa: {str(e)}")
            QMessageBox.critical(self, "Error", f"Error al cargar empresa:\n{str(e)}")
    
    def cargar_contactos(self):
        """Carga los contactos asociados a la empresa"""
        try:
            contactos = self.repo.obtener_contactos_por_empresa(self.empresa_id)
            self.contactos_tabla.setRowCount(len(contactos))
            
            for row, contacto in enumerate(contactos):
                self.contactos_tabla.setItem(row, 0, QTableWidgetItem(contacto.nombre or ""))
                self.contactos_tabla.setItem(row, 1, QTableWidgetItem(contacto.apellido or ""))
                self.contactos_tabla.setItem(row, 2, QTableWidgetItem(contacto.cargo or ""))
                self.contactos_tabla.setItem(row, 3, QTableWidgetItem(contacto.mail or ""))
                # Guardar ID en cada fila
                for col in range(4):
                    item = self.contactos_tabla.item(row, col)
                    if item:
                        item.setData(Qt.UserRole, contacto.id)
            
            self.contactos_tabla.resizeColumnsToContents()
            
        except Exception as e:
            logger.error(f"Error al cargar contactos: {str(e)}")
    
    def agregar_contacto(self):
        """Abre diálogo para agregar nuevo contacto"""
        from ui.dialogs.contacto_dialog import ContactoDialog
        
        dialog = ContactoDialog(self, empresa_id=self.empresa_id)
        if dialog.exec_() == QDialog.Accepted:
            self.cargar_contactos()
            self.contactos_modificados = True
    
    def editar_contacto(self):
        """Edita el contacto seleccionado"""
        fila_seleccionada = self.contactos_tabla.currentRow()
        if fila_seleccionada < 0:
            QMessageBox.information(self, "Información", "Seleccione un contacto para editar")
            return
        
        contacto_id = self.contactos_tabla.item(fila_seleccionada, 0).data(Qt.UserRole)
        
        from ui.dialogs.contacto_dialog import ContactoDialog
        
        dialog = ContactoDialog(self, contacto_id=contacto_id)
        if dialog.exec_() == QDialog.Accepted:
            self.cargar_contactos()
            self.contactos_modificados = True
    
    def eliminar_contacto(self):
        """Elimina el contacto seleccionado"""
        fila_seleccionada = self.contactos_tabla.currentRow()
        if fila_seleccionada < 0:
            QMessageBox.information(self, "Información", "Seleccione un contacto para eliminar")
            return
        
        contacto_id = self.contactos_tabla.item(fila_seleccionada, 0).data(Qt.UserRole)
        
        respuesta = QMessageBox.question(
            self,
            "Confirmar Eliminación",
            "¿Está seguro de que desea eliminar este contacto?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if respuesta == QMessageBox.Yes:
            exito, mensaje = self.repo.eliminar_contacto(contacto_id)
            if exito:
                QMessageBox.information(self, "Éxito", mensaje)
                self.cargar_contactos()
                self.contactos_modificados = True
            else:
                QMessageBox.warning(self, "Error", mensaje)
    
    def eliminar_empresa(self):
        """Elimina la empresa actual con confirmación especial si tiene contactos"""
        if not self.empresa_id:
            return
        
        # Verificar si tiene contactos
        contactos = self.repo.obtener_contactos_por_empresa(self.empresa_id)
        cantidad_contactos = len(contactos)
        
        if cantidad_contactos > 0:
            # Confirmación especial si tiene contactos
            respuesta = QMessageBox.warning(
                self,
                "Confirmar Eliminación",
                f"ADVERTENCIA: Esta empresa tiene {cantidad_contactos} contacto(s) asociado(s).\n\n"
                f"Si elimina la empresa, TODOS los contactos también serán eliminados.\n\n"
                f"¿Está seguro de que desea eliminar la empresa '{self.nombre_input.text()}' "
                f"y todos sus contactos?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No  # Botón por defecto es "No"
            )
        else:
            # Confirmación normal si no tiene contactos
            respuesta = QMessageBox.question(
                self,
                "Confirmar Eliminación",
                f"¿Está seguro de que desea eliminar la empresa '{self.nombre_input.text()}'?",
                QMessageBox.Yes | QMessageBox.No
            )
        
        if respuesta == QMessageBox.Yes:
            exito, mensaje = self.repo.eliminar_empresa(self.empresa_id)
            if exito:
                QMessageBox.information(self, "Éxito", mensaje)
                self.empresa_guardada.emit()  # Emitir señal para refrescar
                self.accept()
            else:
                QMessageBox.warning(self, "Error", mensaje)
    
    def validar(self) -> bool:
        """Valida los datos del formulario"""
        # Validar nombre
        nombre = self.nombre_input.text().strip()
        if not nombre:
            QMessageBox.warning(self, "Validación", "El nombre de la empresa es obligatorio")
            self.nombre_input.setFocus()
            return False
        
        # Validar rubro
        rubro_id = self.rubro_combo.currentData()
        if not rubro_id:
            QMessageBox.warning(self, "Validación", "Debe seleccionar un rubro")
            self.rubro_combo.setFocus()
            return False
        
        # Validar web (si se ingresó)
        web = self.web_input.text().strip()
        if web:
            valido, mensaje = self.validator.validar_url(web)
            if not valido:
                QMessageBox.warning(self, "Validación", f"URL inválida: {mensaje}")
                self.web_input.setFocus()
                return False
        
        # Verificar si ya existe otra empresa con el mismo nombre (si es nueva)
        if not self.empresa_id:
            empresas = self.repo.obtener_todas_empresas()
            if any(e.nombre_empresa.lower() == nombre.lower() for e in empresas):
                respuesta = QMessageBox.question(
                    self,
                    "Advertencia",
                    f"Ya existe una empresa con el nombre '{nombre}'.\n"
                    f"¿Desea continuar de todas formas?",
                    QMessageBox.Yes | QMessageBox.No
                )
                if respuesta != QMessageBox.Yes:
                    return False
        
        return True
    
    def guardar(self):
        """Guarda los datos de la empresa"""
        if not self.validar():
            return
        
        try:
            nombre = limpiar_texto(self.nombre_input.text())
            rubro_id = self.rubro_combo.currentData()
            localidad = limpiar_texto(self.localidad_input.text()) or None
            web = limpiar_texto(self.web_input.text()) or None
            
            if web:
                web = formatear_url(web)
            
            if self.empresa_id:
                # Actualizar empresa existente
                exito, mensaje = self.repo.actualizar_empresa(
                    self.empresa_id, nombre, rubro_id, localidad, web
                )
            else:
                # Crear nueva empresa
                exito, empresa, mensaje = self.repo.crear_empresa(
                    nombre, rubro_id, localidad, web
                )
                if exito:
                    self.empresa_id = empresa.id
                    # Habilitar botones de contactos
                    self.btn_agregar_contacto.setEnabled(True)
            
            if exito:
                QMessageBox.information(self, "Éxito", mensaje)
                self.empresa_guardada.emit()
                self.accept()
            else:
                QMessageBox.warning(self, "Error", mensaje)
                
        except Exception as e:
            logger.error(f"Error al guardar empresa: {str(e)}")
            QMessageBox.critical(self, "Error", f"Error al guardar empresa:\n{str(e)}")
