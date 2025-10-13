# examenes/Primero/test_examen_dinamico.py

"""
TESTS DINÁMICOS DEL EXAMEN
"""

import pytest
import os
import importlib.util
import sys

# Importar el plugin
from pytest_plugin import puntuacion_plugin

# =============================================================================
# CONFIGURACIÓN DE FUNCIONES
# =============================================================================

calcular_operaciones = None
procesar_texto = None  
manipular_colecciones = None

def cargar_funciones_alumno(modulo_alumno):
    """Cargar funciones desde el módulo del alumno"""
    global calcular_operaciones, procesar_texto, manipular_colecciones
    
    funciones_requeridas = {
        'calcular_operaciones': 'calcular_operaciones',
        'procesar_texto': 'procesar_texto',
        'manipular_colecciones': 'manipular_colecciones'
    }
    
    for nombre_global, nombre_modulo in funciones_requeridas.items():
        try:
            funcion = getattr(modulo_alumno, nombre_modulo)
            globals()[nombre_global] = funcion
            print(f"✅ Cargada: {nombre_modulo}")
        except AttributeError:
            def funcion_dummy(*args, **kwargs):
                pytest.fail(f"Función {nombre_modulo} no implementada")
            globals()[nombre_global] = funcion_dummy

# =============================================================================
# FIXTURE PRINCIPAL
# =============================================================================

@pytest.fixture(scope="session", autouse=True)
def configurar_alumno_globalmente():
    """Configurar las funciones del alumno antes de cualquier test"""
    alumno_path = os.environ.get('ALUMNO_PATH')
    print(f"🎯 Configurando alumno: {alumno_path}")
    
    if alumno_path and os.path.exists(alumno_path):
        # Configurar información del alumno en el plugin
        from datetime import datetime
        puntuacion_plugin.alumno_info = {
            'archivo': os.path.basename(alumno_path),
            'timestamp': datetime.now().isoformat(),
            'ruta_completa': os.path.abspath(alumno_path)
        }
        
        try:
            # Cargar módulo del alumno
            nombre_modulo = f"alumno_{os.path.basename(alumno_path).replace('.py', '')}"
            spec = importlib.util.spec_from_file_location(nombre_modulo, alumno_path)
            modulo_alumno = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(modulo_alumno)
            
            # Cargar funciones del alumno
            cargar_funciones_alumno(modulo_alumno)
            print("✅ Alumno configurado correctamente")
            
        except Exception as e:
            print(f"❌ Error cargando módulo: {e}")
            pytest.fail(f"No se pudo cargar el módulo del alumno: {e}")
    else:
        pytest.fail("No se especificó archivo de alumno. Use ALUMNO_PATH")

# =============================================================================
# TESTS
# =============================================================================

class TestFuncion1:
    
    @pytest.mark.puntos(1.0)
    @pytest.mark.funcion('calcular_operaciones')
    def test_suma_resta(self):
        """Test suma y resta básicas - 1.0 puntos"""
        resultado = calcular_operaciones(10, 3)
        assert resultado['suma'] == 13
        assert resultado['resta'] == 7
    
    @pytest.mark.puntos(0.5)
    @pytest.mark.funcion('calcular_operaciones')
    def test_multiplicacion(self):
        """Test multiplicación - 0.5 puntos"""
        resultado = calcular_operaciones(5, 4)
        assert resultado['multiplicacion'] == 20
    
    @pytest.mark.puntos(0.5)
    @pytest.mark.funcion('calcular_operaciones')
    def test_division(self):
        """Test división - 0.5 puntos"""
        resultado = calcular_operaciones(8, 2)
        assert resultado['division'] == 4.0

class TestFuncion2:
    
    @pytest.mark.puntos(1.0)
    @pytest.mark.funcion('procesar_texto')
    def test_longitud_palabras(self):
        """Test longitud y conteo de palabras - 1.0 puntos"""
        resultado = procesar_texto("Hola Mundo Python")
        assert resultado['longitud'] == 17
        assert resultado['palabras'] == 3
    
    @pytest.mark.puntos(1.0)
    @pytest.mark.funcion('procesar_texto')
    def test_transformaciones(self):
        """Test conversiones de texto - 1.0 puntos"""
        resultado = procesar_texto("Texto Ejemplo")
        assert resultado['mayusculas'] == "TEXTO EJEMPLO"
        assert resultado['minusculas'] == "texto ejemplo"

class TestFuncion3:
    
    @pytest.mark.puntos(1.5)
    @pytest.mark.funcion('manipular_colecciones')
    def test_operaciones_basicas(self):
        """Test operaciones básicas con listas - 1.5 puntos"""
        numeros = [3, 1, 4, 1, 5, 9, 2]
        resultado = manipular_colecciones(numeros)
        lista_ordenada, maximo, minimo, promedio, sin_duplicados = resultado
        
        assert lista_ordenada == [1, 1, 2, 3, 4, 5, 9]
        assert maximo == 9
        assert minimo == 1

class TestDocumentacion:
    
    @pytest.mark.puntos(0.5)
    @pytest.mark.funcion('calcular_operaciones')
    def test_docstring_funcion1(self):
        """Verificar docstring de calcular_operaciones - 0.5 puntos"""
        assert calcular_operaciones.__doc__ is not None
        assert len(calcular_operaciones.__doc__.strip()) > 20
    
    @pytest.mark.puntos(0.5)
    @pytest.mark.funcion('procesar_texto')
    def test_docstring_funcion2(self):
        """Verificar docstring de procesar_texto - 0.5 puntos"""
        assert procesar_texto.__doc__ is not None
        assert len(procesar_texto.__doc__.strip()) > 20
    
    @pytest.mark.puntos(0.5)
    @pytest.mark.funcion('manipular_colecciones')
    def test_docstring_funcion3(self):
        """Verificar docstring de manipular_colecciones - 0.5 puntos"""
        assert manipular_colecciones.__doc__ is not None
        assert len(manipular_colecciones.__doc__.strip()) > 20

print("🔧 test_examen_dinamico.py cargado - listo para tests")