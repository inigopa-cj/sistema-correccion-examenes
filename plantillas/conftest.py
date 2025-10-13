# examenes/Primero/conftest.py

"""
Archivo de configuración de pytest - se ejecuta automáticamente
"""

import pytest

# Importar el plugin
from pytest_plugin import puntuacion_plugin

# Registrar el plugin
def pytest_configure(config):
    """Registrar nuestro plugin personalizado"""
    print("🔧 pytest_configure: Registrando plugin de puntuación")
    config.pluginmanager.register(puntuacion_plugin, "puntuacion_plugin")

def pytest_unconfigure(config):
    """Limpiar al final"""
    print("🔧 pytest_unconfigure: Finalizando plugin")