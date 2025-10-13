#!/usr/bin/env python3
# app.py

"""
VISUALIZADOR WEB DE RESULTADOS DE EXÁMENES
Servidor Flask para visualizar resultados de manera interactiva
"""

from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for, flash
import os
import sys
import json
import glob
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.utils
import json as json_plot
import subprocess
import tempfile
import shutil
from flask import request, flash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'tu_clave_secreta_aqui'

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = BASE_DIR  # Directorio raíz del proyecto

class GestorResultados:
    def __init__(self):
        # Usar rutas absolutas desde el directorio raíz del proyecto
        self.examenes_dir = os.path.join(PROJECT_ROOT, "examenes")
        self.scripts_dir = os.path.join(PROJECT_ROOT, "scripts")  # Directorio donde están los scripts
    
    def listar_examenes_con_resultados(self):
        """Listar TODOS los exámenes disponibles (tengan o no alumnos/resultados)"""
        if not os.path.exists(self.examenes_dir):
            return []
        
        examenes = []
        for examen in os.listdir(self.examenes_dir):
            examen_dir = os.path.join(self.examenes_dir, examen)
            
            # Incluir TODOS los directorios de examen, tengan contenido o no
            if os.path.isdir(examen_dir):
                # Verificar si tiene alumnos
                alumnos_dir = os.path.join(examen_dir, "examenes_alumnos")
                if os.path.exists(alumnos_dir):
                    tiene_alumnos = any(f.endswith('.py') and not f.startswith('_') 
                                    for f in os.listdir(alumnos_dir))
                    total_alumnos = len([f for f in os.listdir(alumnos_dir) 
                                    if f.endswith('.py') and not f.startswith('_')])
                else:
                    tiene_alumnos = False
                    total_alumnos = 0
                
                # Verificar si tiene resultados
                resultados_dir = os.path.join(examen_dir, "resultados")
                if os.path.exists(resultados_dir):
                    tiene_resultados = any(f.startswith('resultado_') and f.endswith('.json')
                                        for f in os.listdir(resultados_dir))
                else:
                    tiene_resultados = False
                
                # Cargar configuración del examen
                config_file = os.path.join(examen_dir, "config_examen.json")
                descripcion = "Sin descripción"
                if os.path.exists(config_file):
                    try:
                        with open(config_file, 'r') as f:
                            config = json.load(f)
                        descripcion = config.get('descripcion', descripcion)
                    except:
                        pass
                
                examenes.append({
                    'nombre': examen,
                    'descripcion': descripcion,
                    'total_alumnos': total_alumnos,
                    'ruta': examen_dir,
                    'fecha_actualizacion': self._obtener_fecha_actualizacion(examen_dir),
                    'tiene_alumnos': tiene_alumnos,
                    'tiene_resultados': tiene_resultados,
                    'tiene_estructura': True
                })
        
        return sorted(examenes, key=lambda x: x['nombre'])
    
    def limpiar_resultados_previos(self, nombre_examen):
        """Eliminar automáticamente todos los resultados previos de un examen"""
        examen_dir = os.path.join(self.examenes_dir, nombre_examen)
        resultados_dir = os.path.join(examen_dir, "resultados")
        
        if not os.path.exists(resultados_dir):
            return {"eliminados": 0, "mensaje": "No hay resultados previos"}
        
        try:
            # Eliminar todos los archivos JSON de resultados individuales
            archivos_json = glob.glob(os.path.join(resultados_dir, "resultado_*.json"))
            # Eliminar archivos de resumen consolidado
            archivos_resumen = glob.glob(os.path.join(resultados_dir, "resumen_consolidado_*.json"))
            # Eliminar archivos CSV
            archivos_csv = glob.glob(os.path.join(resultados_dir, "resultados_detallados_*.csv"))
            
            total_eliminados = 0
            for archivo in archivos_json + archivos_resumen + archivos_csv:
                try:
                    os.remove(archivo)
                    total_eliminados += 1
                    print(f"🗑️  Eliminado: {os.path.basename(archivo)}")
                except Exception as e:
                    print(f"⚠️  No se pudo eliminar {archivo}: {e}")
            
            return {
                "eliminados": total_eliminados,
                "mensaje": f"Se eliminaron {total_eliminados} archivos de resultados previos"
            }
            
        except Exception as e:
            return {"eliminados": 0, "mensaje": f"Error limpiando resultados: {e}"}
    
    def _obtener_fecha_actualizacion(self, resultados_dir):
        """Obtener fecha de actualización de la carpeta de resultados"""
        try:
            archivos = glob.glob(os.path.join(resultados_dir, "*.json"))
            if archivos:
                return datetime.fromtimestamp(
                    max(os.path.getmtime(f) for f in archivos)
                ).strftime("%Y-%m-%d %H:%M")
        except:
            pass
        return "Desconocida"
    
    def cargar_resultados_examen(self, nombre_examen):
        """Cargar todos los resultados de un examen"""
        examen_dir = os.path.join(self.examenes_dir, nombre_examen)
        resultados_dir = os.path.join(examen_dir, "resultados")
        
        if not os.path.exists(resultados_dir):
            return None
        
        archivos_json = glob.glob(os.path.join(resultados_dir, "resultado_*.json"))
        resultados = []
        
        for archivo in archivos_json:
            try:
                with open(archivo, 'r', encoding='utf-8') as f:
                    datos = json.load(f)
                # Añadir nombre del alumno desde el nombre del archivo
                nombre_alumno = os.path.basename(archivo).replace('resultado_', '').replace('.json', '')
                datos['nombre_alumno'] = nombre_alumno.replace('_', ' ').title()
                datos['id_alumno'] = nombre_alumno
                resultados.append(datos)
            except Exception as e:
                print(f"Error cargando {archivo}: {e}")
        
        return sorted(resultados, key=lambda x: x['resumen']['puntuacion_escala_10'], reverse=True)
    
    def obtener_estadisticas_examen(self, resultados):
        """Calcular estadísticas del examen"""
        if not resultados:
            return {}
        
        puntuaciones = [r['resumen']['puntuacion_escala_10'] for r in resultados]
        aprobados = sum(1 for r in resultados if r['resumen']['puntuacion_escala_10'] >= 5.0)
        total_alumnos = len(resultados)
        
        # Distribución de calificaciones
        categorias = {
            "SOBRESALIENTE": lambda x: 9.0 <= x <= 10.0,
            "NOTABLE": lambda x: 7.0 <= x < 9.0,
            "APROBADO": lambda x: 5.0 <= x < 7.0,
            "SUSPENSO": lambda x: x < 5.0
        }
        
        distribucion = {}
        for categoria, condicion in categorias.items():
            count = sum(1 for p in puntuaciones if condicion(p))
            distribucion[categoria] = {
                'count': count,
                'porcentaje': (count / total_alumnos) * 100
            }
        
        return {
            'total_alumnos': total_alumnos,
            'aprobados': aprobados,
            'porcentaje_aprobados': (aprobados / total_alumnos) * 100,
            'promedio': sum(puntuaciones) / len(puntuaciones),
            'mejor_nota': max(puntuaciones),
            'peor_nota': min(puntuaciones),
            'distribucion': distribucion
        }
    
    def generar_grafico_distribucion(self, resultados):
        """Generar gráfico de distribución de notas"""
        if not resultados:
            return None
        
        df = pd.DataFrame([{
            'Alumno': r['nombre_alumno'],
            'Nota': r['resumen']['puntuacion_escala_10'],
            'Calificación': self._clasificar_nota(r['resumen']['puntuacion_escala_10'])
        } for r in resultados])
        
        fig = px.histogram(df, x='Nota', color='Calificación', 
                          title='Distribución de Notas',
                          category_orders={'Calificación': ['SUSPENSO', 'APROBADO', 'NOTABLE', 'SOBRESALIENTE']},
                          color_discrete_map={
                              'SUSPENSO': '#FF6B6B',
                              'APROBADO': '#4ECDC4', 
                              'NOTABLE': '#45B7D1',
                              'SOBRESALIENTE': '#96CEB4'
                          })
        fig.update_layout(bargap=0.1)
        
        return json_plot.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    
    def _clasificar_nota(self, nota):
        """Clasificar nota en categoría"""
        if nota >= 9.0: return "SOBRESALIENTE"
        elif nota >= 7.0: return "NOTABLE"
        elif nota >= 5.0: return "APROBADO"
        else: return "SUSPENSO"
    
    def analizar_funciones(self, resultados):
        """Analizar rendimiento por función"""
        if not resultados:
            return {}
        
        funciones_data = {}
        
        for resultado in resultados:
            for funcion, datos in resultado['desglose_funciones'].items():
                if funcion not in funciones_data:
                    funciones_data[funcion] = {
                        'total_obtenido': 0,
                        'total_maximo': 0,
                        'alumnos': 0,
                        'aprobados': 0
                    }
                
                if datos['maximo'] > 0:
                    funciones_data[funcion]['total_obtenido'] += datos['obtenido']
                    funciones_data[funcion]['total_maximo'] += datos['maximo']
                    funciones_data[funcion]['alumnos'] += 1
                    
                    porcentaje = (datos['obtenido'] / datos['maximo']) * 100
                    if porcentaje >= 50:
                        funciones_data[funcion]['aprobados'] += 1
        
        # Calcular porcentajes y dificultad
        analisis = {}
        for funcion, datos in funciones_data.items():
            if datos['total_maximo'] > 0:
                porcentaje_global = (datos['total_obtenido'] / datos['total_maximo']) * 100
                tasa_aprobacion = (datos['aprobados'] / datos['alumnos']) * 100
                
                if porcentaje_global < 50:
                    dificultad = "ALTA"
                    color = "danger"
                elif porcentaje_global < 70:
                    dificultad = "MEDIA"
                    color = "warning"
                else:
                    dificultad = "BAJA" 
                    color = "success"
                
                analisis[funcion] = {
                    'porcentaje_global': porcentaje_global,
                    'tasa_aprobacion': tasa_aprobacion,
                    'dificultad': dificultad,
                    'color': color,
                    'total_obtenido': datos['total_obtenido'],
                    'total_maximo': datos['total_maximo']
                }
        
        return analisis

