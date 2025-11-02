"""
Script de compilación completa - Gestión de Contactos
Ejecuta todo el proceso automáticamente sin pausas
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def print_header(text):
    """Imprime un encabezado"""
    print("=" * 60)
    print(f"  {text}")
    print("=" * 60)
    print()

def print_step(step, text):
    """Imprime un paso del proceso"""
    print(f"[{step}] {text}")

def check_pyinstaller():
    """Verifica e instala PyInstaller si es necesario"""
    print_step("1/5", "Verificando PyInstaller...")
    try:
        import PyInstaller
        print("       PyInstaller ya está instalado.")
        return True
    except ImportError:
        print("       Instalando PyInstaller (esto puede tardar 2-5 minutos)...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller", 
                          "--quiet", "--disable-pip-version-check"], 
                         check=True)
            print("       PyInstaller instalado correctamente.")
            return True
        except subprocess.CalledProcessError:
            print("       Intentando instalación sin modo quiet...")
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], 
                             check=True)
                print("       PyInstaller instalado correctamente.")
                return True
            except subprocess.CalledProcessError:
                print("       ERROR: No se pudo instalar PyInstaller")
                return False

def clean_build():
    """Limpia compilaciones anteriores"""
    print_step("2/5", "Limpiando compilaciones anteriores...")
    
    if os.path.exists("build"):
        shutil.rmtree("build")
        print("       Carpeta build eliminada.")
    
    if os.path.exists("dist"):
        shutil.rmtree("dist")
        print("       Carpeta dist eliminada.")
    
    if os.path.exists("GestionContactos.spec"):
        os.remove("GestionContactos.spec")
        print("       GestionContactos.spec antiguo eliminado.")

def compile_app():
    """Compila la aplicación"""
    print_step("3/5", "Compilando aplicación...")
    print("       (Esto puede tardar 5-15 minutos, por favor espere...)")
    print("       Por favor NO cancele este proceso...")
    print()
    
    try:
        subprocess.run([sys.executable, "-m", "PyInstaller", "build.spec", 
                       "--clean", "--noconfirm"], check=True)
        print("       Compilación completada exitosamente.")
        return True
    except subprocess.CalledProcessError:
        print()
        print("=" * 60)
        print("  ERROR: La compilación FALLÓ")
        print("=" * 60)
        print()
        print("Revisa los mensajes de error arriba.")
        return False

def create_structure():
    """Crea la estructura de carpetas"""
    print_step("4/5", "Creando estructura de carpetas...")
    
    folders = ["dist/data", "dist/exports", "dist/backups", "dist/logs"]
    for folder in folders:
        Path(folder).mkdir(parents=True, exist_ok=True)
    
    print("       Carpetas creadas: data, exports, backups, logs")

def copy_files():
    """Copia archivos adicionales"""
    print_step("5/5", "Copiando archivos adicionales...")
    
    files_to_copy = ["LEEME.txt", "README.md"]
    for file in files_to_copy:
        if os.path.exists(file):
            shutil.copy2(file, "dist/")
            print(f"       {file} copiado.")

def print_summary():
    """Imprime el resumen final"""
    print()
    print("=" * 60)
    print("  COMPILACIÓN COMPLETADA CON ÉXITO!")
    print("=" * 60)
    print()
    
    exe_path = Path("dist/GestionContactos.exe")
    if exe_path.exists():
        size_mb = exe_path.stat().st_size / (1024 * 1024)
        print(f"El ejecutable se encuentra en:")
        print(f"  {exe_path.absolute()}")
        print()
        print(f"Tamaño del ejecutable: {size_mb:.2f} MB")
        print()
    
    print("Estructura creada en dist\\:")
    print("  dist\\")
    print("  ├── GestionContactos.exe")
    print("  ├── data\\          (base de datos se creará aquí)")
    print("  ├── exports\\       (archivos exportados)")
    print("  ├── backups\\       (copias de seguridad)")
    print("  ├── logs\\          (archivos de log)")
    print("  ├── LEEME.txt      (manual usuario)")
    print("  └── README.md      (documentación técnica)")
    print()
    print("=" * 60)
    print("  LISTO PARA USAR!")
    print("=" * 60)
    print()
    print("Para probar el ejecutable:")
    print("  .\\dist\\GestionContactos.exe")
    print()
    print("Para distribuir, comprime toda la carpeta dist\\")
    print()

def main():
    """Función principal"""
    print_header("COMPILACIÓN COMPLETA - GESTIÓN CONTACTOS")
    
    # Paso 1: Verificar PyInstaller
    if not check_pyinstaller():
        print()
        print("ERROR: No se puede continuar sin PyInstaller")
        sys.exit(1)
    print()
    
    # Paso 2: Limpiar
    clean_build()
    print()
    
    # Paso 3: Compilar
    if not compile_app():
        sys.exit(1)
    print()
    
    # Verificar que se creó el ejecutable
    if not os.path.exists("dist/GestionContactos.exe"):
        print()
        print("=" * 60)
        print("  ERROR: El ejecutable no se generó")
        print("=" * 60)
        sys.exit(1)
    
    # Paso 4: Crear estructura
    create_structure()
    print()
    
    # Paso 5: Copiar archivos
    copy_files()
    print()
    
    # Resumen final
    print_summary()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
        print()
        print("Compilación cancelada por el usuario.")
        sys.exit(1)
    except Exception as e:
        print()
        print(f"ERROR INESPERADO: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

