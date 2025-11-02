@echo off
echo ========================================
echo   INSTALANDO DEPENDENCIAS
echo ========================================
echo.

echo Instalando PyQt5...
python -m pip install PyQt5==5.15.9

echo.
echo Instalando openpyxl...
python -m pip install openpyxl==3.1.2

echo.
echo Instalando reportlab...
python -m pip install reportlab==4.0.4

echo.
echo Instalando pandas...
python -m pip install pandas==2.0.3

echo.
echo Instalando python-dotenv...
python -m pip install python-dotenv==1.0.0

echo.
echo Instalando pyinstaller...
python -m pip install pyinstaller==6.3.0

echo.
echo ========================================
echo   INSTALACION COMPLETADA
echo ========================================
pause

