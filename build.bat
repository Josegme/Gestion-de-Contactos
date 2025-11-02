@echo off
echo ========================================
echo   COMPILANDO GESTION DE CONTACTOS
echo ========================================
echo.

:: Activar entorno virtual si existe
if exist venv\Scripts\activate.bat (
    echo Activando entorno virtual...
    call venv\Scripts\activate.bat
)

:: Verificar que PyInstaller esté instalado
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo ERROR: PyInstaller no está instalado
    echo Instalando PyInstaller...
    pip install pyinstaller
)

echo.
echo Limpiando compilaciones anteriores...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist GestionContactos.spec del GestionContactos.spec

echo.
echo Compilando aplicación...
echo (Esto puede tomar varios minutos)
echo.

:: Compilar usando el archivo build.spec
pyinstaller build.spec

:: Verificar si la compilación fue exitosa
if not exist dist\GestionContactos.exe (
    echo.
    echo ========================================
    echo   ERROR: La compilación FALLÓ
    echo ========================================
    pause
    exit /b 1
)

echo.
echo Creando estructura de carpetas...
mkdir dist\exports 2>nul
mkdir dist\backups 2>nul
mkdir dist\logs 2>nul

:: Copiar archivos adicionales
echo Copiando archivos adicionales...
if exist LEEME.txt copy LEEME.txt dist\
if exist README.md copy README.md dist\

echo.
echo ========================================
echo   COMPILACIÓN COMPLETADA CON ÉXITO!
echo ========================================
echo.
echo El ejecutable se encuentra en: dist\GestionContactos.exe
echo Tamaño: 
dir dist\GestionContactos.exe | find "GestionContactos.exe"
echo.
echo Carpetas creadas:
echo   - dist\exports
echo   - dist\backups
echo   - dist\logs
echo.
echo ========================================

:: Preguntar si desea ejecutar el programa
set /p EJECUTAR="Desea ejecutar el programa? (S/N): "
if /i "%EJECUTAR%"=="S" (
    echo.
    echo Ejecutando GestionContactos.exe...
    start dist\GestionContactos.exe
)

pause

