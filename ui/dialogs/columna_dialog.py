"""
Diálogo para gestión de columnas personalizadas.
Permite crear y gestionar campos personalizados para contactos.
"""

import logging
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                             QTableWidget, QTableWidgetItem, QHeaderView,
                             QMessageBox, QDialogButtonBox, QComboBox, QLabel,
                             QLineEdit)
from PyQt5.QtCore import Qt

from database.repository import Repository

logger = logging.getLogger(__name__)


class ColumnaDialog(QDialog):
    """Diálogo para gestionar columnas personalizadas"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.repo = Repository()
        self.init_ui()
        self.cargar_columnas()
    
    def init_ui(self):
        """Inicializa la interfaz del diálogo"""
        self.setWindowTitle("Columnas Personalizadas")
        self.setMinimumWidth(600)
        self.setMinimumHeight(400)
        
        layout = QVBoxLayout()
        
        # Tabla de columnas
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(4)
        self.tabla.setHorizontalHeaderLabels(["Nombre", "Tipo", "Estado", "Fecha Creación"])
        self.tabla.horizontalHeader().setStretchLastSection(True)
        self.tabla.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabla.setSelectionMode(QTableWidget.SingleSelection)
        self.tabla.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.tabla)
        
        # Botones de acción
        btn_layout = QHBoxLayout()
        
        self.btn_nuevo = QPushButton("Nueva Columna")
        self.btn_nuevo.clicked.connect(self.nueva_columna)
        btn_layout.addWidget(self.btn_nuevo)
        
        self.btn_editar = QPushButton("Editar")
        self.btn_editar.clicked.connect(self.editar_columna)
        btn_layout.addWidget(self.btn_editar)
        
        self.btn_toggle = QPushButton("Activar/Desactivar")
        self.btn_toggle.clicked.connect(self.toggle_columna)
        btn_layout.addWidget(self.btn_toggle)
        
        self.btn_eliminar = QPushButton("Eliminar")
        self.btn_eliminar.setStyleSheet("QPushButton { background-color: #d32f2f; color: white; }")
        self.btn_eliminar.clicked.connect(self.eliminar_columna)
        btn_layout.addWidget(self.btn_eliminar)
        
        btn_layout.addStretch()
        
        # Botones de cierre
        button_box = QDialogButtonBox(QDialogButtonBox.Close)
        button_box.rejected.connect(self.close)
        btn_layout.addWidget(button_box)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)
    
    def cargar_columnas(self):
        """Carga todas las columnas personalizadas en la tabla"""
        try:
            columnas = self.repo.obtener_todas_columnas_personalizadas(solo_activas=False)
            self.tabla.setRowCount(len(columnas))
            
            for row, columna in enumerate(columnas):
                self.tabla.setItem(row, 0, QTableWidgetItem(columna.nombre_columna))
                
                # Mapear tipos de datos a nombres más legibles
                tipo_map = {
                    "TEXT": "Texto",
                    "NUMBER": "Número",
                    "DATE": "Fecha",
                    "URL": "URL"
                }
                tipo_display = tipo_map.get(columna.tipo_dato, columna.tipo_dato)
                self.tabla.setItem(row, 1, QTableWidgetItem(tipo_display))
                
                estado = "Activa" if columna.activo else "Inactiva"
                self.tabla.setItem(row, 2, QTableWidgetItem(estado))
                fecha = columna.fecha_creacion or ""
                self.tabla.setItem(row, 3, QTableWidgetItem(fecha))
                
                # Colorear filas inactivas
                if not columna.activo:
                    for col in range(4):
                        item = self.tabla.item(row, col)
                        if item:
                            item.setForeground(Qt.gray)
            
            self.tabla.resizeColumnsToContents()
            
        except Exception as e:
            logger.error(f"Error al cargar columnas: {str(e)}")
            QMessageBox.critical(self, "Error", f"Error al cargar columnas:\n{str(e)}")
    
    def nueva_columna(self):
        """Abre diálogo para crear nueva columna personalizada"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Nueva Columna Personalizada")
        dialog.setMinimumWidth(350)
        
        layout = QVBoxLayout()
        
        # Nombre
        layout.addWidget(QLabel("Nombre de la columna:"))
        nombre_input = QLineEdit()
        nombre_input.setPlaceholderText("Ej: LinkedIn, Cumpleaños, etc.")
        layout.addWidget(nombre_input)
        
        # Tipo
        layout.addWidget(QLabel("Tipo de dato:"))
        tipo_combo = QComboBox()
        tipo_combo.addItems(["Texto", "Número", "Fecha", "URL"])
        layout.addWidget(tipo_combo)
        
        # Botones
        btn_layout = QHBoxLayout()
        btn_ok = QPushButton("Crear")
        btn_cancel = QPushButton("Cancelar")
        btn_layout.addWidget(btn_ok)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)
        
        dialog.setLayout(layout)
        
        # Mapeo de tipos
        tipo_map = {
            "Texto": "TEXT",
            "Número": "NUMBER",
            "Fecha": "DATE",
            "URL": "URL"
        }
        
        btn_ok.clicked.connect(dialog.accept)
        btn_cancel.clicked.connect(dialog.reject)
        
        if dialog.exec_() == QDialog.Accepted:
            nombre = nombre_input.text().strip()
            if not nombre:
                QMessageBox.warning(self, "Advertencia", "El nombre no puede estar vacío")
                return
            
            tipo_seleccionado = tipo_combo.currentText()
            tipo_dato = tipo_map[tipo_seleccionado]
            
            # Verificar si ya existe
            columnas = self.repo.obtener_todas_columnas_personalizadas()
            if any(c.nombre_columna.lower() == nombre.lower() for c in columnas):
                QMessageBox.warning(self, "Advertencia", 
                                  f"Ya existe una columna con el nombre '{nombre}'")
                return
            
            exito, columna, mensaje = self.repo.crear_columna_personalizada(
                nombre, tipo_dato, activo=True
            )
            
            if exito:
                QMessageBox.information(self, "Éxito", mensaje)
                self.cargar_columnas()
            else:
                QMessageBox.warning(self, "Error", mensaje)
    
    def editar_columna(self):
        """Edita el nombre de la columna seleccionada"""
        fila_seleccionada = self.tabla.currentRow()
        if fila_seleccionada < 0:
            QMessageBox.information(self, "Información", "Seleccione una columna para editar")
            return
        
        nombre_actual = self.tabla.item(fila_seleccionada, 0).text()
        
        # Buscar la columna
        columnas = self.repo.obtener_todas_columnas_personalizadas()
        columna_actual = next((c for c in columnas if c.nombre_columna == nombre_actual), None)
        
        if not columna_actual:
            QMessageBox.warning(self, "Error", "Columna no encontrada")
            return
        
        from PyQt5.QtWidgets import QInputDialog
        
        nombre, ok = QInputDialog.getText(
            self,
            "Editar Columna",
            "Nuevo nombre de la columna:",
            text=columna_actual.nombre_columna
        )
        
        if ok and nombre.strip():
            nombre = nombre.strip()
            
            # Verificar si ya existe otra con ese nombre
            if any(c.id != columna_actual.id and c.nombre_columna.lower() == nombre.lower() 
                   for c in columnas):
                QMessageBox.warning(self, "Advertencia", 
                                  f"Ya existe otra columna con el nombre '{nombre}'")
                return
            
            exito, mensaje = self.repo.actualizar_columna_personalizada(
                columna_actual.id, nombre
            )
            
            if exito:
                QMessageBox.information(self, "Éxito", mensaje)
                self.cargar_columnas()
            else:
                QMessageBox.warning(self, "Error", mensaje)
    
    def toggle_columna(self):
        """Activa o desactiva la columna seleccionada"""
        fila_seleccionada = self.tabla.currentRow()
        if fila_seleccionada < 0:
            QMessageBox.information(self, "Información", "Seleccione una columna")
            return
        
        nombre = self.tabla.item(fila_seleccionada, 0).text()
        
        # Buscar la columna
        columnas = self.repo.obtener_todas_columnas_personalizadas()
        columna = next((c for c in columnas if c.nombre_columna == nombre), None)
        
        if not columna:
            QMessageBox.warning(self, "Error", "Columna no encontrada")
            return
        
        exito, mensaje = self.repo.toggle_columna_personalizada_activa(columna.id)
        
        if exito:
            QMessageBox.information(self, "Éxito", mensaje)
            self.cargar_columnas()
        else:
            QMessageBox.warning(self, "Error", mensaje)
    
    def eliminar_columna(self):
        """Elimina permanentemente la columna seleccionada"""
        fila_seleccionada = self.tabla.currentRow()
        if fila_seleccionada < 0:
            QMessageBox.information(self, "Información", "Seleccione una columna para eliminar")
            return
        
        nombre = self.tabla.item(fila_seleccionada, 0).text()
        
        # Buscar la columna
        columnas = self.repo.obtener_todas_columnas_personalizadas()
        columna = next((c for c in columnas if c.nombre_columna == nombre), None)
        
        if not columna:
            QMessageBox.warning(self, "Error", "Columna no encontrada")
            return
        
        # Contar datos asociados
        cantidad = self.repo.contar_datos_por_columna(columna.id)
        
        # Mensaje de advertencia
        if cantidad > 0:
            mensaje = (
                f"⚠️ ADVERTENCIA: ELIMINACIÓN PERMANENTE\n\n"
                f"La columna '{columna.nombre_columna}' tiene {cantidad} dato(s) asociado(s).\n\n"
                f"Al eliminar esta columna, se PERDERÁN TODOS estos datos en todos los contactos.\n\n"
                f"Esta acción NO se puede deshacer.\n\n"
                f"¿Está seguro de que desea continuar?"
            )
        else:
            mensaje = (
                f"¿Está seguro de que desea ELIMINAR PERMANENTEMENTE la columna:\n\n"
                f"'{columna.nombre_columna}'?\n\n"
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
            exito, mensaje = self.repo.eliminar_columna_personalizada(columna.id)
            
            if exito:
                QMessageBox.information(self, "Éxito", mensaje)
                self.cargar_columnas()
            else:
                QMessageBox.warning(self, "Error", mensaje)
