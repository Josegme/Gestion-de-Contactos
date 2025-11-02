# Script de compilación completa - Gestión de Contactos
# Ejecuta todo el proceso automáticamente sin pausas

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  COMPILACION COMPLETA - GESTION CONTACTOS" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# [1/5] Verificar PyInstaller
Write-Host "[1/5] Verificando PyInstaller..." -ForegroundColor Yellow
try {
    python -c "import PyInstaller" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "       Instalando PyInstaller (esto puede tardar 2-5 minutos)..." -ForegroundColor Yellow
        python -m pip install pyinstaller --quiet --disable-pip-version-check
        if ($LASTEXITCODE -ne 0) {
            Write-Host "       Intentando instalación sin modo quiet..." -ForegroundColor Yellow
            python -m pip install pyinstaller
        }
        Write-Host "       PyInstaller instalado correctamente." -ForegroundColor Green
    } else {
        Write-Host "       PyInstaller ya está instalado." -ForegroundColor Green
    }
} catch {
    Write-Host "       Error al verificar PyInstaller: $_" -ForegroundColor Red
    exit 1
}
Write-Host ""

# [2/5] Limpiar compilaciones anteriores
Write-Host "[2/5] Limpiando compilaciones anteriores..." -ForegroundColor Yellow
if (Test-Path "build") {
    Remove-Item -Recurse -Force "build" -ErrorAction SilentlyContinue
    Write-Host "       Carpeta build eliminada." -ForegroundColor Green
}
if (Test-Path "dist") {
    Remove-Item -Recurse -Force "dist" -ErrorAction SilentlyContinue
    Write-Host "       Carpeta dist eliminada." -ForegroundColor Green
}
if (Test-Path "GestionContactos.spec") {
    Remove-Item -Force "GestionContactos.spec" -ErrorAction SilentlyContinue
    Write-Host "       GestionContactos.spec antiguo eliminado." -ForegroundColor Green
}
Write-Host ""

# [3/5] Compilar
Write-Host "[3/5] Compilando aplicación..." -ForegroundColor Yellow
Write-Host "       (Esto puede tardar 5-15 minutos, por favor espere...)" -ForegroundColor Yellow
Write-Host "       Por favor NO cancele este proceso..." -ForegroundColor Yellow
Write-Host ""

python -m PyInstaller build.spec --clean --noconfirm

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "  ERROR: La compilación FALLÓ" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "Revisa los mensajes de error arriba." -ForegroundColor Red
    Read-Host "Presione Enter para continuar"
    exit 1
}

if (-not (Test-Path "dist\GestionContactos.exe")) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "  ERROR: El ejecutable no se generó" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Read-Host "Presione Enter para continuar"
    exit 1
}

Write-Host "       Compilación completada exitosamente." -ForegroundColor Green
Write-Host ""

# [4/5] Crear estructura de carpetas
Write-Host "[4/5] Creando estructura de carpetas..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path "dist\data" | Out-Null
New-Item -ItemType Directory -Force -Path "dist\exports" | Out-Null
New-Item -ItemType Directory -Force -Path "dist\backups" | Out-Null
New-Item -ItemType Directory -Force -Path "dist\logs" | Out-Null
Write-Host "       Carpetas creadas: data, exports, backups, logs" -ForegroundColor Green
Write-Host ""

# [5/5] Copiar archivos adicionales
Write-Host "[5/5] Copiando archivos adicionales..." -ForegroundColor Yellow
if (Test-Path "LEEME.txt") {
    Copy-Item "LEEME.txt" "dist\" -Force | Out-Null
    Write-Host "       LEEME.txt copiado." -ForegroundColor Green
}
if (Test-Path "README.md") {
    Copy-Item "README.md" "dist\" -Force | Out-Null
    Write-Host "       README.md copiado." -ForegroundColor Green
}
Write-Host ""

# Resumen final
Write-Host "========================================" -ForegroundColor Green
Write-Host "  COMPILACIÓN COMPLETADA CON ÉXITO!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

$exePath = "dist\GestionContactos.exe"
if (Test-Path $exePath) {
    $fileInfo = Get-Item $exePath
    $sizeMB = [math]::Round($fileInfo.Length / 1MB, 2)
    Write-Host "El ejecutable se encuentra en:" -ForegroundColor Cyan
    Write-Host "  $exePath" -ForegroundColor White
    Write-Host ""
    Write-Host "Tamaño del ejecutable: $sizeMB MB" -ForegroundColor Cyan
    Write-Host ""
}

Write-Host "Estructura creada en dist\:" -ForegroundColor Cyan
Write-Host "  dist\" -ForegroundColor White
Write-Host "  ├── GestionContactos.exe" -ForegroundColor White
Write-Host "  ├── data\          (base de datos se creará aquí)" -ForegroundColor White
Write-Host "  ├── exports\       (archivos exportados)" -ForegroundColor White
Write-Host "  ├── backups\       (copias de seguridad)" -ForegroundColor White
Write-Host "  ├── logs\          (archivos de log)" -ForegroundColor White
Write-Host "  ├── LEEME.txt      (manual usuario)" -ForegroundColor White
Write-Host "  └── README.md      (documentación técnica)" -ForegroundColor White
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  LISTO PARA USAR!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Para probar el ejecutable:" -ForegroundColor Cyan
Write-Host "  .\dist\GestionContactos.exe" -ForegroundColor White
Write-Host ""
Write-Host "Para distribuir, comprime toda la carpeta dist\" -ForegroundColor Cyan
Write-Host ""

