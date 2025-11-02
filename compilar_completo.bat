@echo off
echo ========================================
echo   COMPILACION COMPLETA - GESTION CONTACTOS
echo ========================================
echo.

:: Verificar PyInstaller
echo [1/5] Verificando PyInstaller...
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo       Instalando PyInstaller (esto puede tardar 2-5 minutos)...
    python -m pip install pyinstaller --quiet --disable-pip-version-check
    if errorlevel 1 (
        echo       ERROR: No se pudo instalar PyInstaller
        echo       Intentando instalacion sin modo quiet...
        python -m pip install pyinstaller
        if errorlevel 1 (
            echo.
            echo ========================================
            echo   ERROR: Falla la instalacion de PyInstaller
            echo ========================================
            pause
            exit /b 1
        )
    )
    echo       PyInstaller instalado correctamente.
) else (
    echo       PyInstaller ya esta instalado.
)
echo.

:: Limpiar compilaciones anteriores
echo [2/5] Limpiando compilaciones anteriores...
if exist build (
    rmdir /s /q build 2>nul
    echo       Carpeta build eliminada.
)
if exist dist (
    rmdir /s /q dist 2>nul
    echo       Carpeta dist eliminada.
)
if exist GestionContactos.spec (
    del GestionContactos.spec 2>nul
    echo       GestionContactos.spec antiguo eliminado.
)
echo.

:: Compilar
echo [3/5] Compilando aplicacion...
echo       (Esto puede tardar 5-15 minutos, por favor espere...)
echo       Por favor NO cancele este proceso...
echo.
python -m PyInstaller build.spec --clean --noconfirm

if errorlevel 1 (
    echo.
    echo ========================================
    echo   ERROR: La compilacion FALLO
    echo ========================================
    echo.
    echo Revisa los mensajes de error arriba.
    pause
    exit /b 1
)

if not exist dist\GestionContactos.exe (
    echo.
    echo ========================================
    echo   ERROR: El ejecutable no se genero
    echo ========================================
    pause
    exit /b 1
)

echo       Compilacion completada exitosamente.
echo.

:: Crear estructura de carpetas
echo [4/5] Creando estructura de carpetas...
if not exist dist\data mkdir dist\data
if not exist dist\exports mkdir dist\exports
if not exist dist\backups mkdir dist\backups
if not exist dist\logs mkdir dist\logs
echo       Carpetas creadas: data, exports, backups, logs
echo.

:: Copiar archivos adicionales
echo [5/5] Copiando archivos adicionales...
if exist LEEME.txt (
    copy LEEME.txt dist\ >nul 2>&1
    echo       LEEME.txt copiado.
)
if exist README.md (
    copy README.md dist\ >nul 2>&1
    echo       README.md copiado.
)

echo.

:: Resumen final
echo ========================================
echo   COMPILACION COMPLETADA CON EXITO!
echo ========================================
echo.
echo El ejecutable se encuentra en:
echo   dist\GestionContactos.exe
echo.
echo Tamaño del ejecutable:
dir dist\GestionContactos.exe | find "GestionContactos.exe"
echo.
echo Estructura creada en dist\:
echo   dist\
echo   ├── GestionContactos.exe
echo   ├── data\          (base de datos se creara aqui)
echo   ├── exports\       (archivos exportados)
echo   ├── backups\       (copias de seguridad)
echo   ├── logs\          (archivos de log)
echo   ├── LEEME.txt      (manual usuario)
echo   └── README.md      (documentacion tecnica)
echo.
echo ========================================
echo   LISTO PARA USAR!
echo ========================================
echo.
echo Para probar el ejecutable:
echo   .\dist\GestionContactos.exe
echo.
echo Para distribuir, comprime toda la carpeta dist\
echo.

