# Instrucciones para Compilar a .exe

## 📋 PASO 1: Instalar PyInstaller

Ejecuta en PowerShell:

```powershell
python -m pip install pyinstaller
```

**Tiempo estimado:** 2-5 minutos (depende de tu conexión)

Espera a que termine completamente. Verás mensajes como:
```
Successfully installed pyinstaller-6.16.0 ...
```

## 📋 PASO 2: Verificar Instalación

```powershell
python -m PyInstaller --version
```

Debería mostrar: `6.16.0` (o similar)

## 📋 PASO 3: Compilar

Una vez instalado PyInstaller, ejecuta:

```powershell
python -m PyInstaller build.spec
```

**Tiempo estimado:** 5-15 minutos (depende de tu PC)

Durante la compilación verás muchos mensajes. Es normal, deja que termine.

## 📋 PASO 4: Verificar Resultado

Al terminar, deberías tener:

```
dist/
└── GestionContactos.exe  ← Tu ejecutable
```

## 📋 PASO 5: Crear Carpetas Necesarias

Ejecuta:

```powershell
mkdir dist\data
mkdir dist\exports  
mkdir dist\backups
mkdir dist\logs
```

## 📋 PASO 6: Copiar Archivos Adicionales (Opcional)

```powershell
copy LEEME.txt dist\
copy README.md dist\
```

## ✅ LISTO!

Ahora puedes ejecutar `dist\GestionContactos.exe`

---

## 🔧 Alternativa: Script Automático

Si prefieres hacerlo todo automático, ejecuta:

```powershell
.\compilar.bat
```

Este script hace todo automáticamente, pero **necesita que PyInstaller esté instalado primero**.

---

## ⚠️ NOTAS IMPORTANTES

1. **La primera compilación tarda más** (5-15 minutos)
2. **El ejecutable será grande** (80-120 MB) - es normal
3. **No necesitas Python instalado** para ejecutar el .exe
4. **La base de datos** se creará automáticamente cuando ejecutes el .exe

---

## 🐛 Si Hay Problemas

### Error: "No module named PyInstaller"
```powershell
python -m pip install pyinstaller --upgrade
```

### Error: "Failed to execute script"
- Verifica que todas las dependencias estén instaladas
- Revisa el archivo de log en `build/warn-GestionContactos.txt`

### El .exe es muy grande
- Es normal, incluye Python completo
- Puedes reducir el tamaño excluyendo módulos no usados en `build.spec`

---

## 📦 Distribución

Para distribuir el software:

1. Copia toda la carpeta `dist\` 
2. Comprímela en un ZIP
3. Comparte el ZIP

El usuario solo necesita:
- Extraer el ZIP
- Ejecutar `GestionContactos.exe`

**No necesita instalar nada más.**

