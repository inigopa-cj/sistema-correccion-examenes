#!/usr/bin/env python3
# corregir_examen.py

"""
CORRECTOR MASIVO CON SISTEMA JSON
Ejecutar: python corregir_examen.py [nombre_examen]
"""

import os
import sys
import subprocess
import json
import glob
from datetime import datetime
import pandas as pd

def listar_examenes():
    """Mostrar exámenes disponibles"""
    if not os.path.exists("examenes"):
        print("❌ No hay exámenes. Ejecuta 'python crear_examen.py' primero.")
        return []
    
    examenes = [d for d in os.listdir("examenes") 
                if os.path.isdir(os.path.join("examenes", d))]
    
    if not examenes:
        print("📭 No hay exámenes creados. Ejecuta 'python crear_examen.py'")
        return []
    
    print("\n📂 EXAMENES DISPONIBLES:")
    for i, examen in enumerate(examenes, 1):
        config_path = os.path.join("examenes", examen, "config_examen.json")
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                config = json.load(f)
            desc = config.get('descripcion', 'Sin descripción')
            print(f"  {i}. {examen} - {desc}")
        else:
            print(f"  {i}. {examen}")
    
    return examenes

def corregir_examen(nombre_examen, modo="pytest_detallado"):
    """Corregir examen usando el sistema JSON"""
    
    examen_dir = os.path.join("examenes", nombre_examen)
    alumnos_dir = os.path.join(examen_dir, "examenes_alumnos")
    resultados_dir = os.path.join(examen_dir, "resultados")
    
    # LIMPIAR RESULTADOS PREVIOS AL INICIAR
    print(f"🔄 Limpiando resultados previos de {nombre_examen}...")
    if os.path.exists(resultados_dir):
        # Eliminar archivos de resultados anteriores
        for archivo in os.listdir(resultados_dir):
            if archivo.startswith('resultado_') and archivo.endswith('.json'):
                archivo_path = os.path.join(resultados_dir, archivo)
                os.remove(archivo_path)
                print(f"🗑️  Eliminado: {archivo}")
                
    # Verificar que existe
    if not os.path.exists(examen_dir):
        print(f"❌ Examen '{nombre_examen}' no encontrado")
        return []
    
    # Obtener archivos de alumnos
    archivos_alumnos = [f for f in os.listdir(alumnos_dir) 
                       if f.endswith('.py') and not f.startswith('_')]
    
    if not archivos_alumnos:
        print(f"📭 No hay archivos en {alumnos_dir}")
        print("   Coloca los archivos .py de los alumnos en esa carpeta.")
        return []
    
    print(f"\n🎯 CORRIGIENDO EXAMEN: {nombre_examen}")
    print(f"👥 Alumnos encontrados: {len(archivos_alumnos)}")
    print(f"📁 Modo: {modo}")
    print("=" * 60)
    
    resultados = []
    
    for archivo in archivos_alumnos:
        print(f"\n🔍 Corrigiendo: {archivo}")
        
        if modo == "pytest_detallado":
            resultado_alumno = corregir_con_pytest_detallado(examen_dir, archivo)
        elif modo == "pytest":
            resultado_alumno = corregir_con_pytest_simple(examen_dir, archivo)
        else:
            resultado_alumno = corregir_con_calculo_detallado(examen_dir, archivo)
        
        if resultado_alumno:
            resultados.append(resultado_alumno)
            mostrar_resumen_individual(resultado_alumno)
        else:
            print(f"   ❌ Error en corrección")
    
    # Generar resumen consolidado si hay resultados
    if resultados:
        generar_resumen_consolidado(resultados, examen_dir)
    
    return resultados

