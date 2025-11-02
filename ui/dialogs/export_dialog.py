"""
Diálogo para configuración de exportación.
Permite seleccionar formato, registros y columnas a exportar.
"""

import logging
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QRadioButton, QButtonGroup, QGroupBox,
                             QCheckBox, QScrollArea, QWidget, QMessageBox,
                             QDialogButtonBox, QLineEdit)
from PyQt5.QtCore import Qt

logger = logging.getLogger(__name__)


class ExportDialog(QDialog):
    """Diálogo para configurar opciones de exportación"""
    
    def __init__(self, parent=None, total_registros=0, registros_filtrados=0, 
                 registros_seleccionados=0, columnas_disponibles=None):
        super().__init__(parent)
        self.total_registros = total_registros
        self.registros_filtrados = registros_filtrados
        self.registros_seleccionados = registros_seleccionados
        self.columnas_disponibles = columnas_disponibles or []
        self.resultado = None
        self.init_ui()
    
    def init_ui(self):
        """Inicializa la interfaz del diálogo"""
        self.setWindowTitle("Exportar Datos")
        self.setMinimumWidth(500)
        self.setMinimumHeight(600)
        
        layout = QVBoxLayout()
        
        # Grupo: Formato de Exportación
        grupo_formato = QGroupBox("Formato de Exportación")
        formato_layout = QVBoxLayout()
        
        self.formato_group = QButtonGroup()
        
        self.radio_excel = QRadioButton("Excel (.xlsx)")
        self.radio_excel.setChecked(True)
        self.formato_group.addButton(self.radio_excel, 0)
        formato_layout.addWidget(self.radio_excel)
        
        self.radio_pdf = QRadioButton("PDF (.pdf)")
        self.formato_group.addButton(self.radio_pdf, 1)
        formato_layout.addWidget(self.radio_pdf)
        
        grupo_formato.setLayout(formato_layout)
        layout.addWidget(grupo_formato)
        
        # Grupo: Registros a Exportar
        grupo_registros = QGroupBox("Registros a Exportar")
        registros_layout = QVBoxLayout()
        
        self.registros_group = QButtonGroup()
        
        self.radio_todos = QRadioButton(f"Todos los registros ({self.total_registros})")
        self.radio_todos.setChecked(True)
        self.registros_group.addButton(self.radio_todos, 0)
        registros_layout.addWidget(self.radio_todos)
        
        if self.registros_filtrados > 0:
            self.radio_filtrados = QRadioButton(
                f"Solo registros filtrados ({self.registros_filtrados})"
            )
            self.registros_group.addButton(self.radio_filtrados, 1)
            registros_layout.addWidget(self.radio_filtrados)
        
        if self.registros_seleccionados > 0:
            self.radio_seleccionados = QRadioButton(
                f"Solo seleccionados ({self.registros_seleccionados})"
            )
            self.registros_group.addButton(self.radio_seleccionados, 2)
            registros_layout.addWidget(self.radio_seleccionados)
        else:
            self.radio_seleccionados = None
        
        grupo_registros.setLayout(registros_layout)
        layout.addWidget(grupo_registros)
        
        # Grupo: Columnas a Incluir
        grupo_columnas = QGroupBox("Columnas a Incluir")
        columnas_layout = QVBoxLayout()
        
        # Botones de selección rápida
        btn_columnas_layout = QHBoxLayout()
        self.btn_seleccionar_todo = QPushButton("Seleccionar Todo")
        self.btn_seleccionar_todo.clicked.connect(self.seleccionar_todas_columnas)
        btn_columnas_layout.addWidget(self.btn_seleccionar_todo)
        
        self.btn_deseleccionar_todo = QPushButton("Deseleccionar Todo")
        self.btn_deseleccionar_todo.clicked.connect(self.deseleccionar_todas_columnas)
        btn_columnas_layout.addWidget(self.btn_deseleccionar_todo)
        columnas_layout.addLayout(btn_columnas_layout)
        
        # Área de scroll para checkboxes de columnas
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMaximumHeight(200)
        
        widget_columnas = QWidget()
        self.columnas_layout = QVBoxLayout()
        widget_columnas.setLayout(self.columnas_layout)
        
        self.checkboxes_columnas = {}
        columnas_por_defecto = [
            'nombre_empresa', 'rubro_nombre', 'localidad',
            'nombre', 'apellido', 'cargo', 'mail', 'telefono',
            'redes_sociales', 'web'
        ]
        
        for columna in self.columnas_disponibles:
            checkbox = QCheckBox(columna.replace('_', ' ').title())
            
            # Seleccionar por defecto las columnas principales
            if columna in columnas_por_defecto:
                checkbox.setChecked(True)
            
            self.checkboxes_columnas[columna] = checkbox
            self.columnas_layout.addWidget(checkbox)
        
        self.columnas_layout.addStretch()
        scroll.setWidget(widget_columnas)
        columnas_layout.addWidget(scroll)
        
        grupo_columnas.setLayout(columnas_layout)
        layout.addWidget(grupo_columnas)
        
        # Grupo: Opciones PDF (solo visible si PDF está seleccionado)
        grupo_pdf = QGroupBox("Opciones PDF")
        pdf_layout = QVBoxLayout()
        
        # Orientación
        orientacion_layout = QHBoxLayout()
        orientacion_layout.addWidget(QLabel("Orientación:"))
        
        self.orientacion_group = QButtonGroup()
        self.radio_vertical = QRadioButton("Vertical")
        self.radio_vertical.setChecked(True)
        self.orientacion_group.addButton(self.radio_vertical, 0)
        orientacion_layout.addWidget(self.radio_vertical)
        
        self.radio_horizontal = QRadioButton("Horizontal")
        self.orientacion_group.addButton(self.radio_horizontal, 1)
        orientacion_layout.addWidget(self.radio_horizontal)
        orientacion_layout.addStretch()
        
        pdf_layout.addLayout(orientacion_layout)
        
        # Título
        titulo_layout = QHBoxLayout()
        titulo_layout.addWidget(QLabel("Título:"))
        self.titulo_input = QLineEdit("Contactos Empresariales")
        titulo_layout.addWidget(self.titulo_input)
        pdf_layout.addLayout(titulo_layout)
        
        # Opciones adicionales
        self.check_fecha = QCheckBox("Incluir fecha de generación")
        self.check_fecha.setChecked(True)
        pdf_layout.addWidget(self.check_fecha)
        
        self.check_pagina = QCheckBox("Incluir número de página")
        self.check_pagina.setChecked(True)
        pdf_layout.addWidget(self.check_pagina)
        
        grupo_pdf.setLayout(pdf_layout)
        layout.addWidget(grupo_pdf)
        
        # Conectar señal para mostrar/ocultar opciones PDF
        self.radio_pdf.toggled.connect(grupo_pdf.setVisible)
        grupo_pdf.setVisible(False)
        
        # Botones principales
        button_box = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        button_box.accepted.connect(self.aceptar)
        button_box.rejected.connect(self.reject)
        
        # Crear label de preview
        self.preview_label = QLabel()
        self.actualizar_preview()
        layout.addWidget(self.preview_label)
        
        layout.addWidget(button_box)
        self.setLayout(layout)
    
    def seleccionar_todas_columnas(self):
        """Selecciona todas las columnas"""
        for checkbox in self.checkboxes_columnas.values():
            checkbox.setChecked(True)
    
    def deseleccionar_todas_columnas(self):
        """Deselecciona todas las columnas"""
        for checkbox in self.checkboxes_columnas.values():
            checkbox.setChecked(False)
    
    def actualizar_preview(self):
        """Actualiza el preview de cantidad de registros"""
        if self.radio_seleccionados and self.radio_seleccionados.isChecked():
            cantidad = self.registros_seleccionados
            tipo = "seleccionados"
        elif hasattr(self, 'radio_filtrados') and self.radio_filtrados.isChecked():
            cantidad = self.registros_filtrados
            tipo = "filtrados"
        else:
            cantidad = self.total_registros
            tipo = "totales"
        
        columnas_seleccionadas = sum(1 for cb in self.checkboxes_columnas.values() if cb.isChecked())
        
        self.preview_label.setText(
            f"Se exportarán {cantidad} registro(s) {tipo} "
            f"con {columnas_seleccionadas} columna(s) seleccionada(s)."
        )
    
    def aceptar(self):
        """Valida y acepta el diálogo"""
        # Validar que haya al menos una columna seleccionada
        columnas_seleccionadas = [
            col for col, checkbox in self.checkboxes_columnas.items()
            if checkbox.isChecked()
        ]
        
        if not columnas_seleccionadas:
            QMessageBox.warning(
                self,
                "Validación",
                "Debe seleccionar al menos una columna para exportar."
            )
            return
        
        # Validar registros seleccionados
        if self.radio_seleccionados and self.radio_seleccionados.isChecked():
            if self.registros_seleccionados == 0:
                QMessageBox.warning(
                    self,
                    "Validación",
                    "No hay registros seleccionados para exportar."
                )
                return
        
        # Preparar resultado
        formato = "excel" if self.radio_excel.isChecked() else "pdf"
        
        if self.radio_seleccionados and self.radio_seleccionados.isChecked():
            tipo_registros = "seleccionados"
        elif hasattr(self, 'radio_filtrados') and self.radio_filtrados.isChecked():
            tipo_registros = "filtrados"
        else:
            tipo_registros = "todos"
        
        opciones_pdf = {}
        if formato == "pdf":
            opciones_pdf = {
                'orientacion': 'horizontal' if self.radio_horizontal.isChecked() else 'vertical',
                'titulo': self.titulo_input.text().strip() or "Contactos Empresariales",
                'incluir_fecha': self.check_fecha.isChecked(),
                'incluir_pagina': self.check_pagina.isChecked()
            }
        
        self.resultado = {
            'formato': formato,
            'tipo_registros': tipo_registros,
            'columnas': columnas_seleccionadas,
            'opciones_pdf': opciones_pdf
        }
        
        self.accept()
    
    def obtener_resultado(self):
        """Retorna el resultado de la configuración"""
        return self.resultado
