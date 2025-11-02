"""Script para verificar que todo el proyecto esté completo según lo planificado"""
import os
from pathlib import Path

print("=" * 60)
print("VERIFICACIÓN COMPLETA DEL PROYECTO")
print("=" * 60)
print()

errores = []
advertencias = []

# Estructura de archivos requeridos
archivos_requeridos = {
    # Archivos principales
    'main.py': 'Punto de entrada principal',
    'config.py': 'Configuración del sistema',
    'requirements.txt': 'Dependencias Python',
    'build.spec': 'Configuración PyInstaller',
    'build.bat': 'Script compilación Windows',
    'LEEME.txt': 'Manual usuario final',
    'README.md': 'Documentación técnica',
    
    # Database
    'database/__init__.py': 'Init database',
    'database/connection.py': 'Conexión BD',
    'database/models.py': 'Modelos datos',
    'database/repository.py': 'CRUD completo',
    
    # Services
    'services/__init__.py': 'Init services',
    'services/export_service.py': 'Exportación',
    'services/search_service.py': 'Búsqueda',
    'services/backup_service.py': 'Backup',
    
    # Utils
    'utils/__init__.py': 'Init utils',
    'utils/validators.py': 'Validadores',
    'utils/helpers.py': 'Funciones auxiliares',
    
    # UI - Main
    'ui/__init__.py': 'Init UI',
    'ui/main_window.py': 'Ventana principal',
    
    # UI - Dialogs
    'ui/dialogs/__init__.py': 'Init dialogs',
    'ui/dialogs/empresa_dialog.py': 'Diálogo empresa',
    'ui/dialogs/contacto_dialog.py': 'Diálogo contacto',
    'ui/dialogs/rubro_dialog.py': 'Diálogo rubros',
    'ui/dialogs/columna_dialog.py': 'Diálogo columnas',
    'ui/dialogs/export_dialog.py': 'Diálogo exportación',
    
    # UI - Widgets
    'ui/widgets/__init__.py': 'Init widgets',
    'ui/widgets/tabla_empresas.py': 'Widget tabla',
    'ui/widgets/filtros_widget.py': 'Widget filtros',
}

# Verificar archivos
print("📁 Verificando estructura de archivos...")
archivos_faltantes = []
archivos_ok = []

for archivo, descripcion in archivos_requeridos.items():
    if os.path.exists(archivo):
        archivos_ok.append(archivo)
        print(f"  ✅ {archivo}")
    else:
        archivos_faltantes.append((archivo, descripcion))
        errores.append(f"Archivo faltante: {archivo} - {descripcion}")
        print(f"  ❌ {archivo} - FALTANTE")

print()

# Verificar base de datos
print("🗄️  Verificando base de datos...")
if os.path.exists('data/contactos.db'):
    print("  ✅ Base de datos existe: data/contactos.db")
    try:
        import sqlite3
        conn = sqlite3.connect('data/contactos.db')
        cursor = conn.cursor()
        
        # Verificar tablas
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tablas = [t[0] for t in cursor.fetchall()]
        tablas_requeridas = ['rubros', 'empresas', 'contactos', 'columnas_personalizadas', 'datos_personalizados']
        
        for tabla in tablas_requeridas:
            if tabla in tablas:
                print(f"  ✅ Tabla '{tabla}' existe")
            else:
                errores.append(f"Tabla faltante en BD: {tabla}")
                print(f"  ❌ Tabla '{tabla}' FALTANTE")
        
        # Verificar rubros
        cursor.execute("SELECT COUNT(*) FROM rubros")
        count = cursor.fetchone()[0]
        if count >= 12:
            print(f"  ✅ Rubros predefinidos cargados ({count})")
        else:
            advertencias.append(f"Solo hay {count} rubros, deberían ser 12")
            print(f"  ⚠️  Solo {count} rubros (esperado: 12)")
        
        conn.close()
    except Exception as e:
        errores.append(f"Error al verificar BD: {str(e)}")
        print(f"  ❌ Error al verificar BD: {str(e)}")
else:
    advertencias.append("Base de datos no existe (se creará en primera ejecución)")
    print("  ⚠️  Base de datos no existe (normal si no has ejecutado aún)")

print()

# Verificar dependencias
print("📦 Verificando dependencias críticas...")
dependencias = {
    'PyQt5': 'Interfaz gráfica',
    'openpyxl': 'Exportación Excel',
    'reportlab': 'Exportación PDF',
}

for mod, desc in dependencias.items():
    try:
        __import__(mod)
        print(f"  ✅ {mod} - {desc}")
    except ImportError:
        advertencias.append(f"Dependencia faltante: {mod}")
        print(f"  ⚠️  {mod} - NO INSTALADO ({desc})")

print()

# Verificar build.spec
print("🔨 Verificando archivos de compilación...")
if os.path.exists('build.spec'):
    print("  ✅ build.spec existe")
    # Leer y verificar contenido básico
    with open('build.spec', 'r', encoding='utf-8') as f:
        contenido = f.read()
        if 'main.py' in contenido and 'GestionContactos' in contenido:
            print("  ✅ build.spec parece estar configurado correctamente")
        else:
            advertencias.append("build.spec puede tener configuración incorrecta")
            print("  ⚠️  build.spec puede necesitar revisión")
else:
    errores.append("build.spec no existe")
    print("  ❌ build.spec FALTANTE")

print()

# Resumen
print("=" * 60)
print("RESUMEN")
print("=" * 60)
print(f"✅ Archivos correctos: {len(archivos_ok)}/{len(archivos_requeridos)}")
print(f"❌ Archivos faltantes: {len(archivos_faltantes)}")
print(f"⚠️  Advertencias: {len(advertencias)}")
print(f"🔴 Errores críticos: {len(errores)}")
print()

if errores:
    print("❌ ERRORES ENCONTRADOS:")
    for error in errores:
        print(f"  - {error}")
    print()

if advertencias:
    print("⚠️  ADVERTENCIAS:")
    for advertencia in advertencias:
        print(f"  - {advertencia}")
    print()

if not errores:
    print("✅ PROYECTO COMPLETO Y LISTO PARA COMPILAR")
    print()
    print("📝 PRÓXIMOS PASOS:")
    print("  1. Instalar PyInstaller: python -m pip install pyinstaller")
    print("  2. Compilar: python -m PyInstaller build.spec")
    print("  3. Probar: .\\dist\\GestionContactos.exe")
else:
    print("❌ HAY ERRORES QUE DEBEN CORREGIRSE ANTES DE COMPILAR")
    
print("=" * 60)

