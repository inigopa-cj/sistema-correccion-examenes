# examenes/Primero/pytest_plugin.py

import pytest
import os
import json
from datetime import datetime
from collections import defaultdict

class PuntuacionPlugin:
    """Plugin de pytest para calcular y guardar puntuaciones"""
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        self.total_obtenido = 0.0
        self.total_maximo = 0.0
        self.tests_pasados = 0
        self.tests_totales = 0
        self.alumno_info = {}
        self.desglose_funciones = defaultdict(lambda: {
            'obtenido': 0.0,
            'maximo': 0.0,
            'tests': []
        })
    
    def pytest_runtest_makereport(self, item, call):
        """Hook para procesar resultados de tests"""
        if call.when == "call":
            puntos_marker = item.get_closest_marker("puntos")
            funcion_marker = item.get_closest_marker("funcion")
            
            if puntos_marker and funcion_marker:
                puntos = puntos_marker.args[0]
                funcion_nombre = funcion_marker.args[0]
                
                print(f"📊 PLUGIN: Procesando {item.name} - {puntos} pts")
                
                self.tests_totales += 1
                self.total_maximo += puntos
                
                funcion_data = self.desglose_funciones[funcion_nombre]
                funcion_data['maximo'] += puntos
                
                test_info = {
                    'nombre': item.name,
                    'descripcion': item.function.__doc__ or item.name,
                    'puntos_maximos': puntos,
                    'puntos_obtenidos': 0.0,
                    'estado': 'fallido'
                }
                
                if call.excinfo is None:
                    self.total_obtenido += puntos
                    self.tests_pasados += 1
                    funcion_data['obtenido'] += puntos
                    test_info['puntos_obtenidos'] = puntos
                    test_info['estado'] = 'aprobado'
                    print(f"✅ PLUGIN: Test APROBADO - {item.name}")
                
                funcion_data['tests'].append(test_info)
    
    def pytest_sessionfinish(self, session, exitstatus):
        """Hook para guardar resultados al final"""
        print(f"\n🎯 PLUGIN: pytest_sessionfinish ejecutado")
        print(f"   Tests totales: {self.tests_totales}")
        
        if self.tests_totales > 0:
            self.guardar_resultados()
    
    def guardar_resultados(self):
        """Guardar resultados en archivo JSON"""
        print(f"💾 PLUGIN: guardar_resultados()")
        
        # Calcular puntuación
        if self.total_maximo > 0:
            puntuacion_10 = (self.total_obtenido / self.total_maximo) * 10.0
        else:
            puntuacion_10 = 0.0
        
        # Calificar
        if puntuacion_10 >= 9.0: calificacion = "SOBRESALIENTE"
        elif puntuacion_10 >= 7.0: calificacion = "NOTABLE"  
        elif puntuacion_10 >= 5.0: calificacion = "APROBADO"
        else: calificacion = "SUSPENSO"
        
        # Preparar datos para JSON
        resultado_completo = {
            'alumno_info': self.alumno_info,
            'resumen': {
                'puntuacion_total': self.total_obtenido,
                'puntuacion_maxima': self.total_maximo,
                'puntuacion_escala_10': round(puntuacion_10, 2),
                'calificacion': calificacion,
                'tests_pasados': self.tests_pasados,
                'tests_totales': self.tests_totales,
                'porcentaje_aprobado': round((self.tests_pasados / self.tests_totales) * 100, 2) if self.tests_totales > 0 else 0
            },
            'desglose_funciones': dict(self.desglose_funciones)
        }
        
        try:
            resultados_dir = "resultados"
            os.makedirs(resultados_dir, exist_ok=True)
            
            archivo_alumno = self.alumno_info.get('archivo', 'desconocido').replace('.py', '')
            resultado_file = os.path.join(resultados_dir, f"resultado_{archivo_alumno}.json")
            
            with open(resultado_file, 'w', encoding='utf-8') as f:
                json.dump(resultado_completo, f, indent=2, ensure_ascii=False)
            
            print(f"✅ PLUGIN: JSON GUARDADO: {resultado_file}")
            print(f"🎯 Puntuación: {puntuacion_10:.1f}/10.0 - {calificacion}")
            
            return True
            
        except Exception as e:
            print(f"❌ PLUGIN ERROR: {e}")
            return False

# Instancia global del plugin
puntuacion_plugin = PuntuacionPlugin()