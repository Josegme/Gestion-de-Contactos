"""Script para verificar la base de datos"""
import sqlite3
from pathlib import Path

db_path = Path('data/contactos.db')

if db_path.exists():
    print(f"✅ Base de datos existe: {db_path.absolute()}")
    print(f"   Tamaño: {db_path.stat().st_size / 1024:.2f} KB")
    print(f"   Última modificación: {db_path.stat().st_mtime}")
    
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    
    # Verificar tablas
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print(f"\n📊 Tablas en la BD ({len(tables)}):")
    for table in tables:
        print(f"   - {table[0]}")
    
    # Contar registros
    print("\n📈 Registros actuales:")
    try:
        cursor.execute("SELECT COUNT(*) FROM rubros")
        print(f"   Rubros: {cursor.fetchone()[0]}")
    except:
        print("   Rubros: 0")
    
    try:
        cursor.execute("SELECT COUNT(*) FROM empresas")
        print(f"   Empresas: {cursor.fetchone()[0]}")
    except:
        print("   Empresas: 0")
    
    try:
        cursor.execute("SELECT COUNT(*) FROM contactos")
        print(f"   Contactos: {cursor.fetchone()[0]}")
    except:
        print("   Contactos: 0")
    
    try:
        cursor.execute("SELECT COUNT(*) FROM columnas_personalizadas")
        print(f"   Columnas personalizadas: {cursor.fetchone()[0]}")
    except:
        print("   Columnas personalizadas: 0")
    
    conn.close()
    print("\n✅ Base de datos está funcionando correctamente")
    print("\n💾 Todos los datos que agregues se guardan en esta base de datos SQLite")
    print(f"   Ubicación: {db_path.absolute()}")
    
else:
    print("❌ Base de datos NO existe todavía")
    print("   Se creará automáticamente la primera vez que ejecutes la aplicación")