# Instancia global del gestor
gestor = GestorResultados()

# Rutas de la aplicación
@app.route('/')
def index():
    """Página principal"""
    examenes = gestor.listar_examenes_con_resultados()
    return render_template('index.html', examenes=examenes)

@app.route('/examen/<nombre_examen>')
def ver_examen(nombre_examen):
    """Página de detalles del examen - funciona con o sin resultados"""
    resultados = gestor.cargar_resultados_examen(nombre_examen)
    
    # Si no hay resultados, crear estructura básica
    if not resultados:
        # Verificar que el examen existe
        examen_dir = os.path.join(gestor.examenes_dir, nombre_examen)
        if not os.path.exists(examen_dir):
            return render_template('error.html', 
                                 mensaje=f"El examen '{nombre_examen}' no existe")
        
        # Crear datos vacíos para mostrar la página
        estadisticas = {
            'total_alumnos': 0,
            'aprobados': 0,
            'porcentaje_aprobados': 0,
            'promedio': 0,
            'mejor_nota': 0,
            'peor_nota': 0,
            'distribucion': {
                'SOBRESALIENTE': {'count': 0, 'porcentaje': 0},
                'NOTABLE': {'count': 0, 'porcentaje': 0},
                'APROBADO': {'count': 0, 'porcentaje': 0},
                'SUSPENSO': {'count': 0, 'porcentaje': 0}
            }
        }
        grafico_distribucion = None
        analisis_funciones = {}
    else:
        estadisticas = gestor.obtener_estadisticas_examen(resultados)
        grafico_distribucion = gestor.generar_grafico_distribucion(resultados)
        analisis_funciones = gestor.analizar_funciones(resultados)
    
    return render_template('examen.html',
                         nombre_examen=nombre_examen,
                         resultados=resultados or [],  # Asegurar que sea una lista
                         estadisticas=estadisticas,
                         grafico_distribucion=grafico_distribucion,
                         analisis_funciones=analisis_funciones)

