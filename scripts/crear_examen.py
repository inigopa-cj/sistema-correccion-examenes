#!/usr/bin/env python3
# crear_examen.py

"""
CREADOR RÁPIDO DE ESTRUCTURAS DE EXAMEN
Crea plantillas genéricas para personalizar manualmente
"""

import os
import json
import argparse
import sys
from datetime import datetime

def crear_examen_desde_web(nombre, descripcion=None):
    """Función para crear examen que puede ser llamada desde web"""
    
    if descripcion is None:
        descripcion = f"Examen creado desde la web - {datetime.now().strftime('%Y-%m-%d')}"
    
    print(f"🎯 Creando examen: {nombre}")
    print(f"📝 Descripción: {descripcion}")
    
    # Lógica de creación (simplificada del crear_examen.py original)
    carpeta_examen = os.path.join("examenes", nombre)
    carpeta_plantillas = os.path.join("plantillas")
    
    # Crear estructura de directorios
    os.makedirs(carpeta_examen, exist_ok=True)
    os.makedirs(os.path.join(carpeta_examen, "examenes_alumnos"), exist_ok=True)
    os.makedirs(os.path.join(carpeta_examen, "resultados"), exist_ok=True)
    
    
    # Crear archivos del examen desde plantillas
    archivos = {
        "test_examen_dinamico.py": "test_examen_template.py",
        "conftest.py": "conftest.py",
        "pytest_plugin.py": "pytest_plugin.py"
    }
    
    for archivo_destino, plantilla in archivos.items():
        ruta_plantilla = os.path.join(carpeta_plantillas, plantilla)
        ruta_destino = os.path.join(carpeta_examen, archivo_destino)
        
        # FIXME - Mejorar copia plantillas
        with open(ruta_plantilla, "r", encoding="utf-8") as f:
            contenido = f.read()
        
        with open(ruta_destino, "w", encoding="utf-8") as f:
            f.write(contenido)
        
        print(f"✅ {archivo_destino} - creado")
    
    # Crear configuración básica
    config = {
        "nombre_examen": nombre,
        "descripcion": descripcion,
        "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "autor": "Sistema de Corrección"
    }
    
    with open(os.path.join(carpeta_examen, "config_examen.json"), "w") as f:
        json.dump(config, f, indent=2)
    
    print(f"✅ config_examen.json - creado")
    
    return carpeta_examen

def crear_estructura_directorios():
    """Crear estructura básica de directorios"""
    directorios = ["plantillas", "examenes"]
    
    for directorio in directorios:
        os.makedirs(directorio, exist_ok=True)
        print(f"📁 {directorio} - creado")
    
    # Crear archivos __init__.py
    for directorio in directorios:
        init_file = os.path.join(directorio, "__init__.py")
        with open(init_file, "w") as f:
            f.write('"""Paquete del sistema de corrección"""\n')

def crear_examen_rapido(nombre_examen, descripcion):
    """Crear un examen rápidamente con plantillas genéricas"""
    carpeta_examen = os.path.join("examenes", nombre_examen)
    os.makedirs(carpeta_examen, exist_ok=True)
    
    # Crear subcarpetas
    os.makedirs(os.path.join(carpeta_examen, "examenes_alumnos"), exist_ok=True)
    os.makedirs(os.path.join(carpeta_examen, "resultados"), exist_ok=True)
    
    # Crear archivos del examen desde plantillas
    archivos = {
        "test_examen_dinamico.py": "test_examen_template.py",
        "conftest.py": "conftest.py",
        "pytest_plugin.py": "pytest_plugin.py"
    }
    
    for archivo_destino, plantilla in archivos.items():
        ruta_plantilla = os.path.join("plantillas", plantilla)
        ruta_destino = os.path.join(carpeta_examen, archivo_destino)
        
        with open(ruta_plantilla, "r", encoding="utf-8") as f:
            contenido = f.read()
        
        contenido = contenido.format(
            nombre_examen=nombre_examen,
            descripcion=descripcion
        )
        
        with open(ruta_destino, "w", encoding="utf-8") as f:
            f.write(contenido)
        
        print(f"✅ {archivo_destino} - creado")
    
    # Crear configuración básica
    config = {
        "nombre_examen": nombre_examen,
        "descripcion": descripcion,
        "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "autor": "Sistema de Corrección"
    }
    
    with open(os.path.join(carpeta_examen, "config_examen.json"), "w") as f:
        json.dump(config, f, indent=2)
    
    print(f"✅ config_examen.json - creado")
    
    return carpeta_examen

def main():
    """Función principal simplificada"""
    print("🎯 CREADOR RÁPIDO DE EXÁMENES")
    print("=" * 50)
    
    # Crear estructura si no existe
    crear_estructura_directorios()
    
    # Crear examen rápidamente
    nombre = input("\\nNombre del examen (sin espacios): ").strip().replace(" ", "_")
    if not nombre:
        nombre = "examen_personalizado"
    
    descripcion = input("Descripción breve: ").strip() 
    if not descripcion:
        descripcion = "Examen personalizado"
    
    carpeta = crear_examen_rapido(nombre, descripcion)
    
    print(f"\\n🎉 EXAMEN '{{nombre}}' CREADO EXITOSAMENTE!")
    print(f"📁 Ubicación: {{carpeta}}")
    
    print(f"\\n📋 Estructura creada:")
    print(f"   ├── test_examen_dinamico.py (tests con puntuación)")
    print(f"   ├── config_examen.json (configuración)")
    print(f"   ├── examenes_alumnos/ (carpeta para archivos de alumnos)")
    print(f"   └── resultados/ (carpeta para resultados)")
    
    print(f"\\n🚀 Próximos pasos:")
    print(f"   1. Personaliza los archivos según tu examen específico")
    print(f"   2. Usa: python corregir_examen.py {{nombre}}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Crear examen desde web')
    parser.add_argument('--nombre', required=True, help='Nombre del examen')
    parser.add_argument('--descripcion', help='Descripción del examen')
    
    args = parser.parse_args()
    
    try:
        carpeta = crear_examen_desde_web(args.nombre, args.descripcion)
        print(f"🎉 Examen creado exitosamente en: {carpeta}")
    except Exception as e:
        print(f"❌ Error creando examen: {e}")
        sys.exit(1)