def corregir_con_pytest_detallado(examen_dir, archivo_alumno):
    """Corregir usando pytest con sistema de plugin"""
    
    alumno_file = os.path.join(examen_dir, "examenes_alumnos", archivo_alumno)
    
    print(f"   🔍 Usando sistema de plugin...")
    
    if not os.path.exists(alumno_file):
        return None
    
    # Configurar entorno
    env = os.environ.copy()
    env['ALUMNO_PATH'] = os.path.abspath(alumno_file)
    
    try:
        # Cambiar al directorio del examen
        directorio_original = os.getcwd()
        os.chdir(examen_dir)
        
        # Limpiar JSON anterior
        archivo_base = archivo_alumno.replace('.py', '')
        json_anterior = os.path.join("resultados", f"resultado_{archivo_base}.json")
        if os.path.exists(json_anterior):
            os.remove(json_anterior)
        
        # Ejecutar pytest CON PLUGIN
        resultado = subprocess.run([
            'python', '-m', 'pytest',
            'test_examen_dinamico.py',
            '-v', 
            '-s',
            '--tb=short'
        ], 
        capture_output=True, 
        text=True, 
        timeout=120, 
        env=env
        )
        
        # Volver al directorio original
        os.chdir(directorio_original)
        
        # Verificar JSON generado
        resultado_json_path = os.path.join(examen_dir, "resultados", f"resultado_{archivo_base}.json")
        
        if os.path.exists(resultado_json_path):
            print(f"   🎉 JSON generado correctamente con plugin!")
            with open(resultado_json_path, 'r', encoding='utf-8') as f:
                datos = json.load(f)
            
            datos['alumno_nombre'] = archivo_base.replace('_', ' ').title()
            return datos
        else:
            print(f"   ❌ JSON no generado")
            return None
            
    except Exception as e:
        print(f"   💥 Error: {e}")
        os.chdir(directorio_original)
        return None

def corregir_con_pytest_simple(examen_dir, archivo_alumno):
    """Corregir usando pytest simple (sin JSON)"""
    
    test_file = os.path.join(examen_dir, "test_examen_dinamico.py")
    alumno_file = os.path.join(examen_dir, "examenes_alumnos", archivo_alumno)
    
    if not os.path.exists(test_file):
        return None
    
    env = os.environ.copy()
    env['ALUMNO_PATH'] = alumno_file
    
    try:
        resultado = subprocess.run([
            'pytest', test_file, '-v', '--tb=short'
        ], capture_output=True, text=True, timeout=60, env=env, cwd=examen_dir)
        
        # Calcular puntuación básica
        puntuacion = analizar_output_pytest_simple(resultado.stdout)
        
        return {
            'alumno_nombre': archivo_alumno.replace('.py', '').replace('_', ' ').title(),
            'resumen': {
                'puntuacion_escala_10': puntuacion,
                'calificacion': calcular_calificacion(puntuacion)
            }
        }
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return None

def corregir_con_calculo_detallado(examen_dir, archivo_alumno):
    """Corregir usando cálculo detallado"""
    # Implementación básica - puedes expandir esto
    print("   📝 Modo cálculo detallado - pendiente de implementar")
    return None

def analizar_output_pytest_simple(output):
    """Analizar output de pytest para calcular puntuación simple"""
    lines = output.split('\n')
    tests_pasados = 0
    tests_totales = 0
    
    for line in lines:
        if 'PASSED' in line:
            tests_pasados += 1
            tests_totales += 1
        elif 'FAILED' in line or 'ERROR' in line:
            tests_totales += 1
    
    if tests_totales > 0:
        return (tests_pasados / tests_totales) * 10.0
    return 0.0

def calcular_calificacion(puntuacion):
    """Calcular calificación basada en puntuación"""
    if puntuacion >= 9.0: return "SOBRESALIENTE"
    elif puntuacion >= 7.0: return "NOTABLE"
    elif puntuacion >= 5.0: return "APROBADO"
    else: return "SUSPENSO"