@app.route('/alumno/<nombre_examen>/<id_alumno>')
def ver_alumno(nombre_examen, id_alumno):
    """Página de detalles del alumno"""
    resultados = gestor.cargar_resultados_examen(nombre_examen)
    
    if not resultados:
        return render_template('error.html', 
                             mensaje=f"No se encontraron resultados para el examen '{nombre_examen}'")
    
    # Buscar alumno específico
    alumno = None
    for resultado in resultados:
        if resultado['id_alumno'] == id_alumno:
            alumno = resultado
            break
    
    if not alumno:
        return render_template('error.html', 
                             mensaje=f"No se encontró el alumno '{id_alumno}'")
    
    return render_template('alumno.html',
                         nombre_examen=nombre_examen,
                         alumno=alumno)

@app.route('/api/exportar_csv/<nombre_examen>')
def exportar_csv(nombre_examen):
    """Exportar resultados a CSV"""
    resultados = gestor.cargar_resultados_examen(nombre_examen)
    
    if not resultados:
        return jsonify({'error': 'No hay resultados'}), 404
    
    # Preparar datos para CSV
    datos_csv = []
    for resultado in resultados:
        fila = {
            'alumno': resultado['nombre_alumno'],
            'nota_final': resultado['resumen']['puntuacion_escala_10'],
            'calificacion': resultado['resumen']['calificacion'],
            'tests_pasados': resultado['resumen']['tests_pasados'],
            'tests_totales': resultado['resumen']['tests_totales'],
            'porcentaje_tests': resultado['resumen']['porcentaje_aprobado'],
            'puntos_obtenidos': resultado['resumen']['puntuacion_total'],
            'puntos_maximos': resultado['resumen']['puntuacion_maxima']
        }
        
        # Añadir datos por función
        for funcion, datos in resultado['desglose_funciones'].items():
            fila[f'funcion_{funcion}'] = f"{datos['obtenido']:.1f}/{datos['maximo']:.1f}"
            fila[f'porcentaje_{funcion}'] = (datos['obtenido'] / datos['maximo'] * 100) if datos['maximo'] > 0 else 0
        
        datos_csv.append(fila)
    
    # Crear DataFrame y exportar
    df = pd.DataFrame(datos_csv)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_filename = f"resultados_{nombre_examen}_{timestamp}.csv"
    csv_path = f"/tmp/{csv_filename}"
    
    df.to_csv(csv_path, index=False, encoding='utf-8')
    
    return send_file(csv_path, as_attachment=True, download_name=csv_filename)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
    
