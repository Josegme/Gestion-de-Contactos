# Script de instalación de dependencias para PowerShell

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  INSTALANDO DEPENDENCIAS" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Instalando PyQt5..." -ForegroundColor Yellow
python -m pip install PyQt5==5.15.9

Write-Host ""
Write-Host "Instalando openpyxl..." -ForegroundColor Yellow
python -m pip install openpyxl==3.1.2

Write-Host ""
Write-Host "Instalando reportlab..." -ForegroundColor Yellow
python -m pip install reportlab==4.0.4

Write-Host ""
Write-Host "Instalando pandas..." -ForegroundColor Yellow
python -m pip install pandas==2.0.3

Write-Host ""
Write-Host "Instalando python-dotenv..." -ForegroundColor Yellow
python -m pip install python-dotenv==1.0.0

Write-Host ""
Write-Host "Instalando pyinstaller..." -ForegroundColor Yellow
python -m pip install pyinstaller==6.3.0

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  INSTALACION COMPLETADA" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

Read-Host "Presione Enter para continuar"