def mostrar_resumen_individual(datos_alumno):
    """Mostrar resumen individual de un alumno"""
    resumen = datos_alumno['resumen']
    nombre = datos_alumno['alumno_nombre']
    
    print(f"   ✅ {nombre}: {resumen['puntuacion_escala_10']:.1f}/10.0 - {resumen['calificacion']}")
    
    # Mostrar detalles adicionales si están disponibles
    if 'tests_pasados' in resumen:
        print(f"   📊 Tests: {resumen['tests_pasados']}/{resumen['tests_totales']} ({resumen['porcentaje_aprobado']:.1f}%)")
    
    if 'desglose_funciones' in datos_alumno:
        desglose = datos_alumno['desglose_funciones']
        # Mostrar función con peor rendimiento
        peor_funcion = None
        peor_porcentaje = 100
        
        for funcion, datos in desglose.items():
            if datos['maximo'] > 0:
                porcentaje = (datos['obtenido'] / datos['maximo']) * 100
                if porcentaje < peor_porcentaje:
                    peor_porcentaje = porcentaje
                    peor_funcion = funcion
        
        if peor_funcion and peor_porcentaje < 70:
            print(f"   ⚠️  A mejorar: {peor_funcion} ({peor_porcentaje:.0f}%)")

def generar_resumen_consolidado(resultados, examen_dir):
    """Generar resumen consolidado de todos los alumnos"""
    
    print(f"\n{'='*60}")
    print("📈 GENERANDO RESUMEN CONSOLIDADO")
    print(f"{'='*60}")
    
    # Crear DataFrame para análisis
    datos_tabla = []
    
    for resultado in resultados:
        resumen = resultado['resumen']
        fila = {
            'Alumno': resultado['alumno_nombre'],
            'Archivo': resultado.get('alumno_info', {}).get('archivo', ''),
            'Puntuacion_10': resumen['puntuacion_escala_10'],
            'Calificacion': resumen['calificacion']
        }
        
        # Añadir métricas adicionales si están disponibles
        if 'tests_pasados' in resumen:
            fila['Tests_Pasados'] = resumen['tests_pasados']
            fila['Tests_Totales'] = resumen['tests_totales']
            fila['Porcentaje_Tests'] = resumen['porcentaje_aprobado']
        
        if 'puntuacion_total' in resumen:
            fila['Puntuacion_Total'] = resumen['puntuacion_total']
            fila['Puntuacion_Maxima'] = resumen['puntuacion_maxima']
        
        datos_tabla.append(fila)
    
    # Crear DataFrame
    df = pd.DataFrame(datos_tabla)
    
    # Ordenar por puntuación
    df = df.sort_values('Puntuacion_10', ascending=False)
    
    # Mostrar tabla en consola
    print("\n📊 TABLA DE RESULTADOS:")
    print("-" * 50)
    for _, alumno in df.iterrows():
        tests_info = ""
        if 'Tests_Pasados' in alumno:
            tests_info = f" ({alumno['Tests_Pasados']}/{alumno['Tests_Totales']})"
        print(f"{alumno['Alumno']:<20} {alumno['Puntuacion_10']:5.1f}  {alumno['Calificacion']:<15}{tests_info}")
    
    # Estadísticas generales
    print(f"\n📈 ESTADÍSTICAS GENERALES:")
    print(f"   👥 Total alumnos: {len(resultados)}")
    
    aprobados = sum(1 for r in resultados if r['resumen']['puntuacion_escala_10'] >= 5.0)
    print(f"   ✅ Aprobados: {aprobados} ({aprobados/len(resultados)*100:.1f}%)")
    
    if len(resultados) > 0:
        promedio = df['Puntuacion_10'].mean()
        print(f"   📊 Promedio: {promedio:.1f}/10.0")
        print(f"   🏆 Mejor nota: {df['Puntuacion_10'].max():.1f}")
        print(f"   📉 Peor nota: {df['Puntuacion_10'].min():.1f}")
    
    # Análisis por función si hay datos detallados
    if any('desglose_funciones' in r for r in resultados):
        print(f"\n🔧 ANÁLISIS POR FUNCIÓN:")
        analizar_funciones_global(resultados)
    
    # Guardar resumen consolidado
    guardar_resumen_completo(resultados, df, examen_dir)

