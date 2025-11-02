"""
Widget de tabla principal para mostrar empresas y contactos.
Incluye ordenamiento, selección múltiple y menú contextual.
"""

import logging
from PyQt5.QtWidgets import (QTableWidget, QTableWidgetItem, QHeaderView,
                             QMenu, QMessageBox, QAbstractItemView, QApplication)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QClipboard

logger = logging.getLogger(__name__)


class TablaEmpresas(QTableWidget):
    """Widget de tabla personalizado para mostrar contactos empresariales"""
    
    # Señales
    editar_solicitado = pyqtSignal(int)  # Emite ID del contacto a editar
    eliminar_solicitado = pyqtSignal(int)  # Emite ID del contacto a eliminar
    doble_clic_en_fila = pyqtSignal(int)  # Emite ID del contacto al hacer doble clic
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_tabla()
        self.datos_mostrados = []  # Lista de diccionarios con los datos
    
    def setup_tabla(self):
        """Configura las propiedades de la tabla"""
        # Configurar columnas iniciales
        columnas_base = [
            "Empresa", "Rubro", "Localidad", "Nombre", "Apellido",
            "Cargo", "Mail", "Teléfono", "Redes Sociales", "Web"
        ]
        self.setColumnCount(len(columnas_base))
        self.setHorizontalHeaderLabels(columnas_base)
        
        # Configurar comportamiento
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setSelectionMode(QAbstractItemView.ExtendedSelection)  # Selección múltiple
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setAlternatingRowColors(True)
        self.setSortingEnabled(True)
        
        # Configurar encabezados
        header = self.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionsMovable(True)
        header.setSectionResizeMode(QHeaderView.Interactive)
        
        # Conectar señales
        self.itemDoubleClicked.connect(self.on_doble_clic)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.mostrar_menu_contextual)
        
        # Habilitar copiar con Ctrl+C
        self.setup_atajos()
    
    def setup_atajos(self):
        """Configura atajos de teclado"""
        # El atajo Ctrl+C se manejará en el menú contextual
        pass
    
    def cargar_datos(self, datos: list, columnas: list):
        """
        Carga datos en la tabla.
        
        Args:
            datos: Lista de diccionarios con los datos
            columnas: Lista de nombres de columnas a mostrar
        """
        try:
            self.datos_mostrados = datos
            
            # Configurar columnas
            self.setColumnCount(len(columnas))
            self.setHorizontalHeaderLabels([col.replace('_', ' ').title() for col in columnas])
            
            # Limpiar tabla
            self.setRowCount(len(datos))
            
            # Llenar datos
            for row, registro in enumerate(datos):
                for col, columna in enumerate(columnas):
                    valor = registro.get(columna, "")
                    item = QTableWidgetItem(str(valor) if valor is not None else "")
                    item.setData(Qt.UserRole, registro.get('contacto_id'))  # Guardar ID
                    
                    # Alineación según tipo
                    if columna in ['nombre_empresa', 'nombre', 'apellido', 'cargo']:
                        item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
                    else:
                        item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
                    
                    self.setItem(row, col, item)
                
                # Colorear filas alternadas (ya configurado con setAlternatingRowColors)
            
            # Ajustar columnas
            self.resizeColumnsToContents()
            
            # Establecer ancho mínimo para columnas
            header = self.horizontalHeader()
            for col in range(len(columnas)):
                width = header.sectionSize(col)
                if width < 80:
                    header.resizeSection(col, 80)
            
            logger.debug(f"Tabla cargada con {len(datos)} registros")
            
        except Exception as e:
            logger.error(f"Error al cargar datos en tabla: {str(e)}")
    
    def obtener_filas_seleccionadas(self) -> list:
        """
        Obtiene los IDs de los contactos en las filas seleccionadas.
        
        Returns:
            Lista de IDs de contactos
        """
        ids = []
        for item in self.selectedItems():
            row = item.row()
            contacto_id = self.item(row, 0).data(Qt.UserRole)
            if contacto_id and contacto_id not in ids:
                ids.append(contacto_id)
        return ids
    
    def obtener_fila_actual_id(self) -> int:
        """
        Obtiene el ID del contacto en la fila actual.
        
        Returns:
            ID del contacto o None
        """
        fila_actual = self.currentRow()
        if fila_actual >= 0:
            item = self.item(fila_actual, 0)
            if item:
                return item.data(Qt.UserRole)
        return None
    
    def on_doble_clic(self, item):
        """Maneja el doble clic en una fila"""
        contacto_id = item.data(Qt.UserRole)
        if contacto_id:
            self.doble_clic_en_fila.emit(contacto_id)
    
    def mostrar_menu_contextual(self, pos):
        """Muestra el menú contextual al hacer clic derecho"""
        item = self.itemAt(pos)
        
        if not item:
            return
        
        menu = QMenu(self)
        
        # Editar
        accion_editar = menu.addAction("Editar")
        accion_editar.triggered.connect(self.editar_seleccionado)
        
        # Eliminar
        accion_eliminar = menu.addAction("Eliminar")
        accion_eliminar.triggered.connect(self.eliminar_seleccionado)
        
        menu.addSeparator()
        
        # Ver Detalles
        accion_detalles = menu.addAction("Ver Detalles")
        accion_detalles.triggered.connect(self.ver_detalles)
        
        menu.addSeparator()
        
        # Copiar Email
        fila = item.row()
        email_item = None
        for col in range(self.columnCount()):
            header_text = self.horizontalHeaderItem(col).text().lower()
            if 'mail' in header_text or 'email' in header_text:
                email_item = self.item(fila, col)
                break
        
        if email_item and email_item.text().strip():
            accion_copiar_email = menu.addAction("Copiar Email")
            accion_copiar_email.triggered.connect(
                lambda: self.copiar_al_portapapeles(email_item.text())
            )
        
        # Copiar Celda
        if item.text().strip():
            accion_copiar_celda = menu.addAction("Copiar Celda")
            accion_copiar_celda.triggered.connect(
                lambda: self.copiar_al_portapapeles(item.text())
            )
        
        # Mostrar menú
        menu.exec_(self.viewport().mapToGlobal(pos))
    
    def editar_seleccionado(self):
        """Emite señal para editar el registro seleccionado"""
        contacto_id = self.obtener_fila_actual_id()
        if contacto_id:
            self.editar_solicitado.emit(contacto_id)
        else:
            QMessageBox.information(self, "Información", "Seleccione un registro para editar")
    
    def eliminar_seleccionado(self):
        """Emite señal para eliminar el registro seleccionado"""
        contacto_id = self.obtener_fila_actual_id()
        if contacto_id:
            self.eliminar_solicitado.emit(contacto_id)
        else:
            QMessageBox.information(self, "Información", "Seleccione un registro para eliminar")
    
    def ver_detalles(self):
        """Muestra los detalles del registro seleccionado"""
        fila = self.currentRow()
        if fila < 0:
            return
        
        contacto_id = self.item(fila, 0).data(Qt.UserRole)
        if not contacto_id:
            return
        
        # Buscar el registro completo
        registro = next((r for r in self.datos_mostrados if r.get('contacto_id') == contacto_id), None)
        
        if registro:
            from PyQt5.QtWidgets import QMessageBox
            
            texto = "DETALLES DEL CONTACTO\n"
            texto += "=" * 40 + "\n\n"
            
            for clave, valor in registro.items():
                if valor:
                    clave_display = clave.replace('_', ' ').title()
                    texto += f"{clave_display}: {valor}\n"
            
            msg = QMessageBox(self)
            msg.setWindowTitle("Detalles del Contacto")
            msg.setText(texto)
            msg.setStandardButtons(QMessageBox.Ok)
            msg.exec_()
    
    def copiar_al_portapapeles(self, texto: str):
        """Copia texto al portapapeles"""
        clipboard = QApplication.clipboard()
        clipboard.setText(texto)
        logger.debug(f"Texto copiado al portapapeles: {texto[:50]}...")
    
    def keyPressEvent(self, event):
        """Maneja eventos de teclado"""
        # Copiar con Ctrl+C
        if event.key() == Qt.Key_C and event.modifiers() == Qt.ControlModifier:
            item = self.currentItem()
            if item and item.text():
                self.copiar_al_portapapeles(item.text())
            return
        
        # Eliminar con Delete
        if event.key() == Qt.Key_Delete:
            self.eliminar_seleccionado()
            return
        
        # Enter para editar
        if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
            if event.modifiers() == Qt.NoModifier:
                self.editar_seleccionado()
                return
        
        super().keyPressEvent(event)
    
    def limpiar(self):
        """Limpia la tabla"""
        self.setRowCount(0)
        self.datos_mostrados = []