@app.route('/crear_examen', methods=['GET', 'POST'])
def crear_examen():
    """Crear un nuevo examen desde la web"""
    if request.method == 'POST':
        nombre_examen = request.form.get('nombre_examen')
        descripcion = request.form.get('descripcion')
        
        if not nombre_examen:
            flash('El nombre del examen es obligatorio', 'error')
            return render_template('crear_examen.html')
        
        try:
            # Ruta absoluta al script
            script_path = os.path.join(gestor.scripts_dir, 'crear_examen.py')
            
            if not os.path.exists(script_path):
                flash(f'No se encuentra el script crear_examen.py en {script_path}', 'error')
                return render_template('crear_examen.html')
            
            # Ejecutar el script crear_examen.py con los parámetros
            comando = [
                sys.executable,  # Usar el mismo Python que ejecuta Flask
                script_path,
                '--nombre', nombre_examen,
                '--descripcion', descripcion or 'Examen creado desde la web'
            ]
            
            resultado = subprocess.run(
                comando,
                capture_output=True,
                text=True,
                cwd=PROJECT_ROOT,  # Ejecutar desde el directorio raíz
                timeout=30
            )
            
            if resultado.returncode == 0:
                flash(f'Examen "{nombre_examen}" creado exitosamente!', 'success')
                return redirect(url_for('ver_examen', nombre_examen=nombre_examen))
            else:
                error_msg = resultado.stderr or resultado.stdout
                flash(f'Error creando examen: {error_msg}', 'error')
                
        except subprocess.TimeoutExpired:
            flash('El proceso de creación tardó demasiado tiempo', 'error')
        except Exception as e:
            flash(f'Error ejecutando el creador de exámenes: {str(e)}', 'error')
    
    return render_template('crear_examen.html')

@app.route('/corregir_examen', methods=['GET', 'POST'])
def corregir_examen():
    """Corregir examen desde la web"""
    examenes = gestor.listar_examenes_con_resultados()
    
    if request.method == 'POST':
        nombre_examen = request.form.get('nombre_examen')
        modo = request.form.get('modo', 'pytest_detallado')
        
        if not nombre_examen:
            flash('Selecciona un examen para corregir', 'error')
            return render_template('corregir_examen.html', examenes=examenes)
        
        try:
             # PRIMERO: Limpiar resultados previos automáticamente
            resultado_limpieza = gestor.limpiar_resultados_previos(nombre_examen)
            flash(f'🔄 {resultado_limpieza["mensaje"]}', 'info')
            
            # Ruta absoluta al script
            script_path = os.path.join(gestor.scripts_dir, 'corregir_examen.py')
            
            if not os.path.exists(script_path):
                flash(f'No se encuentra el script corregir_examen.py', 'error')
                return render_template('corregir_examen.html', examenes=examenes)
            
            # Ejecutar el script corregir_examen.py
            comando = [
                sys.executable,
                script_path,
                nombre_examen,
                modo
            ]
            
            # Ejecutar y capturar resultado
            resultado = subprocess.run(
                comando,
                capture_output=True,
                text=True,
                cwd=PROJECT_ROOT,
                timeout=120  # 2 minutos timeout
            )
            
            if resultado.returncode == 0:
                flash(f'Corrección del examen "{nombre_examen}" completada exitosamente!', 'success')
                return redirect(url_for('ver_examen', nombre_examen=nombre_examen))
            else:
                error_msg = resultado.stderr or resultado.stdout
                flash(f'Error en la corrección: {error_msg}', 'error')
            
        except subprocess.TimeoutExpired:
            flash('La corrección tardó demasiado tiempo', 'error')
        except Exception as e:
            flash(f'Error iniciando corrección: {str(e)}', 'error')
    
    return render_template('corregir_examen.html', examenes=examenes)

