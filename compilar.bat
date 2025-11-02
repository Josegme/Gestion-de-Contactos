@echo off
echo ========================================
echo   COMPILANDO GESTION DE CONTACTOS
echo ========================================
echo.

echo Verificando PyInstaller...
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo PyInstaller no esta instalado. Instalando...
    python -m pip install pyinstaller
    if errorlevel 1 (
        echo ERROR: No se pudo instalar PyInstaller
        pause
        exit /b 1
    )
    echo PyInstaller instalado correctamente.
    echo.
)

echo Limpiando compilaciones anteriores...
if exist build rmdir /s /q build 2>nul
if exist dist rmdir /s /q dist 2>nul
if exist GestionContactos.spec del GestionContactos.spec 2>nul

echo.
echo Compilando aplicacion...
echo (Esto puede tomar varios minutos, por favor espere...)
echo.

python -m PyInstaller build.spec

if errorlevel 1 (
    echo.
    echo ========================================
    echo   ERROR: La compilacion FALLO
    echo ========================================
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

echo.
echo Creando estructura de carpetas en dist...
mkdir dist\data 2>nul
mkdir dist\exports 2>nul
mkdir dist\backups 2>nul
mkdir dist\logs 2>nul

echo Copiando archivos adicionales...
if exist LEEME.txt copy LEEME.txt dist\ >nul 2>&1
if exist README.md copy README.md dist\ >nul 2>&1

echo.
echo ========================================
echo   COMPILACION COMPLETADA CON EXITO!
echo ========================================
echo.
echo El ejecutable se encuentra en: dist\GestionContactos.exe
echo.
dir dist\GestionContactos.exe | find "GestionContactos.exe"
echo.
echo Carpetas creadas en dist\:
echo   - data (aqui se guardara la base de datos)
echo   - exports
echo   - backups
echo   - logs
echo.
echo ========================================
pause

