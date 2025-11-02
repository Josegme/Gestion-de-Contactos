"""
Ventana principal de la aplicación.
Contiene barra de menú, barra de herramientas, panel de filtros y tabla principal.
"""

import logging
import os
from datetime import datetime
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QMenuBar, QMenu, QToolBar, QAction, QStatusBar,
                             QSplitter, QMessageBox, QFileDialog, QProgressDialog)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QKeySequence, QIcon

from database.repository import Repository
from services.search_service import SearchService
from services.export_service import ExportService
from services.backup_service import BackupService
from ui.widgets.filtros_widget import FiltrosWidget
from ui.widgets.tabla_empresas import TablaEmpresas
from ui.dialogs.empresa_dialog import EmpresaDialog
from ui.dialogs.contacto_dialog import ContactoDialog
from ui.dialogs.rubro_dialog import RubroDialog
from ui.dialogs.columna_dialog import ColumnaDialog
from ui.dialogs.export_dialog import ExportDialog

import config

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    """Ventana principal de la aplicación"""
    
    def __init__(self):
        super().__init__()
        self.repo = Repository()
        self.search_service = SearchService()
        self.export_service = ExportService()
        self.backup_service = BackupService()
        
        self.datos_completos = []  # Todos los datos sin filtrar
        self.datos_filtrados = []  # Datos después de aplicar filtros
        
        self.init_ui()
        self.cargar_datos()
    
    def init_ui(self):
        """Inicializa la interfaz de la ventana principal"""
        self.setWindowTitle(config.APP_NAME)
        self.setMinimumSize(1000, 600)
        
        # Crear barra de menú
        self.crear_menu()
        
        # Crear barra de herramientas
        self.crear_toolbar()
        
        # Crear widget central
        widget_central = QWidget()
        self.setCentralWidget(widget_central)
        
        layout_central = QHBoxLayout()
        
        # Panel de filtros (lateral izquierdo)
        self.filtros_widget = FiltrosWidget()
        self.filtros_widget.filtros_aplicados.connect(self.aplicar_filtros)
        self.filtros_widget.filtros_limpiados.connect(self.limpiar_filtros)
        self.filtros_widget.setMaximumWidth(300)
        layout_central.addWidget(self.filtros_widget)
        
        # Splitter para dividir filtros y tabla
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(self.filtros_widget)
        
        # Tabla principal (centro)
        self.tabla = TablaEmpresas()
        self.tabla.editar_solicitado.connect(self.editar_contacto_por_id)
        self.tabla.eliminar_solicitado.connect(self.eliminar_contacto_por_id)
        self.tabla.doble_clic_en_fila.connect(self.editar_contacto_por_id)
        splitter.addWidget(self.tabla)
        
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        
        layout_central.addWidget(splitter)
        widget_central.setLayout(layout_central)
        
        # Crear barra de estado
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.actualizar_estado()
        
        logger.info("Ventana principal inicializada")
    
    def crear_menu(self):
        """Crea la barra de menú completa"""
        menubar = self.menuBar()
        
        # Menú Archivo
        menu_archivo = menubar.addMenu("&Archivo")
        
        accion_nueva_empresa = QAction("&Nueva Empresa", self)
        accion_nueva_empresa.setShortcut(QKeySequence.New)
        accion_nueva_empresa.triggered.connect(self.nueva_empresa)
        menu_archivo.addAction(accion_nueva_empresa)
        
        accion_nuevo_contacto = QAction("Nuevo &Contacto", self)
        accion_nuevo_contacto.setShortcut("Ctrl+Shift+N")
        accion_nuevo_contacto.triggered.connect(self.nuevo_contacto)
        menu_archivo.addAction(accion_nuevo_contacto)
        
        menu_archivo.addSeparator()
        
        accion_backup = QAction("&Backup de Base de Datos", self)
        accion_backup.triggered.connect(self.hacer_backup)
        menu_archivo.addAction(accion_backup)
        
        accion_restaurar = QAction("&Restaurar Backup", self)
        accion_restaurar.triggered.connect(self.restaurar_backup)
        menu_archivo.addAction(accion_restaurar)
        
        menu_archivo.addSeparator()
        
        accion_salir = QAction("&Salir", self)
        accion_salir.setShortcut(QKeySequence.Quit)
        accion_salir.triggered.connect(self.close)
        menu_archivo.addAction(accion_salir)
        
        # Menú Editar
        menu_editar = menubar.addMenu("&Editar")
        
        accion_editar = QAction("&Editar Seleccionado", self)
        accion_editar.setShortcut(QKeySequence("Return"))
        accion_editar.triggered.connect(self.editar_seleccionado)
        menu_editar.addAction(accion_editar)
        
        accion_eliminar = QAction("&Eliminar Seleccionado", self)
        accion_eliminar.setShortcut(QKeySequence.Delete)
        accion_eliminar.triggered.connect(self.eliminar_seleccionado)
        menu_editar.addAction(accion_eliminar)
        
        menu_editar.addSeparator()
        
        accion_rubros = QAction("Gestionar &Rubros", self)
        accion_rubros.triggered.connect(self.gestionar_rubros)
        menu_editar.addAction(accion_rubros)
        
        accion_columnas = QAction("Gestionar &Columnas Personalizadas", self)
        accion_columnas.triggered.connect(self.gestionar_columnas)
        menu_editar.addAction(accion_columnas)
        
        # Menú Exportar
        menu_exportar = menubar.addMenu("&Exportar")
        
        accion_export_excel = QAction("Exportar a &Excel", self)
        accion_export_excel.setShortcut("Ctrl+E")
        accion_export_excel.triggered.connect(lambda: self.exportar("excel"))
        menu_exportar.addAction(accion_export_excel)
        
        accion_export_pdf = QAction("Exportar a &PDF", self)
        accion_export_pdf.setShortcut("Ctrl+P")
        accion_export_pdf.triggered.connect(lambda: self.exportar("pdf"))
        menu_exportar.addAction(accion_export_pdf)
        
        accion_export_seleccion = QAction("Exportar &Selección", self)
        accion_export_seleccion.triggered.connect(lambda: self.exportar("seleccion"))
        menu_exportar.addAction(accion_export_seleccion)
        
        # Menú Ver
        menu_ver = menubar.addMenu("&Ver")
        
        accion_refrescar = QAction("&Refrescar", self)
        accion_refrescar.setShortcut("F5")
        accion_refrescar.triggered.connect(self.refrescar_datos)
        menu_ver.addAction(accion_refrescar)
        
        accion_limpiar_filtros = QAction("&Limpiar Filtros", self)
        accion_limpiar_filtros.setShortcut("Ctrl+L")
        accion_limpiar_filtros.triggered.connect(self.limpiar_filtros)
        menu_ver.addAction(accion_limpiar_filtros)
        
        # Menú Herramientas
        menu_herramientas = menubar.addMenu("&Herramientas")
        
        accion_config = QAction("&Configuración", self)
        accion_config.triggered.connect(self.mostrar_configuracion)
        menu_herramientas.addAction(accion_config)
        
        accion_logs = QAction("Ver &Logs", self)
        accion_logs.triggered.connect(self.ver_logs)
        menu_herramientas.addAction(accion_logs)
        
        # Menú Ayuda
        menu_ayuda = menubar.addMenu("&Ayuda")
        
        accion_manual = QAction("&Manual de Usuario", self)
        accion_manual.triggered.connect(self.mostrar_manual)
        menu_ayuda.addAction(accion_manual)
        
        accion_acerca = QAction("&Acerca de", self)
        accion_acerca.triggered.connect(self.mostrar_acerca)
        menu_ayuda.addAction(accion_acerca)
    
    def crear_toolbar(self):
        """Crea la barra de herramientas con botones rápidos"""
        toolbar = QToolBar("Barra de herramientas")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        
        # Nueva Empresa
        accion = QAction("Nueva Empresa", self)
        accion.triggered.connect(self.nueva_empresa)
        toolbar.addAction(accion)
        
        # Nuevo Contacto
        accion = QAction("Nuevo Contacto", self)
        accion.triggered.connect(self.nuevo_contacto)
        toolbar.addAction(accion)
        
        toolbar.addSeparator()
        
        # Editar
        accion = QAction("Editar", self)
        accion.triggered.connect(self.editar_seleccionado)
        toolbar.addAction(accion)
        
        # Eliminar
        accion = QAction("Eliminar", self)
        accion.triggered.connect(self.eliminar_seleccionado)
        toolbar.addAction(accion)
        
        toolbar.addSeparator()
        
        # Exportar Excel
        accion = QAction("Exportar Excel", self)
        accion.triggered.connect(lambda: self.exportar("excel"))
        toolbar.addAction(accion)
        
        # Exportar PDF
        accion = QAction("Exportar PDF", self)
        accion.triggered.connect(lambda: self.exportar("pdf"))
        toolbar.addAction(accion)
        
        toolbar.addSeparator()
        
        # Backup
        accion = QAction("Backup", self)
        accion.triggered.connect(self.hacer_backup)
        toolbar.addAction(accion)
        
        # Refrescar
        accion = QAction("Refrescar", self)
        accion.triggered.connect(self.refrescar_datos)
        toolbar.addAction(accion)
    
    def cargar_datos(self):
        """Carga todos los datos desde la base de datos"""
        try:
            logger.info("Cargando datos desde la base de datos...")
            self.datos_completos = self.repo.obtener_contactos_con_datos_completos()
            self.datos_filtrados = self.datos_completos.copy()
            
            # Obtener columnas disponibles
            if self.datos_completos:
                columnas = self.export_service.obtener_columnas_disponibles(self.datos_completos)
                self.tabla.cargar_datos(self.datos_filtrados, columnas)
            
            self.actualizar_estado()
            logger.info(f"Datos cargados: {len(self.datos_completos)} registros")
            
        except Exception as e:
            logger.error(f"Error al cargar datos: {str(e)}")
            QMessageBox.critical(self, "Error", f"Error al cargar datos:\n{str(e)}")
    
    def aplicar_filtros(self, filtros: dict):
        """Aplica filtros a los datos"""
        try:
            self.datos_filtrados = self.search_service.aplicar_filtros(
                self.datos_completos, filtros
            )
            
            # Recargar tabla
            if self.datos_completos:
                columnas = self.export_service.obtener_columnas_disponibles(self.datos_completos)
                self.tabla.cargar_datos(self.datos_filtrados, columnas)
            
            self.actualizar_estado()
            self.filtros_widget.actualizar_resultados(
                len(self.datos_completos), len(self.datos_filtrados)
            )
            
        except Exception as e:
            logger.error(f"Error al aplicar filtros: {str(e)}")
            QMessageBox.critical(self, "Error", f"Error al aplicar filtros:\n{str(e)}")
    
    def limpiar_filtros(self):
        """Limpia todos los filtros"""
        self.datos_filtrados = self.datos_completos.copy()
        
        if self.datos_completos:
            columnas = self.export_service.obtener_columnas_disponibles(self.datos_completos)
            self.tabla.cargar_datos(self.datos_filtrados, columnas)
        
        self.actualizar_estado()
        self.filtros_widget.actualizar_resultados(
            len(self.datos_completos), len(self.datos_filtrados)
        )
    
    def actualizar_estado(self):
        """Actualiza la barra de estado"""
        total = len(self.datos_completos)
        filtrados = len(self.datos_filtrados)
        
        mensaje = f"Total: {total} | Filtrados: {filtrados}"
        
        # Información del registro seleccionado
        contacto_id = self.tabla.obtener_fila_actual_id()
        if contacto_id:
            registro = next((r for r in self.datos_filtrados if r.get('contacto_id') == contacto_id), None)
            if registro:
                empresa = registro.get('nombre_empresa', '')
                contacto = f"{registro.get('nombre', '')} {registro.get('apellido', '')}".strip()
                if contacto:
                    mensaje += f" | {empresa} - {contacto}"
                else:
                    mensaje += f" | {empresa}"
        
        self.status_bar.showMessage(mensaje)
    
    # ========== ACCIONES DE MENÚ ==========
    
    def nueva_empresa(self):
        """Abre diálogo para crear nueva empresa"""
        dialog = EmpresaDialog(self)
        dialog.empresa_guardada.connect(self.refrescar_datos)
        dialog.exec_()
    
    def nuevo_contacto(self):
        """Abre diálogo para crear nuevo contacto"""
        dialog = ContactoDialog(self)
        dialog.contacto_guardado.connect(self.refrescar_datos)
        dialog.exec_()
    
    def editar_seleccionado(self):
        """Edita el registro seleccionado"""
        contacto_id = self.tabla.obtener_fila_actual_id()
        if contacto_id:
            self.editar_contacto_por_id(contacto_id)
        else:
            QMessageBox.information(self, "Información", "Seleccione un registro para editar")
    
    def editar_contacto_por_id(self, contacto_id: int):
        """Edita un contacto por su ID"""
        dialog = ContactoDialog(self, contacto_id=contacto_id)
        dialog.contacto_guardado.connect(self.refrescar_datos)
        dialog.exec_()
    
    def eliminar_seleccionado(self):
        """Elimina el registro seleccionado"""
        contacto_id = self.tabla.obtener_fila_actual_id()
        if contacto_id:
            self.eliminar_contacto_por_id(contacto_id)
        else:
            QMessageBox.information(self, "Información", "Seleccione un registro para eliminar")
    
    def eliminar_contacto_por_id(self, contacto_id: int):
        """Elimina un contacto por su ID"""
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
                self.refrescar_datos()
            else:
                QMessageBox.warning(self, "Error", mensaje)
    
    def gestionar_rubros(self):
        """Abre diálogo de gestión de rubros"""
        dialog = RubroDialog(self)
        dialog.exec_()
        # Recargar datos para actualizar rubros en filtros
        self.filtros_widget.cargar_opciones()
    
    def gestionar_columnas(self):
        """Abre diálogo de gestión de columnas personalizadas"""
        dialog = ColumnaDialog(self)
        dialog.exec_()
        # Recargar datos para incluir nuevas columnas
        self.refrescar_datos()
    
    def exportar(self, modo: str = "todos"):
        """Exporta datos según el modo especificado"""
        try:
            # Determinar qué datos exportar
            if modo == "seleccion":
                ids_seleccionados = self.tabla.obtener_filas_seleccionadas()
                datos_a_exportar = [
                    r for r in self.datos_filtrados
                    if r.get('contacto_id') in ids_seleccionados
                ]
                tipo_registros = "seleccionados"
            else:
                datos_a_exportar = self.datos_filtrados
                tipo_registros = "filtrados"
            
            if not datos_a_exportar:
                QMessageBox.warning(self, "Advertencia", "No hay datos para exportar")
                return
            
            # Obtener columnas disponibles
            columnas_disponibles = self.export_service.obtener_columnas_disponibles(datos_a_exportar)
            
            # Abrir diálogo de exportación
            dialog = ExportDialog(
                self,
                total_registros=len(self.datos_completos),
                registros_filtrados=len(self.datos_filtrados),
                registros_seleccionados=len(ids_seleccionados) if modo == "seleccion" else 0,
                columnas_disponibles=columnas_disponibles
            )
            
            if dialog.exec_() == dialog.Accepted:
                resultado = dialog.obtener_resultado()
                
                # Determinar datos finales según selección en diálogo
                if resultado['tipo_registros'] == "seleccionados":
                    datos_finales = datos_a_exportar  # Ya filtrados arriba
                elif resultado['tipo_registros'] == "filtrados":
                    datos_finales = self.datos_filtrados
                else:
                    datos_finales = self.datos_completos
                
                # Solicitar ruta de archivo
                extension = ".xlsx" if resultado['formato'] == "excel" else ".pdf"
                nombre_sugerido = f"Contactos_{datetime.now().strftime('%Y%m%d_%H%M%S')}{extension}"
                ruta_default = os.path.join(config.EXPORTS_DIR, nombre_sugerido)
                
                ruta_archivo, _ = QFileDialog.getSaveFileName(
                    self,
                    "Guardar archivo de exportación",
                    ruta_default,
                    f"{extension.upper()} files (*{extension})"
                )
                
                if ruta_archivo:
                    # Exportar
                    if resultado['formato'] == "excel":
                        exito = self.export_service.export_to_excel(
                            datos_finales,
                            resultado['columnas'],
                            ruta_archivo
                        )
                    else:
                        exito = self.export_service.export_to_pdf(
                            datos_finales,
                            resultado['columnas'],
                            ruta_archivo,
                            resultado['opciones_pdf']
                        )
                    
                    if exito:
                        respuesta = QMessageBox.question(
                            self,
                            "Exportación Exitosa",
                            f"Archivo exportado exitosamente:\n{ruta_archivo}\n\n¿Desea abrir el archivo?",
                            QMessageBox.Yes | QMessageBox.No
                        )
                        if respuesta == QMessageBox.Yes:
                            os.startfile(ruta_archivo)
                    else:
                        QMessageBox.critical(self, "Error", "Error al exportar archivo")
        
        except Exception as e:
            logger.error(f"Error al exportar: {str(e)}")
            QMessageBox.critical(self, "Error", f"Error al exportar:\n{str(e)}")
    
    def hacer_backup(self):
        """Crea un backup de la base de datos"""
        try:
            exito, mensaje = self.backup_service.crear_backup()
            if exito:
                QMessageBox.information(self, "Backup Exitoso", f"Backup creado:\n{mensaje}")
            else:
                QMessageBox.warning(self, "Error", f"Error al crear backup:\n{mensaje}")
        except Exception as e:
            logger.error(f"Error al hacer backup: {str(e)}")
            QMessageBox.critical(self, "Error", f"Error al crear backup:\n{str(e)}")
    
    def restaurar_backup(self):
        """Restaura un backup"""
        try:
            backups = self.backup_service.listar_backups()
            
            if not backups:
                QMessageBox.information(self, "Información", "No hay backups disponibles")
                return
            
            # Mostrar lista de backups
            from PyQt5.QtWidgets import QInputDialog
            
            nombres_backups = [f"{b['nombre']} ({b['fecha']}) - {b['tamaño_formateado']}" 
                             for b in backups]
            
            seleccion, ok = QInputDialog.getItem(
                self,
                "Restaurar Backup",
                "Seleccione el backup a restaurar:",
                nombres_backups,
                0,
                False
            )
            
            if ok and seleccion:
                indice = nombres_backups.index(seleccion)
                ruta_backup = backups[indice]['ruta']
                
                respuesta = QMessageBox.warning(
                    self,
                    "Confirmar Restauración",
                    "¿Está seguro de que desea restaurar este backup?\n\n"
                    "Esto reemplazará la base de datos actual.",
                    QMessageBox.Yes | QMessageBox.No
                )
                
                if respuesta == QMessageBox.Yes:
                    exito, mensaje = self.backup_service.restaurar_backup(ruta_backup)
                    if exito:
                        QMessageBox.information(self, "Éxito", mensaje)
                        # Recargar datos
                        self.refrescar_datos()
                    else:
                        QMessageBox.critical(self, "Error", mensaje)
        
        except Exception as e:
            logger.error(f"Error al restaurar backup: {str(e)}")
            QMessageBox.critical(self, "Error", f"Error al restaurar backup:\n{str(e)}")
    
    def refrescar_datos(self):
        """Recarga los datos desde la base de datos"""
        self.cargar_datos()
        self.filtros_widget.cargar_opciones()
    
    def mostrar_configuracion(self):
        """Muestra diálogo de configuración (placeholder)"""
        QMessageBox.information(self, "Configuración", 
                              "La configuración estará disponible en una futura versión.")
    
    def ver_logs(self):
        """Abre el archivo de logs"""
        try:
            log_file = config.LOG_FILE
            if os.path.exists(log_file):
                os.startfile(log_file)
            else:
                QMessageBox.information(self, "Información", "No hay archivo de log disponible")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"No se pudo abrir el archivo de log:\n{str(e)}")
    
    def mostrar_manual(self):
        """Muestra el manual de usuario"""
        QMessageBox.information(self, "Manual de Usuario",
                              "Consulte el archivo LEEME.txt para el manual completo.")
    
    def mostrar_acerca(self):
        """Muestra información sobre la aplicación"""
        QMessageBox.about(
            self,
            "Acerca de",
            f"{config.APP_NAME}\n\n"
            f"Versión: {config.APP_VERSION}\n"
            f"Autor: {config.APP_AUTHOR}\n\n"
            f"{config.APP_DESCRIPTION}"
        )
    
    def closeEvent(self, event):
        """Maneja el cierre de la ventana"""
        respuesta = QMessageBox.question(
            self,
            "Confirmar Salida",
            "¿Está seguro de que desea salir?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if respuesta == QMessageBox.Yes:
            # Cerrar conexión a la base de datos
            from database.connection import DatabaseConnection
            db = DatabaseConnection()
            db.close()
            event.accept()
        else:
            event.ignore()