@app.route('/editor/<nombre_examen>')
def editor_examen(nombre_examen):
    """Editor de archivos del examen"""
    examen_dir = os.path.join(gestor.examenes_dir, nombre_examen)
    
    if not os.path.exists(examen_dir):
        return render_template('error.html', 
                             mensaje=f"El examen '{nombre_examen}' no existe")
    
    # Listar archivos disponibles para editar
    archivos = []
    for archivo in os.listdir(examen_dir):
        if archivo.endswith('.py') or archivo.endswith('.json'):
            archivo_path = os.path.join(examen_dir, archivo)
            if os.path.isfile(archivo_path):
                archivos.append({
                    'nombre': archivo,
                    'ruta': archivo_path,
                    'tamaño': os.path.getsize(archivo_path),
                    'modificado': datetime.fromtimestamp(
                        os.path.getmtime(archivo_path)
                    ).strftime("%Y-%m-%d %H:%M:%S")
                })
    
    archivo_actual = request.args.get('archivo', 'test_examen_dinamico.py')
    contenido = ""
    
    if archivo_actual:
        archivo_path = os.path.join(examen_dir, archivo_actual)
        if os.path.exists(archivo_path):
            try:
                with open(archivo_path, 'r', encoding='utf-8') as f:
                    contenido = f.read()
            except Exception as e:
                flash(f'Error leyendo archivo: {e}', 'error')
    
    return render_template('editor.html',
                         nombre_examen=nombre_examen,
                         archivos=archivos,
                         archivo_actual=archivo_actual,
                         contenido=contenido)
    
@app.route('/guardar_archivo/<nombre_examen>', methods=['POST'])
def guardar_archivo(nombre_examen):
    """Guardar cambios en un archivo del examen"""
    archivo = request.form.get('archivo')
    contenido = request.form.get('contenido')
    
    if not archivo or contenido is None:
        return jsonify({'error': 'Datos incompletos'}), 400
    
    examen_dir = os.path.join(gestor.examenes_dir, nombre_examen)
    archivo_path = os.path.join(examen_dir, archivo)
    
    try:
        # Crear backup del archivo original
        if os.path.exists(archivo_path):
            backup_path = archivo_path + '.backup'
            shutil.copy2(archivo_path, backup_path)
        
        # Guardar nuevo contenido
        with open(archivo_path, 'w', encoding='utf-8') as f:
            f.write(contenido)
        
        return jsonify({
            'success': True,
            'mensaje': f'Archivo {archivo} guardado exitosamente',
            'modificado': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        
    except Exception as e:
        return jsonify({'error': f'Error guardando archivo: {e}'}), 500

@app.route('/api/archivos/<nombre_examen>')
def api_archivos_examen(nombre_examen):
    """API para listar archivos del examen"""
    examen_dir = os.path.join(gestor.examenes_dir, nombre_examen)
    
    if not os.path.exists(examen_dir):
        return jsonify({'error': 'Examen no encontrado'}), 404
    
    archivos = []
    for archivo in os.listdir(examen_dir):
        if archivo.endswith('.py') or archivo.endswith('.json') or archivo.endswith('.md'):
            archivo_path = os.path.join(examen_dir, archivo)
            if os.path.isfile(archivo_path):
                archivos.append({
                    'nombre': archivo,
                    'tamaño': os.path.getsize(archivo_path),
                    'modificado': datetime.fromtimestamp(
                        os.path.getmtime(archivo_path)
                    ).strftime("%Y-%m-%d %H:%M:%S")
                })
    
    return jsonify({'archivos': archivos})