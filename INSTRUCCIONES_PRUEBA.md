# Instrucciones para Probar el Software - Paso a Paso

Esta guía te ayudará a probar todas las funcionalidades del software de Gestión de Contactos Empresariales.

## 📋 Pre-requisitos

1. **Python 3.10 o superior** instalado
2. **Todas las dependencias instaladas** (ver sección Instalación)
3. **Navegador de archivos** para verificar carpetas generadas

---

## 🚀 PASO 1: Preparación del Entorno

### 1.1. Verificar que estás en el directorio correcto

```bash
cd GestorDeContactos
```

### 1.2. Activar entorno virtual (si lo creaste)

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 1.3. Verificar instalación de dependencias

```bash
pip list | findstr PyQt5
# Deberías ver: PyQt5 5.15.9
```

Si falta algo, instalar:
```bash
pip install -r requirements.txt
```

---

## 🎬 PASO 2: Primera Ejecución

### 2.1. Ejecutar la aplicación

```bash
python main.py
```

### 2.2. Verificaciones iniciales

✅ **La aplicación debería:**
- Abrir una ventana con el título "Gestión de Contactos Empresariales"
- Mostrar una barra de menú en la parte superior
- Mostrar una barra de herramientas
- Mostrar un panel de filtros a la izquierda
- Mostrar una tabla vacía en el centro
- Mostrar una barra de estado en la parte inferior

✅ **Se deberían crear automáticamente estas carpetas:**
```
GestorDeContactos/
├── data/           ← Base de datos se crea aquí
├── exports/        ← Para archivos exportados
├── backups/        ← Para backups
└── logs/           ← Para archivos de log
```

✅ **Verificar que existe:**
- `data/contactos.db` (base de datos creada)
- `logs/app_YYYYMMDD.log` (archivo de log)

---

## 📝 PASO 3: Probar Gestión de Rubros

### 3.1. Abrir gestión de rubros

1. Click en menú **Editar** → **Gestionar Rubros**
2. Se abre una ventana con una tabla

### 3.2. Verificar rubros predefinidos

✅ Deberías ver estos rubros creados automáticamente:
- Agroindustria
- Comercio
- Construcción
- Inmobiliarias
- Forestal
- Industrias
- Transporte y Servicios
- Automotriz
- Turismo
- Tecnología
- Salud
- VARIOS (Ambiente y Sustentabilidad, Profesionales, Instituciones, Educación)

### 3.3. Crear un nuevo rubro

1. Click en botón **"Nuevo Rubro"**
2. Escribir: `"Gastronomía"`
3. Click en **OK**
4. ✅ Verificar que aparece en la lista

### 3.4. Editar un rubro

1. Seleccionar un rubro de la lista
2. Click en **"Editar"**
3. Cambiar el nombre
4. ✅ Verificar que se actualizó

### 3.5. Desactivar un rubro

1. Seleccionar un rubro
2. Click en **"Activar/Desactivar"**
3. ✅ Verificar que cambia a "Inactivo" (texto en gris)

### 3.6. Probar eliminación de rubro (NUEVO)

**IMPORTANTE:** Esta funcionalidad requiere que el rubro esté desactivado y no tenga empresas asociadas.

1. Crear un rubro de prueba: `"Rubro Prueba"`
2. Desactivarlo usando "Activar/Desactivar"
3. Seleccionar el rubro desactivado
4. Click en botón **"Eliminar"** (botón rojo)
5. ✅ Debería aparecer confirmación preguntando si está seguro
6. Click en **"Yes"** para confirmar
7. ✅ Verificar que el rubro desaparece de la lista

**Probar validaciones de seguridad:**

1. **Intentar eliminar rubro activo:**
   - Seleccionar un rubro ACTIVO
   - Click en "Eliminar"
   - ✅ Debería mostrar: "Debe desactivarlo primero" y ofrecer desactivarlo

2. **Intentar eliminar rubro con empresas:**
   - Crear una empresa asociada a un rubro
   - Intentar eliminar ese rubro (aunque esté desactivado)
   - ✅ Debería bloquear: "No se puede eliminar porque tiene X empresa(s) asociada(s)"

### 3.7. Cerrar el diálogo

1. Click en **"Close"**

---

## 🏢 PASO 4: Probar Gestión de Empresas

### 4.1. Crear primera empresa

1. Menú **Archivo** → **Nueva Empresa** (o `Ctrl+N`)
2. Se abre el diálogo de empresa

