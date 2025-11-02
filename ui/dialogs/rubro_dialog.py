"""
Diálogo para gestión de rubros.
Permite crear, editar, activar y desactivar rubros.
"""

import logging
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                             QTableWidget, QTableWidgetItem, QHeaderView,
                             QMessageBox, QLineEdit, QDialogButtonBox)
from PyQt5.QtCore import Qt

from database.repository import Repository

logger = logging.getLogger(__name__)


class RubroDialog(QDialog):
    """Diálogo para gestionar rubros"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.repo = Repository()
        self.init_ui()
        self.cargar_rubros()
    
    def init_ui(self):
        """Inicializa la interfaz del diálogo"""
        self.setWindowTitle("Gestión de Rubros")
        self.setMinimumWidth(600)
        self.setMinimumHeight(400)
        
        layout = QVBoxLayout()
        
        # Tabla de rubros
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(4)
        self.tabla.setHorizontalHeaderLabels(["ID", "Nombre", "Estado", "Fecha Creación"])
        self.tabla.horizontalHeader().setStretchLastSection(True)
        self.tabla.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabla.setSelectionMode(QTableWidget.SingleSelection)
        self.tabla.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.tabla)
        
        # Botones de acción
        btn_layout = QHBoxLayout()
        
        self.btn_nuevo = QPushButton("Nuevo Rubro")
        self.btn_nuevo.clicked.connect(self.nuevo_rubro)
        btn_layout.addWidget(self.btn_nuevo)
        
        self.btn_editar = QPushButton("Editar")
        self.btn_editar.clicked.connect(self.editar_rubro)
        btn_layout.addWidget(self.btn_editar)
        
        self.btn_toggle = QPushButton("Activar/Desactivar")
        self.btn_toggle.clicked.connect(self.toggle_rubro)
        btn_layout.addWidget(self.btn_toggle)
        
        self.btn_eliminar = QPushButton("Eliminar")
        self.btn_eliminar.setStyleSheet("QPushButton { background-color: #d32f2f; color: white; }")
        self.btn_eliminar.clicked.connect(self.eliminar_rubro)
        btn_layout.addWidget(self.btn_eliminar)
        
        btn_layout.addStretch()
        
        # Botones de cierre
        button_box = QDialogButtonBox(QDialogButtonBox.Close)
        button_box.rejected.connect(self.close)
        btn_layout.addWidget(button_box)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)
    
    def cargar_rubros(self):
        """Carga todos los rubros en la tabla"""
        try:
            rubros = self.repo.obtener_todos_rubros(solo_activos=False)
            self.tabla.setRowCount(len(rubros))
            
            for row, rubro in enumerate(rubros):
                self.tabla.setItem(row, 0, QTableWidgetItem(str(rubro.id)))
                self.tabla.setItem(row, 1, QTableWidgetItem(rubro.nombre))
                estado = "Activo" if rubro.activo else "Inactivo"
                self.tabla.setItem(row, 2, QTableWidgetItem(estado))
                fecha = rubro.fecha_creacion or ""
                self.tabla.setItem(row, 3, QTableWidgetItem(fecha))
                
                # Colorear filas inactivas
                if not rubro.activo:
                    for col in range(4):
                        item = self.tabla.item(row, col)
                        if item:
                            item.setForeground(Qt.gray)
            
            self.tabla.resizeColumnsToContents()
            
        except Exception as e:
            logger.error(f"Error al cargar rubros: {str(e)}")
            QMessageBox.critical(self, "Error", f"Error al cargar rubros:\n{str(e)}")
    
    def nuevo_rubro(self):
        """Abre diálogo para crear nuevo rubro"""
        from PyQt5.QtWidgets import QInputDialog
        
        nombre, ok = QInputDialog.getText(
            self,
            "Nuevo Rubro",
            "Nombre del rubro:",
            text=""
        )
        
        if ok and nombre.strip():
            nombre = nombre.strip()
            
            # Verificar si ya existe
            rubros = self.repo.obtener_todos_rubros()
            if any(r.nombre.lower() == nombre.lower() for r in rubros):
                QMessageBox.warning(self, "Advertencia", 
                                  f"Ya existe un rubro con el nombre '{nombre}'")
                return
            
            exito, rubro, mensaje = self.repo.crear_rubro(nombre, activo=True)
            
            if exito:
                QMessageBox.information(self, "Éxito", mensaje)
                self.cargar_rubros()
            else:
                QMessageBox.warning(self, "Error", mensaje)
    
    def editar_rubro(self):
        """Edita el rubro seleccionado"""
        fila_seleccionada = self.tabla.currentRow()
        if fila_seleccionada < 0:
            QMessageBox.information(self, "Información", "Seleccione un rubro para editar")
            return
        
        rubro_id = int(self.tabla.item(fila_seleccionada, 0).text())
        rubro_actual = self.repo.obtener_rubro_por_id(rubro_id)
        
        if not rubro_actual:
            QMessageBox.warning(self, "Error", "Rubro no encontrado")
            return
        
        from PyQt5.QtWidgets import QInputDialog
        
        nombre, ok = QInputDialog.getText(
            self,
            "Editar Rubro",
            "Nuevo nombre del rubro:",
            text=rubro_actual.nombre
        )
        
        if ok and nombre.strip():
            nombre = nombre.strip()
            
            # Verificar si ya existe otro con ese nombre
            rubros = self.repo.obtener_todos_rubros()
            if any(r.id != rubro_id and r.nombre.lower() == nombre.lower() for r in rubros):
                QMessageBox.warning(self, "Advertencia", 
                                  f"Ya existe otro rubro con el nombre '{nombre}'")
                return
            
            exito, mensaje = self.repo.actualizar_rubro(rubro_id, nombre)
            
            if exito:
                QMessageBox.information(self, "Éxito", mensaje)
                self.cargar_rubros()
            else:
                QMessageBox.warning(self, "Error", mensaje)
    
    def toggle_rubro(self):
        """Activa o desactiva el rubro seleccionado"""
        fila_seleccionada = self.tabla.currentRow()
        if fila_seleccionada < 0:
            QMessageBox.information(self, "Información", "Seleccione un rubro")
            return
        
        rubro_id = int(self.tabla.item(fila_seleccionada, 0).text())
        rubro = self.repo.obtener_rubro_por_id(rubro_id)
        
        if not rubro:
            QMessageBox.warning(self, "Error", "Rubro no encontrado")
            return
        
        # Verificar si hay empresas usando este rubro
        if rubro.activo:  # Si está activo, quiere desactivarlo
            cantidad = self.repo.contar_empresas_por_rubro(rubro_id)
            if cantidad > 0:
                respuesta = QMessageBox.warning(
                    self,
                    "Advertencia",
                    f"Este rubro está siendo usado por {cantidad} empresa(s).\n"
                    f"¿Desea desactivarlo de todas formas?\n\n"
                    f"Las empresas seguirán asociadas pero no aparecerá en las listas.",
                    QMessageBox.Yes | QMessageBox.No
                )
                if respuesta != QMessageBox.Yes:
                    return
        
        exito, mensaje = self.repo.toggle_rubro_activo(rubro_id)
        
        if exito:
            QMessageBox.information(self, "Éxito", mensaje)
            self.cargar_rubros()
        else:
            QMessageBox.warning(self, "Error", mensaje)
    
    def eliminar_rubro(self):
        """Elimina permanentemente el rubro seleccionado"""
        fila_seleccionada = self.tabla.currentRow()
        if fila_seleccionada < 0:
            QMessageBox.information(self, "Información", "Seleccione un rubro para eliminar")
            return
        
        rubro_id = int(self.tabla.item(fila_seleccionada, 0).text())
        rubro = self.repo.obtener_rubro_por_id(rubro_id)
        
        if not rubro:
            QMessageBox.warning(self, "Error", "Rubro no encontrado")
            return
        
        # Verificar si tiene empresas asociadas
        cantidad = self.repo.contar_empresas_por_rubro(rubro_id)
        
        # Mensaje de confirmación personalizado
        if rubro.activo:
            mensaje = (
                f"⚠️ ADVERTENCIA: El rubro '{rubro.nombre}' está ACTIVO.\n\n"
                f"Para eliminarlo, primero debe DESACTIVARLO.\n\n"
                f"¿Desea desactivarlo ahora?"
            )
            respuesta = QMessageBox.warning(
                self,
                "Rubro Activo",
                mensaje,
                QMessageBox.Yes | QMessageBox.No
            )
            if respuesta == QMessageBox.Yes:
                self.toggle_rubro()
            return
        elif cantidad > 0:
            mensaje = (
                f"⚠️ NO SE PUEDE ELIMINAR\n\n"
                f"El rubro '{rubro.nombre}' tiene {cantidad} empresa(s) asociada(s).\n\n"
                f"Debe eliminar o cambiar el rubro de esas empresas primero."
            )
            QMessageBox.warning(self, "No se puede eliminar", mensaje)
            return
        
        # Confirmación final
        mensaje = (
            f"¿Está seguro de que desea ELIMINAR PERMANENTEMENTE el rubro:\n\n"
            f"'{rubro.nombre}'?\n\n"
            f"Esta acción NO se puede deshacer."
        )
        respuesta = QMessageBox.warning(
            self,
            "Confirmar Eliminación",
            mensaje,
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No  # Por defecto "No" para evitar eliminaciones accidentales
        )
        
        if respuesta == QMessageBox.Yes:
            exito, mensaje = self.repo.eliminar_rubro(rubro_id)
            
            if exito:
                QMessageBox.information(self, "Éxito", mensaje)
                self.cargar_rubros()
            else:
                QMessageBox.warning(self, "Error", mensaje)
