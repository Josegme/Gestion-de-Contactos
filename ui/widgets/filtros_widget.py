"""
Widget de panel de filtros lateral.
Incluye búsqueda general, filtros por rubro y localidad.
"""

import logging
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QLineEdit, QComboBox, QGroupBox,
                             QCheckBox, QScrollArea)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal

from database.repository import Repository

logger = logging.getLogger(__name__)
import config


class FiltrosWidget(QWidget):
    """Widget de panel de filtros"""
    
    # Señales emitidas cuando cambian los filtros
    filtros_aplicados = pyqtSignal(dict)  # Emite diccionario con filtros
    filtros_limpiados = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.repo = Repository()
        self.debounce_timer = QTimer()
        self.debounce_timer.setSingleShot(True)
        self.debounce_timer.timeout.connect(self.aplicar_busqueda)
        
        self.filtros_activos = {
            'busqueda': '',
            'rubros': [],
            'localidad': None
        }
        
        self.init_ui()
        self.cargar_opciones()
    
    def init_ui(self):
        """Inicializa la interfaz del widget"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Búsqueda general
        grupo_busqueda = QGroupBox("Búsqueda General")
        busqueda_layout = QVBoxLayout()
        
        self.busqueda_input = QLineEdit()
        self.busqueda_input.setPlaceholderText("Buscar en todos los campos...")
        self.busqueda_input.textChanged.connect(self.on_busqueda_changed)
        busqueda_layout.addWidget(self.busqueda_input)
        
        grupo_busqueda.setLayout(busqueda_layout)
        layout.addWidget(grupo_busqueda)
        
        # Filtro por rubro
        grupo_rubro = QGroupBox("Filtro por Rubro")
        rubro_layout = QVBoxLayout()
        
        # Área de scroll para checkboxes de rubros
        scroll_rubros = QScrollArea()
        scroll_rubros.setWidgetResizable(True)
        scroll_rubros.setMaximumHeight(150)
        
        widget_rubros = QWidget()
        self.rubros_layout = QVBoxLayout()
        widget_rubros.setLayout(self.rubros_layout)
        
        self.checkboxes_rubros = {}
        scroll_rubros.setWidget(widget_rubros)
        rubro_layout.addWidget(scroll_rubros)
        
        grupo_rubro.setLayout(rubro_layout)
        layout.addWidget(grupo_rubro)
        
        # Filtro por localidad
        grupo_localidad = QGroupBox("Filtro por Localidad")
        localidad_layout = QVBoxLayout()
        
        self.localidad_combo = QComboBox()
        self.localidad_combo.setEditable(True)
        self.localidad_combo.lineEdit().setPlaceholderText("Todas las localidades")
        self.localidad_combo.currentTextChanged.connect(self.on_localidad_changed)
        localidad_layout.addWidget(self.localidad_combo)
        
        grupo_localidad.setLayout(localidad_layout)
        layout.addWidget(grupo_localidad)
        
        # Botones
        btn_layout = QHBoxLayout()
        
        self.btn_aplicar = QPushButton("Aplicar Filtros")
        self.btn_aplicar.clicked.connect(self.aplicar_filtros)
        btn_layout.addWidget(self.btn_aplicar)
        
        self.btn_limpiar = QPushButton("Limpiar")
        self.btn_limpiar.clicked.connect(self.limpiar_filtros)
        btn_layout.addWidget(self.btn_limpiar)
        
        layout.addLayout(btn_layout)
        
        # Indicador de resultados
        self.resultados_label = QLabel("Mostrando todos los registros")
        self.resultados_label.setWordWrap(True)
        layout.addWidget(self.resultados_label)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def cargar_opciones(self):
        """Carga las opciones de rubros y localidades"""
        try:
            # Cargar rubros activos
            rubros = self.repo.obtener_todos_rubros(solo_activos=True)
            
            # Limpiar layout anterior
            while self.rubros_layout.count():
                child = self.rubros_layout.takeAt(0)
                if child.widget():
                    child.widget().deleteLater()
            
            self.checkboxes_rubros = {}
            
            for rubro in rubros:
                checkbox = QCheckBox(rubro.nombre)
                # Guardar el ID del rubro como propiedad del checkbox
                checkbox.rubro_id = rubro.id
                checkbox.stateChanged.connect(self.on_rubro_changed)
                self.rubros_layout.addWidget(checkbox)
                self.checkboxes_rubros[rubro.id] = checkbox
            
            self.rubros_layout.addStretch()
            
            # Cargar localidades
            localidades = self.repo.obtener_localidades_unicas()
            self.localidad_combo.clear()
            self.localidad_combo.addItem("Todas las localidades", None)
            
            for localidad in localidades:
                self.localidad_combo.addItem(localidad, localidad)
            
        except Exception as e:
            logger.error(f"Error al cargar opciones de filtros: {str(e)}")
    
    def on_busqueda_changed(self, texto):
        """Maneja el cambio en el campo de búsqueda con debounce"""
        self.filtros_activos['busqueda'] = texto.strip()
        # Reiniciar timer de debounce
        self.debounce_timer.stop()
        self.debounce_timer.start(config.SEARCH_DEBOUNCE_MS)
    
    def aplicar_busqueda(self):
        """Aplica la búsqueda después del debounce"""
        self.aplicar_filtros()
    
    def on_rubro_changed(self):
        """Maneja el cambio en los checkboxes de rubros"""
        rubros_seleccionados = []
        for rubro_id, checkbox in self.checkboxes_rubros.items():
            if checkbox.isChecked():
                rubros_seleccionados.append(getattr(checkbox, 'rubro_id', rubro_id))
        
        self.filtros_activos['rubros'] = rubros_seleccionados
    
    def on_localidad_changed(self, texto):
        """Maneja el cambio en el combo de localidad"""
        if texto == "Todas las localidades" or not texto:
            self.filtros_activos['localidad'] = None
        else:
            self.filtros_activos['localidad'] = texto.strip()
    
    def aplicar_filtros(self):
        """Aplica los filtros y emite señal"""
        self.filtros_aplicados.emit(self.filtros_activos.copy())
    
    def limpiar_filtros(self):
        """Limpia todos los filtros"""
        # Limpiar búsqueda
        self.busqueda_input.clear()
        
        # Desmarcar todos los rubros
        for checkbox in self.checkboxes_rubros.values():
            checkbox.setChecked(False)
        
        # Resetear localidad
        self.localidad_combo.setCurrentIndex(0)
        
        # Limpiar filtros activos
        self.filtros_activos = {
            'busqueda': '',
            'rubros': [],
            'localidad': None
        }
        
        self.filtros_limpiados.emit()
        self.actualizar_resultados(0, 0)
    
    def actualizar_resultados(self, total: int, filtrados: int):
        """
        Actualiza el indicador de resultados.
        
        Args:
            total: Total de registros
            filtrados: Cantidad de registros filtrados
        """
        if filtrados == total:
            self.resultados_label.setText(f"Mostrando todos los registros ({total})")
        else:
            self.resultados_label.setText(
                f"Mostrando {filtrados} de {total} registros"
            )
    
    def obtener_filtros(self) -> dict:
        """Retorna el diccionario de filtros activos"""
        return self.filtros_activos.copy()