**Completar formulario:**
- **Nombre Empresa**: `"Tech Solutions S.A."`
- **Rubro**: Seleccionar `"Tecnología"`
- **Localidad**: `"Buenos Aires"`
- **Sitio Web**: `"https://techsolutions.com"` (sin https:// también funciona)

3. Click en **"Save"**
4. ✅ Verificar mensaje de éxito

### 4.2. Crear más empresas

Crear al menos 3 empresas más con diferentes rubros:

1. **Empresa 2:**
   - Nombre: `"Constructora XYZ"`
   - Rubro: `"Construcción"`
   - Localidad: `"Córdoba"`

2. **Empresa 3:**
   - Nombre: `"Hotel Plaza"`
   - Rubro: `"Turismo"`
   - Localidad: `"Mendoza"`

3. **Empresa 4:**
   - Nombre: `"Farmacia Central"`
   - Rubro: `"Salud"`
   - Localidad: `"Rosario"`

### 4.3. Editar una empresa

1. Crear una empresa primero
2. Cerrar el diálogo
3. Buscar la empresa en la tabla principal (si tiene contactos)
4. O crear un contacto primero (ver siguiente paso)
5. Luego editar desde el diálogo de empresa

---

## 👤 PASO 5: Probar Gestión de Contactos

### 5.1. Crear primer contacto

1. Menú **Archivo** → **Nuevo Contacto** (o `Ctrl+Shift+N`)
2. Se abre el diálogo de contacto

**Completar formulario:**
- **Empresa**: Buscar y seleccionar `"Tech Solutions S.A."`
- **Nombre**: `"Juan"`
- **Apellido**: `"Pérez"`
- **Cargo**: `"Gerente General"`
- **Email**: `"juan.perez@techsolutions.com"`
  - ✅ Verificar que aparece ✓ (verde) si el email es válido
  - ✅ Probar con email inválido: `"email-invalido"` → debería aparecer ✗ (rojo)
- **Teléfono**: `"+54 11 1234-5678"`
- **Redes Sociales**: 
  ```
  LinkedIn: linkedin.com/in/juanperez
  Twitter: @juanperez
  ```

3. Click en **"Save"**
4. ✅ Verificar mensaje de éxito

### 5.2. Crear más contactos

Crear contactos para diferentes empresas:

1. **Contacto para Constructora XYZ:**
   - Nombre: `"María"`
   - Apellido: `"González"`
   - Cargo: `"Directora"`
   - Email: `"maria.gonzalez@constructora.com"`

2. **Contacto para Hotel Plaza:**
   - Nombre: `"Carlos"`
   - Apellido: `"Rodríguez"`
   - Cargo: `"Recepcionista"`
   - Email: `"carlos.rodriguez@hotelplaza.com"`

### 5.3. Verificar datos en la tabla principal

✅ **La tabla principal debería mostrar:**
- Todas las empresas con sus contactos
- Columnas: Empresa, Rubro, Localidad, Nombre, Apellido, Cargo, Mail, Teléfono, etc.
- Filas con colores alternados

### 5.4. Probar edición de contacto

1. **Doble click** en una fila de la tabla
   - ✅ Se abre el diálogo de edición con los datos cargados

2. Modificar algún campo (ej: cambiar el cargo)
3. Guardar
4. ✅ Verificar que se actualizó en la tabla

### 5.5. Probar menú contextual

1. **Click derecho** en una fila
2. ✅ Deberías ver opciones:
   - Editar
   - Eliminar
   - Ver Detalles
   - Copiar Email (si tiene email)
   - Copiar Celda

3. Probar **"Ver Detalles"**
   - ✅ Debería mostrar una ventana con toda la información

4. Probar **"Copiar Email"**
   - ✅ Abrir un editor de texto y pegar (Ctrl+V)
   - ✅ Debería aparecer el email

### 5.6. Probar eliminación

1. Click derecho en un contacto
2. Seleccionar **"Eliminar"**
3. ✅ Confirmar eliminación
4. ✅ Verificar que desaparece de la tabla

---

## 🔍 PASO 6: Probar Búsqueda y Filtros

### 6.1. Búsqueda general

1. En el panel de filtros (izquierda), escribir en el campo **"Búsqueda General"**
2. Probar buscar: `"Juan"`
   - ✅ Debería filtrar y mostrar solo contactos que contengan "Juan"

3. Probar buscar: `"Tech"`
   - ✅ Debería mostrar empresas/contactos relacionados con "Tech Solutions"

4. Probar buscar: `"gerente"` (en minúsculas)
   - ✅ Debería encontrar aunque esté en mayúsculas en la BD

### 6.2. Filtro por rubro

1. En el panel de filtros, sección **"Filtro por Rubro"**
2. Marcar checkbox de `"Tecnología"`
3. Click en **"Aplicar Filtros"**
   - ✅ Debería mostrar solo contactos de empresas del rubro Tecnología

4. Marcar también `"Construcción"`
5. Click en **"Aplicar Filtros"**
   - ✅ Debería mostrar contactos de ambos rubros (OR)

### 6.3. Filtro por localidad

1. En **"Filtro por Localidad"**, seleccionar `"Buenos Aires"`
2. Click en **"Aplicar Filtros"**
   - ✅ Debería mostrar solo contactos de Buenos Aires

3. Combinar con filtro de rubro
   - Marcar rubro `"Tecnología"`
   - Seleccionar localidad `"Buenos Aires"`
   - Click en **"Aplicar Filtros"**
   - ✅ Debería mostrar solo contactos de Tecnología EN Buenos Aires (AND)

### 6.4. Limpiar filtros

1. Click en **"Limpiar"**
2. ✅ Todos los filtros se deberían limpiar
3. ✅ La tabla debería mostrar todos los registros nuevamente

### 6.5. Verificar indicador de resultados

✅ En el panel de filtros, debería aparecer:
- "Mostrando X de Y registros" cuando hay filtros activos
- "Mostrando todos los registros (X)" cuando no hay filtros

---

## 📊 PASO 7: Probar Columnas Personalizadas

### 7.1. Crear columna personalizada

1. Menú **Editar** → **Gestionar Columnas Personalizadas**
2. Click en **"Nueva Columna"**
3. Completar:
   - **Nombre**: `"LinkedIn"`
   - **Tipo**: `"URL"`
4. Click en **"Crear"**
5. ✅ Verificar que aparece en la lista

### 7.2. Crear más columnas

Crear:
- `"Cumpleaños"` - Tipo: `"Fecha"`
- `"Notas"` - Tipo: `"Texto"`

### 7.3. Usar columnas personalizadas

1. Cerrar el diálogo de columnas
2. Crear o editar un contacto
3. ✅ Deberías ver la sección **"Campos Personalizados"** con:
   - LinkedIn (URL)
   - Cumpleaños (Fecha)
   - Notas (Texto)

4. Completar los campos:
   - LinkedIn: `"https://linkedin.com/in/juanperez"`
   - Cumpleaños: `"15/05/1985"`
   - Notas: `"Cliente VIP"`
5. Guardar

### 7.4. Verificar en la tabla

1. ✅ Las columnas personalizadas deberían aparecer en la tabla principal
2. ✅ Los datos deberían mostrarse correctamente

### 7.5. Editar columna personalizada

1. Volver a Menú **Editar** → **Gestionar Columnas Personalizadas**
2. Seleccionar una columna (ej: "LinkedIn")
3. Click en **"Editar"**
4. Cambiar el nombre a `"LinkedIn Profile"` (o cualquier otro)
5. ✅ Verificar que se actualizó el nombre

### 7.6. Activar/Desactivar columna (NUEVO)

1. Seleccionar una columna personalizada
2. Click en **"Activar/Desactivar"**
3. ✅ Verificar que cambia el estado (Activa/Inactiva)
4. Si se desactiva, verificar que no aparece en el formulario de contactos

### 7.7. Probar eliminación de columna (NUEVO)

**IMPORTANTE:** Al eliminar una columna, se PERDERÁN TODOS los datos de esa columna en todos los contactos.

**Escenario 1: Eliminar columna sin datos**

1. Crear una columna nueva: `"Columna Prueba"` (tipo Texto)
2. NO agregar datos en ningún contacto
3. Seleccionar "Columna Prueba"
4. Click en botón **"Eliminar"** (botón rojo)
5. ✅ Debería mostrar confirmación simple
6. Click en **"Yes"** para confirmar
7. ✅ Verificar que la columna desaparece de la lista

**Escenario 2: Eliminar columna con datos (advertencia)**

1. Seleccionar la columna `"LinkedIn"` (que ya tiene datos)
2. Click en **"Eliminar"**
3. ✅ Debería mostrar advertencia:
   - "La columna 'LinkedIn' tiene X dato(s) asociado(s)"
   - "Al eliminar esta columna, se PERDERÁN TODOS estos datos"
   - "Esta acción NO se puede deshacer"
4. Si hace click en **"Yes"**:
   - ✅ La columna se elimina
   - ✅ Todos los datos de esa columna se pierden
   - ✅ Debería mostrar mensaje informando cuántos datos se eliminaron
5. Verificar que al editar el contacto, ya no aparece el campo LinkedIn

---

## 💾 PASO 8: Probar Exportación

### 8.1. Exportar a Excel

1. Tener al menos 3-4 contactos en la tabla
2. Menú **Exportar** → **Exportar a Excel** (o `Ctrl+E`)
3. Se abre el diálogo de exportación

**Configurar:**
- Formato: ○ Excel (.xlsx)
- Registros: ○ Solo registros filtrados
- Columnas: Seleccionar algunas columnas (no todas)
  - Marcar: Empresa, Rubro, Nombre, Apellido, Mail
  - Desmarcar: Redes Sociales, Web (para probar selección)

4. Click en **OK**
5. Se abre el diálogo "Guardar como"
6. Guardar en: `exports/Contactos_Prueba.xlsx`
7. ✅ Verificar mensaje de éxito
8. ✅ Abrir el archivo Excel
   - ✅ Debería tener encabezados con formato
   - ✅ Debería tener los datos seleccionados
   - ✅ Emails deberían ser hipervínculos clickeables
   - ✅ Debería tener filtros automáticos

### 8.2. Exportar a PDF

1. Menú **Exportar** → **Exportar a PDF** (o `Ctrl+P`)
2. Configurar:
   - Formato: ○ PDF (.pdf)
   - Registros: ○ Todos los registros
   - Columnas: Seleccionar todas
   - Orientación: ○ Horizontal
   - Título: `"Mis Contactos Empresariales"`
   - ☑ Incluir fecha de generación
   - ☑ Incluir número de página

3. Click en **OK**
4. Guardar como: `exports/Contactos_Prueba.pdf`
5. ✅ Abrir el PDF
   - ✅ Debería tener encabezado con título
   - ✅ Debería tener fecha de generación
   - ✅ Debería tener números de página
   - ✅ Debería estar en formato horizontal
   - ✅ Tabla con formato profesional

### 8.3. Exportar selección

1. Seleccionar **2-3 filas** en la tabla (Ctrl+Click para múltiple)
2. Menú **Exportar** → **Exportar Selección**
3. Configurar formato Excel
4. ✅ Verificar que solo exporta los registros seleccionados

---

## 🔄 PASO 9: Probar Backup y Restore

### 9.1. Crear backup manual

1. Asegurarse de tener al menos algunos datos en la BD
2. Menú **Archivo** → **Backup de Base de Datos**
3. ✅ Debería aparecer mensaje: "Backup creado: backups/backup_YYYYMMDD_HHMMSS.db"
4. ✅ Verificar que existe el archivo en carpeta `backups/`

### 9.2. Verificar backup automático

1. Crear más backups (2-3 más)
2. ✅ Verificar que solo se mantienen los últimos 10
3. ✅ Los más antiguos se eliminan automáticamente

### 9.3. Probar restore

⚠️ **PRECAUCIÓN**: Este paso modificará tus datos. Si solo estás probando, puedes hacerlo.

1. **Crear un backup primero** (muy importante)
2. Agregar un contacto nuevo (para tener diferencia)
3. Menú **Archivo** → **Restaurar Backup**
4. Seleccionar un backup anterior
5. ✅ Confirmar restauración
6. ✅ Debería aparecer mensaje de éxito
7. ✅ Verificar que los datos se restauraron
8. ✅ El contacto nuevo debería haber desaparecido

---

## ⌨️ PASO 10: Probar Atajos de Teclado

### 10.1. Atajos de menú

| Atajo | Probar |
|-------|----------|
| `Ctrl+N` | Debería abrir diálogo de Nueva Empresa |
| `Ctrl+Shift+N` | Debería abrir diálogo de Nuevo Contacto |
| `Ctrl+E` | Debería abrir exportación a Excel |
| `Ctrl+P` | Debería abrir exportación a PDF |
| `F5` | Debería refrescar los datos |
| `Ctrl+L` | Debería limpiar filtros |
| `Ctrl+Q` o `Alt+F4` | Debería cerrar la aplicación (con confirmación) |

### 10.2. Atajos en la tabla

1. Seleccionar una fila en la tabla
2. **Enter**: Debería abrir edición
3. **Delete**: Debería preguntar por eliminación
4. Seleccionar una celda
5. **Ctrl+C**: Debería copiar el contenido al portapapeles
   - ✅ Verificar pegando en un editor de texto

---

## 🧪 PASO 11: Probar Validaciones

### 11.1. Validación de email

1. Crear/editar contacto
2. En campo Email, escribir:
   - ✅ `"email@valido.com"` → Debería mostrar ✓ (verde)
   - ✅ `"email-invalido"` → Debería mostrar ✗ (rojo)
   - ✅ Campo vacío → Sin indicador (email es opcional)

### 11.2. Validación de teléfono

1. En campo Teléfono, escribir:
   - ✅ `"+54 11 1234-5678"` → Debería aceptar
   - ✅ `"0376-4123456"` → Debería aceptar
   - ✅ `"123"` → Debería rechazar (muy corto)

### 11.3. Validación de campos obligatorios

1. Crear nueva empresa sin completar:
   - ❌ Sin nombre → Debería mostrar error
   - ❌ Sin rubro → Debería mostrar error

2. Crear nuevo contacto sin completar:
   - ❌ Sin empresa → Debería mostrar error
   - ✅ Sin nombre Y sin apellido → Debería mostrar error
   - ✅ Con solo nombre → Debería aceptar

---

## 🔍 PASO 12: Probar Funcionalidades Avanzadas

### 12.1. Ordenamiento en tabla

1. Click en encabezado de columna "Empresa"
   - ✅ Debería ordenar ascendente
2. Click nuevamente
   - ✅ Debería ordenar descendente
3. Probar con otras columnas

### 12.2. Selección múltiple

1. **Ctrl+Click** en varias filas
   - ✅ Debería seleccionar múltiples filas
2. **Shift+Click** desde una fila a otra
   - ✅ Debería seleccionar rango
3. Exportar selección
   - ✅ Solo debería exportar las seleccionadas

### 12.3. Búsqueda con caracteres especiales

1. Buscar: `"S.A."` (con punto)
   - ✅ Debería encontrar "Tech Solutions S.A."
2. Buscar: `"córdoba"` (sin tilde)
   - ✅ Debería encontrar "Córdoba" (búsqueda sin acentos)

### 12.4. Redimensionar columnas

1. Arrastrar borde de una columna
   - ✅ Debería cambiar el ancho

---

## ✅ PASO 13: Verificación Final

### Checklist de funcionalidades

- [ ] ✅ Aplicación inicia correctamente
- [ ] ✅ Base de datos se crea automáticamente
- [ ] ✅ Rubros predefinidos se cargan
- [ ] ✅ Se pueden crear empresas
- [ ] ✅ Se pueden crear contactos
- [ ] ✅ Se pueden editar empresas y contactos
- [ ] ✅ Se pueden eliminar contactos
- [ ] ✅ Búsqueda funciona
- [ ] ✅ Filtros funcionan
- [ ] ✅ Columnas personalizadas se crean y usan
- [ ] ✅ Exportación a Excel funciona
- [ ] ✅ Exportación a PDF funciona
- [ ] ✅ Backup funciona
- [ ] ✅ Restore funciona
- [ ] ✅ Atajos de teclado funcionan
- [ ] ✅ Validaciones funcionan
- [ ] ✅ Menú contextual funciona
- [ ] ✅ Logs se generan correctamente

---

## 🐛 Si algo no funciona

1. **Revisar archivo de log:**
   ```
   logs/app_YYYYMMDD.log
   ```
   Buscar errores (ERROR, EXCEPTION)

2. **Verificar dependencias:**
   ```bash
   pip list
   ```

3. **Verificar estructura de carpetas:**
   - Deben existir: `data/`, `exports/`, `backups/`, `logs/`

4. **Reiniciar la aplicación**

5. **Si el problema persiste:**
   - Verificar versión de Python: `python --version`
   - Reinstalar dependencias: `pip install -r requirements.txt --force-reinstall`

---

## 📸 Capturas Sugeridas

Para documentación, captura pantallas de:
1. Ventana principal con datos
2. Diálogo de empresa
3. Diálogo de contacto con validación
4. Exportación Excel
5. Exportación PDF
6. Panel de filtros con resultados

---

## 🎉 ¡Felicitaciones!

Si completaste todos los pasos, el software está funcionando correctamente.

**Próximos pasos:**
- Compilar a ejecutable (.exe)
- Distribuir a usuarios
- Solicitar feedback
- Implementar mejoras según necesidades

---

**¿Problemas o preguntas?** Revisa la sección de Solución de Problemas en el README.md principal.

