@echo off
echo ========================================
echo PREPARAR PARA DISTRIBUCION
echo ========================================
echo.

cd dist

echo Limpiando archivos temporales...
if exist logs\*.log (
    echo Eliminando logs antiguos...
    del /Q logs\*.log
)

if exist backups\*.db (
    echo.
    echo ADVERTENCIA: Se encontraron backups en la carpeta.
    echo Si quieres distribuir sin backups, eliminalos manualmente.
    pause
)

if exist data\contactos.db (
    echo.
    echo ADVERTENCIA: Se encontro base de datos con datos.
    echo.
    set /p eliminar="¿Deseas eliminar la base de datos para distribuir vacia? (S/N): "
    if /i "%eliminar%"=="S" (
        del /Q data\contactos.db
        echo Base de datos eliminada.
    ) else (
        echo Base de datos conservada.
    )
)

echo.
echo ========================================
echo ESTRUCTURA FINAL PARA DISTRIBUCION:
echo ========================================
echo.
dir /B
echo.
echo ========================================
echo LISTO PARA COMPRIMIR
echo ========================================
echo.
echo Siguiente paso:
echo 1. Seleccionar todos los archivos y carpetas en esta ventana
echo 2. Clic derecho -^> "Añadir al archivo..." (WinRAR)
echo    O usar ZIP nativo de Windows
echo 3. Configurar compresion MAXIMA
echo.
pause

