# 📇 Gestión de Contactos Empresariales

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![PyQt5](https://img.shields.io/badge/PyQt5-5.15.9-green.svg)
![SQLite](https://img.shields.io/badge/SQLite-3-lightgrey.svg)
![License](https://img.shields.io/badge/License-Proprietary-red.svg)
![Version](https://img.shields.io/badge/Version-1.0.0-orange.svg)

**Sistema de escritorio profesional para gestión de contactos empresariales**

Desarrollado en Python con PyQt5 | Arquitectura MVC | Ejecutable Portable

[Características](#-características) • [Instalación](#-instalación) • [Uso](#-uso) • [Capturas](#-capturas) • [Documentación](#-documentación)

</div>

---

## 📋 Tabla de Contenidos

- [Características](#-características)
- [Tecnologías](#-tecnologías)
- [Requisitos](#-requisitos)
- [Instalación](#-instalación)
- [Uso](#-uso)
- [Capturas](#-capturas)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Compilación](#-compilación)
- [Arquitectura](#-arquitectura)
- [Roadmap](#-roadmap)
- [Contribuciones](#-contribuciones)
- [Autor](#-autor)

---

## 🚀 Características

### Funcionalidades Principales

✅ **Gestión Completa de Empresas y Contactos**
- CRUD completo para empresas y contactos
- Validación en tiempo real de datos
- Búsqueda instantánea con debounce

✅ **Sistema de Rubros Personalizable**
- 12 rubros predefinidos incluidos
- Crear, editar, activar/desactivar y eliminar rubros
- Validaciones de seguridad al eliminar

✅ **Búsqueda y Filtros Avanzados**
- Búsqueda en tiempo real en todos los campos
- Filtros por rubro y localidad
- Combinación de múltiples filtros
- Búsqueda sin distinción de acentos

✅ **Exportación Profesional**
- Exportación a Excel (.xlsx) con formato profesional
- Exportación a PDF (.pdf) con encabezados y numeración
- Selección de columnas personalizable
- Hipervínculos en Excel

✅ **Sistema de Backup Inteligente**
- Backups automáticos (mantiene últimos 10)
- Restauración con validación de integridad
- Compresión automática para archivos grandes

✅ **Columnas Personalizadas Dinámicas**
- Crear campos personalizados (Texto, Número, Fecha, URL)
- Activar/desactivar columnas sin perder datos
- Eliminación con advertencias de seguridad

✅ **Interfaz Moderna**
- Diseño intuitivo y responsive
- Menú contextual con acciones rápidas
- Atajos de teclado completos
- Validaciones visuales (✓/✗)

✅ **Ejecutable Portable**
- Compilado a .exe (no requiere Python)
- Funciona en cualquier Windows 7/8/10/11
- Rutas dinámicas que funcionan en cualquier ubicación

---

## 🛠️ Tecnologías

| Tecnología | Versión | Uso |
|------------|---------|-----|
| **Python** | 3.10+ | Lenguaje principal |
| **PyQt5** | 5.15.9 | Interfaz gráfica |
| **SQLite** | 3.x | Base de datos local |
| **openpyxl** | 3.1.2 | Exportación Excel |
| **reportlab** | 4.0.4 | Exportación PDF |
| **pandas** | 2.0.3 | Manipulación de datos |
| **PyInstaller** | 6.3.0 | Compilación a .exe |

---

## 📋 Requisitos

### Para Desarrollo (Código Fuente)
- Python 3.10 o superior
- pip (gestor de paquetes)
- Git (opcional, para clonar)

### Para Usuarios Finales (Ejecutable)
- Windows 7/8/10/11 (64 bits)
- 2 GB RAM mínimo
- 200 MB espacio en disco
- **NO requiere Python instalado**

---

## 🔧 Instalación

### Método 1: Desde Código Fuente

1. **Clonar el repositorio**
   ```bash
   git clone https://github.com/tu-usuario/GestorDeContactos.git
   cd GestorDeContactos
   ```
   
   **Nota:** Reemplaza `tu-usuario` con tu nombre de usuario de GitHub.

2. **Crear entorno virtual** (recomendado)
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # Linux/Mac
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ejecutar la aplicación**
   ```bash
   python main.py
   ```

### Método 2: Ejecutable Pre-compilado

1. Descargar el ejecutable desde [Releases](https://github.com/tu-usuario/GestorDeContactos/releases)
2. Extraer el archivo ZIP o ejecutar el autoextraíble (.exe)
3. Ejecutar `GestionContactos.exe`
4. ¡Listo! No requiere instalación

> **Nota:** Actualiza la URL de releases con tu repositorio real.

---

## 🎯 Uso

### Operaciones Básicas

#### Agregar Empresa
1. Menú `Archivo` → `Nueva Empresa` (o `Ctrl+N`)
2. Completar datos obligatorios: **Nombre** y **Rubro**
3. Guardar

#### Agregar Contacto
1. Menú `Archivo` → `Nuevo Contacto` (o `Ctrl+Shift+N`)
2. Seleccionar empresa
3. Completar datos del contacto
4. Guardar

#### Buscar y Filtrar
- **Búsqueda general**: Escribir en el campo superior (busca en todos los campos)
- **Filtros**: Panel lateral izquierdo
  - Filtrar por rubro (múltiples selección)
  - Filtrar por localidad
  - Los filtros se combinan con operador AND

#### Exportar Datos
1. Aplicar filtros si desea exportar solo algunos registros
2. Menú `Exportar` → `Exportar a Excel` (`Ctrl+E`) o `Exportar a PDF` (`Ctrl+P`)
3. Seleccionar columnas a incluir
4. Configurar opciones (para PDF: orientación, título, etc.)
5. Guardar archivo

#### Backup y Restore
- **Crear Backup**: Menú `Archivo` → `Backup de Base de Datos`
- **Restaurar**: Menú `Archivo` → `Restaurar Backup`
- Los backups se guardan en `backups/` automáticamente

### Atajos de Teclado

| Atajo | Acción |
|-------|--------|
| `Ctrl+N` | Nueva Empresa |
| `Ctrl+Shift+N` | Nuevo Contacto |
| `Ctrl+E` | Exportar a Excel |
| `Ctrl+P` | Exportar a PDF |
| `Ctrl+F` | Enfocar búsqueda |
| `Ctrl+L` | Limpiar filtros |
| `F5` | Refrescar datos |
| `Delete` | Eliminar seleccionado |
| `Enter` | Editar seleccionado |
| `Esc` | Cancelar/Cerrar |
| `Ctrl+C` | Copiar celda seleccionada |

---

## 📸 Capturas

> **Nota:** Agrega capturas de pantalla aquí. Crea una carpeta `screenshots/` y actualiza esta sección.

### Ventana Principal
![Ventana Principal](screenshots/main_window.png)
*Interfaz principal con tabla de contactos y panel de filtros*

### Diálogo de Contacto
![Diálogo Contacto](screenshots/contacto_dialog.png)
*Formulario completo con validación en tiempo real*

### Exportación Excel
![Exportación Excel](screenshots/export_excel.png)
*Archivo Excel generado con formato profesional*

### Panel de Filtros
![Filtros](screenshots/filtros.png)
*Sistema de búsqueda y filtros avanzados*

---

## 📁 Estructura del Proyecto

```
GestorDeContactos/
├── main.py                      # Punto de entrada
├── config.py                    # Configuración del sistema
├── requirements.txt             # Dependencias
├── build.spec                   # Configuración PyInstaller
├── README.md                    # Este archivo
│
├── database/                     # Capa de datos
│   ├── __init__.py
│   ├── connection.py           # Conexión SQLite (Singleton)
│   ├── models.py                # Modelos de datos
│   └── repository.py           # Operaciones CRUD
│
├── ui/                          # Interfaz gráfica
│   ├── __init__.py
│   ├── main_window.py          # Ventana principal
│   ├── dialogs/                # Diálogos modales
│   │   ├── empresa_dialog.py
│   │   ├── contacto_dialog.py
│   │   ├── rubro_dialog.py
│   │   ├── columna_dialog.py
│   │   └── export_dialog.py
│   └── widgets/                # Widgets personalizados
│       ├── tabla_empresas.py
│       └── filtros_widget.py
│
├── services/                    # Lógica de negocio
│   ├── __init__.py
│   ├── export_service.py       # Exportación Excel/PDF
│   ├── search_service.py        # Búsqueda y filtros
│   └── backup_service.py        # Sistema de backups
│
├── utils/                       # Utilidades
│   ├── __init__.py
│   ├── validators.py           # Validaciones
│   └── helpers.py              # Funciones auxiliares
│
├── data/                        # Base de datos (generada automáticamente)
│   └── contactos.db
│
├── exports/                     # Archivos exportados
├── backups/                     # Copias de seguridad
└── logs/                        # Logs de la aplicación
```

---

## 🗄️ Base de Datos

### Esquema

El sistema utiliza SQLite con las siguientes tablas:

- **rubros**: Categorías de empresas
- **empresas**: Información de empresas
- **contactos**: Datos de contactos asociados a empresas
- **columnas_personalizadas**: Definición de campos personalizados
- **datos_personalizados**: Valores de campos personalizados

### Rubros Predefinidos

Al iniciar por primera vez, se crean automáticamente:
- Agroindustria
- Comercio
- Construcción
- Inmobiliarias
- Forestal
- Industrias
- Transporte y Servicios
- Automotriz
- Turismo
- Tecnología
- Salud
- VARIOS (Ambiente y Sustentabilidad, Profesionales, Instituciones, Educación)

---

## 📊 Compilación

### Compilar a Ejecutable (.exe)

1. **Instalar PyInstaller**
   ```bash
   pip install pyinstaller
   ```

2. **Compilar** (opciones)
   ```bash
   # Opción 1: Script automático
   python compilar_completo.py

   # Opción 2: Manual
   pyinstaller build.spec --clean --noconfirm
   ```

3. **Resultado**
   - Ejecutable en: `dist/GestionContactos.exe`
   - Tamaño aproximado: 400-450 MB
   - Incluye Python completo y todas las dependencias

### Ver más detalles
📖 [Guía completa de compilación](COMPILAR.md)

---

## 🏗️ Arquitectura

### Patrón MVC (Modelo-Vista-Controlador)

- **Modelo**: `database/` - Gestión de datos y lógica de negocio
- **Vista**: `ui/` - Interfaz gráfica y diálogos
- **Controlador**: `services/` - Orquestación entre modelo y vista

### Principios de Diseño

- ✅ **Separación de responsabilidades**: Cada módulo tiene una función clara
- ✅ **Singleton**: Para la conexión a base de datos
- ✅ **Repository Pattern**: Abstracción de acceso a datos
- ✅ **Dependency Injection**: Configuración centralizada
- ✅ **Rutas dinámicas**: Funciona en modo script y .exe

### Configuración para .exe

El archivo `config.py` detecta automáticamente si está ejecutándose como:
- **Script Python**: `BASE_DIR = directorio del script`
- **Ejecutable compilado**: `BASE_DIR = directorio del .exe`

Esto permite que las rutas funcionen correctamente en ambos casos.

---

## 🐛 Solución de Problemas

### Error: "No se puede abrir la base de datos"
**Solución:**
- Verificar permisos de escritura en carpeta `data/`
- Eliminar `data/contactos.db` y reiniciar (se creará nuevo)

### Error: "No se puede exportar"
**Solución:**
- Cerrar archivos Excel/PDF si están abiertos
- Verificar permisos en carpeta `exports/`

### El programa no inicia
**Solución:**
- Ejecutar como administrador
- Verificar antivirus (puede bloquear el .exe)
- Revisar logs en `logs/`

### Más problemas
📖 [Guía de solución de problemas](INSTRUCCIONES_PRUEBA.md#-si-algo-no-funciona)

---

## 🔄 Roadmap

### Versión 1.1 (Próxima)
- [ ] Importación desde Excel
- [ ] Envío de emails masivos
- [ ] Recordatorios de cumpleaños
- [ ] Historial de cambios (auditoría)

### Versión 1.2
- [ ] Gráficos y estadísticas
- [ ] Dashboard con métricas
- [ ] Campos calculados
- [ ] Plantillas de documentos

### Versión 2.0 (Futuro)
- [ ] Sincronización en la nube
- [ ] Versión web
- [ ] App móvil
- [ ] Multi-usuario con permisos
- [ ] API REST

---

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crear branch (`git checkout -b feature/NuevaCaracteristica`)
3. Commit cambios (`git commit -m 'Agregar nueva característica'`)
4. Push al branch (`git push origin feature/NuevaCaracteristica`)
5. Abrir Pull Request

### Guías para Contribuir
- Seguir el estilo de código existente
- Agregar comentarios para código complejo
- Actualizar documentación si es necesario
- Probar cambios antes de hacer PR

---

## 📚 Documentación Adicional

- [Manual de Usuario](LEEME.txt) - Guía completa para usuarios finales
- [Instrucciones de Prueba](INSTRUCCIONES_PRUEBA.md) - Guía paso a paso para probar todas las funcionalidades
- [Guía de Compilación](COMPILAR.md) - Instrucciones detalladas para compilar

---

## 👤 Autor

**José Gustavo M. Escobar**

Desarrollador del software Gestión de Contactos Empresariales v1.0.0

- 📧 Email: josegmescobar@gmail.com
- 💼 LinkedIn: https://www.linkedin.com/in/joseescobardev/
- 🐙 GitHub: https://github.com/Josegme/

---

## 📄 Licencia

Este proyecto es de código propietario. Todos los derechos reservados.

© 2025 José Gustavo M. Escobar

---

## 🙏 Agradecimientos

- [PyQt5](https://www.riverbankcomputing.com/static/Docs/PyQt5/) - Framework de interfaz gráfica
- [SQLite](https://www.sqlite.org/) - Base de datos ligera
- [PyInstaller](https://pyinstaller.org/) - Herramienta de compilación
- [openpyxl](https://openpyxl.readthedocs.io/) - Librería para Excel
- [reportlab](https://www.reportlab.com/) - Generación de PDFs

---

<div align="center">

**⭐ Si te gustó este proyecto, considera darle una estrella en GitHub ⭐**

[⬆ Volver arriba](#-gestión-de-contactos-empresariales)

</div>