def analizar_funciones_global(resultados):
    """Analizar rendimiento global por función"""
    
    funciones_rendimiento = {}
    resultados_con_desglose = [r for r in resultados if 'desglose_funciones' in r]
    
    if not resultados_con_desglose:
        print("   ℹ️  No hay datos detallados por función")
        return
    
    for resultado in resultados_con_desglose:
        for funcion, datos in resultado['desglose_funciones'].items():
            if funcion not in funciones_rendimiento:
                funciones_rendimiento[funcion] = {
                    'total_obtenido': 0,
                    'total_maximo': 0,
                    'alumnos': 0
                }
            
            if datos['maximo'] > 0:
                funciones_rendimiento[funcion]['total_obtenido'] += datos['obtenido']
                funciones_rendimiento[funcion]['total_maximo'] += datos['maximo']
                funciones_rendimiento[funcion]['alumnos'] += 1
    
    # Mostrar funciones ordenadas por dificultad
    funciones_dificultad = []
    for funcion, datos in funciones_rendimiento.items():
        if datos['total_maximo'] > 0:
            porcentaje_global = (datos['total_obtenido'] / datos['total_maximo']) * 100
            funciones_dificultad.append((funcion, porcentaje_global))
    
    funciones_dificultad.sort(key=lambda x: x[1])
    
    for funcion, porcentaje in funciones_dificultad:
        estado = "✅" if porcentaje >= 70 else "⚠️" if porcentaje >= 50 else "❌"
        print(f"   {estado} {funcion}: {porcentaje:.1f}%")

def guardar_resumen_completo(resultados, df, examen_dir):
    """Guardar resumen completo en JSON y CSV"""
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    resultados_dir = os.path.join(examen_dir, "resultados")
    
    # Resumen consolidado en JSON
    resumen_consolidado = {
        'metadata': {
            'examen': os.path.basename(examen_dir),
            'fecha_generacion': datetime.now().isoformat(),
            'total_alumnos': len(resultados),
            'alumnos_aprobados': sum(1 for r in resultados if r['resumen']['puntuacion_escala_10'] >= 5.0)
        },
        'estadisticas': {
            'puntuacion_promedio': df['Puntuacion_10'].mean() if len(resultados) > 0 else 0,
            'puntuacion_maxima': df['Puntuacion_10'].max() if len(resultados) > 0 else 0,
            'puntuacion_minima': df['Puntuacion_10'].min() if len(resultados) > 0 else 0,
            'tasa_aprobacion': (sum(1 for r in resultados if r['resumen']['puntuacion_escala_10'] >= 5.0) / len(resultados)) * 100 if len(resultados) > 0 else 0
        },
        'resultados_individuales': resultados
    }
    
    # Guardar JSON consolidado
    json_file = os.path.join(resultados_dir, f"resumen_consolidado_{timestamp}.json")
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(resumen_consolidado, f, indent=2, ensure_ascii=False)
    
    # Guardar CSV
    csv_file = os.path.join(resultados_dir, f"resultados_detallados_{timestamp}.csv")
    df.to_csv(csv_file, index=False, encoding='utf-8')
    
    print(f"\n💾 ARCHIVOS GUARDADOS EN {resultados_dir}/:")
    print(f"   📄 resumen_consolidado_{timestamp}.json")
    print(f"   📊 resultados_detallados_{timestamp}.csv")
    print(f"   🔍 {len([f for f in os.listdir(resultados_dir) if f.startswith('resultado_')])} archivos JSON individuales")

def main():
    """Función principal"""
    if len(sys.argv) < 2:
        examenes = listar_examenes()
        if not examenes:
            return
        
        try:
            seleccion = int(input("\nSelecciona examen (número): ")) - 1
            if 0 <= seleccion < len(examenes):
                nombre_examen = examenes[seleccion]
            else:
                print("❌ Selección inválida")
                return
        except ValueError:
            print("❌ Ingresa un número válido")
            return
    else:
        nombre_examen = sys.argv[1]
    
    modo = "pytest_detallado"
    
    resultados = corregir_examen(nombre_examen, modo)
    
    if resultados:
        print(f"\n🎉 CORRECCIÓN COMPLETADA!")
        print(f"   📊 Total alumnos corregidos: {len(resultados)}")
        print(f"   📁 Resultados en: examenes/{nombre_examen}/resultados/")
    else:
        print(f"\n❌ No se pudieron corregir alumnos")

if __name__ == "__main__":
    main()