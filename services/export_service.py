"""
Servicio de exportación de datos.
Implementa exportación a Excel (.xlsx) y PDF (.pdf) con formato profesional.
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime

import config

logger = logging.getLogger(__name__)


class ExportService:
    """
    Servicio para exportación de datos a diferentes formatos.
    Proporciona exportación a Excel y PDF con formato profesional.
    """
    
    def __init__(self):
        """Inicializa el servicio de exportación"""
        self.exports_dir = config.EXPORTS_DIR
        self.excel_max_col_width = config.EXCEL_MAX_COL_WIDTH
        self.pdf_font_size_min = config.PDF_FONT_SIZE_MIN
        self.pdf_font_size_max = config.PDF_FONT_SIZE_MAX
    
    def export_to_excel(self, data: List[Dict[str, Any]], columns: List[str], 
                       filepath: str) -> bool:
        """
        Exporta datos a formato Excel con formato profesional.
        
        Args:
            data: Lista de diccionarios con los datos
            columns: Lista de columnas a incluir
            filepath: Ruta donde guardar el archivo
            
        Returns:
            True si se exportó correctamente, False en caso contrario
        """
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
            from openpyxl.utils import get_column_letter
            from openpyxl.worksheet.table import Table, TableStyleInfo
            
            # Crear libro de trabajo
            wb = Workbook()
            ws = wb.active
            ws.title = "Contactos Empresariales"
            
            # Estilos
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="808080", end_color="808080", fill_type="solid")
            header_alignment = Alignment(horizontal="center", vertical="center")
            border_style = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            
            # Escribir encabezados
            for col_idx, col_name in enumerate(columns, start=1):
                cell = ws.cell(row=1, column=col_idx, value=col_name)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
                cell.border = border_style
                
                # Ajustar ancho de columna
                col_letter = get_column_letter(col_idx)
                max_length = min(len(col_name), self.excel_max_col_width)
                ws.column_dimensions[col_letter].width = max_length + 2
            
            # Escribir datos
            for row_idx, row_data in enumerate(data, start=2):
                for col_idx, col_name in enumerate(columns, start=1):
                    valor = row_data.get(col_name, "")
                    
                    # Formatear según el tipo
                    if col_name == "mail" and valor:
                        # Email como hipervínculo mailto:
                        cell = ws.cell(row=row_idx, column=col_idx, value=valor)
                        cell.hyperlink = f"mailto:{valor}"
                        cell.style = "Hyperlink"
                    elif col_name == "web" and valor:
                        # URL como hipervínculo
                        cell = ws.cell(row=row_idx, column=col_idx, value=valor)
                        cell.hyperlink = valor
                        cell.style = "Hyperlink"
                    elif "fecha" in col_name.lower() and valor:
                        # Intentar formatear fechas
                        try:
                            from datetime import datetime as dt
                            if isinstance(valor, str):
                                # Intentar parsear
                                formatos = ["%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%d/%m/%Y"]
                                fecha_obj = None
                                for formato in formatos:
                                    try:
                                        fecha_obj = dt.strptime(valor, formato)
                                        break
                                    except ValueError:
                                        continue
                                if fecha_obj:
                                    cell = ws.cell(row=row_idx, column=col_idx, value=fecha_obj)
                                    cell.number_format = "DD/MM/YYYY"
                                else:
                                    cell = ws.cell(row=row_idx, column=col_idx, value=str(valor))
                            else:
                                cell = ws.cell(row=row_idx, column=col_idx, value=valor)
                        except Exception:
                            cell = ws.cell(row=row_idx, column=col_idx, value=str(valor))
                    else:
                        cell = ws.cell(row=row_idx, column=col_idx, value=valor if valor is not None else "")
                    
                    cell.border = border_style
                    cell.alignment = Alignment(vertical="top", wrap_text=True)
            
            # Ajustar ancho de columnas basado en contenido
            for col_idx in range(1, len(columns) + 1):
                col_letter = get_column_letter(col_idx)
                max_length = 0
                
                for row in ws.iter_rows(min_row=2, min_col=col_idx, max_col=col_idx, max_row=min(len(data) + 1, 100)):
                    # Limitar a 100 filas para no hacer muy lento
                    if row[0].value:
                        cell_length = len(str(row[0].value))
                        if cell_length > max_length:
                            max_length = cell_length
                
                max_length = min(max_length, self.excel_max_col_width)
                ws.column_dimensions[col_letter].width = max_length + 2
            
            # Aplicar filtros automáticos
            ws.auto_filter.ref = f"A1:{get_column_letter(len(columns))}{len(data) + 1}"
            
            # Congelar primera fila
            ws.freeze_panes = "A2"
            
            # Agregar pie de página con fecha
            ultima_fila = len(data) + 3
            ws.cell(row=ultima_fila, column=1, 
                   value=f"Generado el {datetime.now().strftime('%d/%m/%Y %H:%M')}")
            ws.cell(row=ultima_fila, column=1).font = Font(italic=True, size=10)
            
            # Guardar archivo
            wb.save(filepath)
            logger.info(f"Archivo Excel exportado exitosamente: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error al exportar a Excel: {str(e)}", exc_info=True)
            return False
    
    def export_to_pdf(self, data: List[Dict[str, Any]], columns: List[str], 
                     filepath: str, options: Dict[str, Any]) -> bool:
        """
        Exporta datos a formato PDF con diseño profesional.
        
        Args:
            data: Lista de diccionarios con los datos
            columns: Lista de columnas a incluir
            filepath: Ruta donde guardar el archivo
            options: Dict con orientación, título, incluir_fecha, incluir_pagina
            
        Returns:
            True si se exportó correctamente, False en caso contrario
        """
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import letter, A4, landscape
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            
            # Configurar orientación
            orientacion = options.get('orientacion', 'vertical')
            if orientacion == 'horizontal':
                pagesize = landscape(A4)
            else:
                pagesize = A4
            
            # Crear documento PDF
            doc = SimpleDocTemplate(
                filepath,
                pagesize=pagesize,
                rightMargin=0.5*inch,
                leftMargin=0.5*inch,
                topMargin=0.5*inch,
                bottomMargin=0.5*inch
            )
            
            # Contenedor para elementos del PDF
            elementos = []
            
            # Estilos
            styles = getSampleStyleSheet()
            titulo_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                textColor=colors.HexColor('#1976d2'),
                alignment=1,  # Centrado
                spaceAfter=12
            )
            
            # Título
            titulo = options.get('titulo', 'Contactos Empresariales')
            elementos.append(Paragraph(titulo, titulo_style))
            elementos.append(Spacer(1, 0.1*inch))
            
            # Fecha de generación (si está habilitado)
            if options.get('incluir_fecha', True):
                fecha_texto = f"Generado el {datetime.now().strftime('%d/%m/%Y %H:%M')}"
                fecha_style = ParagraphStyle(
                    'Fecha',
                    parent=styles['Normal'],
                    fontSize=10,
                    textColor=colors.grey,
                    alignment=1  # Centrado
                )
                elementos.append(Paragraph(fecha_texto, fecha_style))
                elementos.append(Spacer(1, 0.2*inch))
            
            # Preparar datos para la tabla
            tabla_datos = []
            
            # Encabezados
            encabezados = [col.replace('_', ' ').title() for col in columns]
            tabla_datos.append(encabezados)
            
            # Calcular tamaño de fuente según cantidad de columnas
            num_columnas = len(columns)
            if num_columnas > 10:
                font_size = self.pdf_font_size_min
            elif num_columnas > 7:
                font_size = 8
            else:
                font_size = self.pdf_font_size_max
            
            # Agregar filas de datos
            for row_data in data:
                fila = []
                for col in columns:
                    valor = row_data.get(col, "")
                    # Truncar valores muy largos
                    if valor and isinstance(valor, str):
                        if len(valor) > 50:
                            valor = valor[:47] + "..."
                    fila.append(str(valor) if valor is not None else "")
                tabla_datos.append(fila)
            
            # Crear tabla
            tabla = Table(tabla_datos, repeatRows=1)
            
            # Estilo de la tabla
            tabla_style = TableStyle([
                # Encabezados
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#808080')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), font_size),
                ('FONTSIZE', (0, 1), (-1, -1), font_size),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('TOPPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                # Bordes
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                # Filas alternadas
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
                # Alineación vertical
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ])
            
            tabla.setStyle(tabla_style)
            elementos.append(tabla)
            
            # Construir PDF
            def agregar_numero_pagina(canvas, doc):
                """Agrega número de página al pie de página"""
                if options.get('incluir_pagina', True):
                    canvas.saveState()
                    canvas.setFont('Helvetica', 9)
                    page_num = canvas.getPageNumber()
                    total_pages = doc.page
                    texto = f"Página {page_num}"
                    canvas.drawCentredString(
                        pagesize[0] / 2.0,
                        0.3 * inch,
                        texto
                    )
                    canvas.restoreState()
            
            doc.build(elementos, onFirstPage=agregar_numero_pagina, 
                     onLaterPages=agregar_numero_pagina)
            
            logger.info(f"Archivo PDF exportado exitosamente: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error al exportar a PDF: {str(e)}", exc_info=True)
            return False
    
    def obtener_columnas_disponibles(self, data: List[Dict[str, Any]]) -> List[str]:
        """
        Obtiene lista de todas las columnas disponibles en los datos.
        
        Args:
            data: Lista de diccionarios con datos
            
        Returns:
            Lista de nombres de columnas únicas
        """
        columnas = set()
        
        for registro in data:
            columnas.update(registro.keys())
        
        # Ordenar columnas (fijas primero, luego dinámicas)
        columnas_fijas = [
            'nombre_empresa', 'rubro_nombre', 'localidad',
            'nombre', 'apellido', 'cargo', 'mail', 'telefono',
            'redes_sociales', 'web'
        ]
        
        columnas_ordenadas = []
        for col_fija in columnas_fijas:
            if col_fija in columnas:
                columnas_ordenadas.append(col_fija)
                columnas.remove(col_fija)
        
        # Agregar el resto
        columnas_ordenadas.extend(sorted(columnas))
        
        return columnas_ordenadas
    
    def validar_datos_exportacion(self, data: List[Dict[str, Any]], 
                                  columns: List[str]) -> Tuple[bool, str]:
        """
        Valida que los datos y columnas sean válidos para exportación.
        
        Args:
            data: Lista de datos
            columns: Lista de columnas
            
        Returns:
            Tuple(éxito: bool, mensaje: str)
        """
        if not data:
            return False, "No hay datos para exportar"
        
        if not columns:
            return False, "Debe seleccionar al menos una columna"
        
        # Verificar que todas las columnas existan en los datos
        columnas_disponibles = set()
        for registro in data:
            columnas_disponibles.update(registro.keys())
        
        columnas_faltantes = [col for col in columns if col not in columnas_disponibles]
        if columnas_faltantes:
            return False, f"Las siguientes columnas no existen en los datos: {', '.join(columnas_faltantes)}"
        
        return True, "Datos válidos"
