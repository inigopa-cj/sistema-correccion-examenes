# 🎓 Sistema de Corrección Automática de Exámenes de Programación
![PYTHON](https://img.shields.io/badge/Python-3.8+-blue.svg)
![FLASK](https://img.shields.io/badge/Flask-2.3+-green.svg)
![PYTEST](https://img.shields.io/badge/Pytest-Testing-orange.svg)
![LICENCE](https://img.shields.io/badge/License-CC_BY--NC--SA_4.0-lightgrey.svg)

Sistema completo para crear, corregir y visualizar exámenes de programación de manera automática. Diseñado específicamente para educadores que necesitan evaluar código Python de múltiples estudiantes de forma eficiente.

## ✨ Características Principales
### 🏗️ Creación de Exámenes
- Interfaz web intuitiva para crear nuevos exámenes
- Plantillas predefinidas con estructura de tests
- Configuración personalizable de cada examen

### 🧪 Sistema de Corrección
- Corrección automática mediante pytest
- Sistema de puntuación configurable por test
- Limpieza automática de resultados previos

### 📊 Visualización de Resultados
- Dashboard interactivo con gráficos y estadísticas
- Análisis por alumno y por función
- Exportación a CSV para análisis externos
- Comparativas entre estudiantes

### 🛠️ Herramientas Integradas
- Editor de código integrado en la web
- Syntax highlighting para Python
- Gestión de archivos del examen
- Seguimiento en tiempo real

### 🚀 Tecnologías Utilizadas
#### Backend
- Python 3.8+ - Lenguaje principal
- Flask - Framework web
- Pytest - Framework de testing
- Pandas - Análisis de datos
- Plotly - Gráficos interactivos

#### Frontend
- HTML5/CSS3 - Estructura y estilos
- Bootstrap 5 - Framework CSS
- JavaScript - Interactividad
- CodeMirror - Editor de código
- Font Awesome - Iconografía

#### Herramientas de Desarrollo
- JSON - Almacenamiento de resultados
- Subprocess - Ejecución de comandos
- Glob - Búsqueda de archivos
- Datetime - Gestión de tiempos

### 📋 Requisitos del Sistema
#### Software Requerido
- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Navegador web moderno

#### Dependencias Python
```txt
Flask==2.3.3
pandas==2.1.1
plotly==5.17.0
pytest==7.4.0
```

## 🛠️ Instalación y Configuración
### 1. Clonar o Descargar el Proyecto
```bash
# Si tienes el código en un repositorio
git clone <url-del-repositorio>
cd sistema-correccion-examenes

# O descarga los archivos y colócalos en una carpeta
```

### 2. Instalar Dependencias
```bash
pip install -r requirements.txt
```

### 3. Estructura de Carpetas
Asegúrate de tener esta estructura:

```text
sistema-correccion-examenes/
├── app.py                          # Aplicación principal Flask
├── templates/                  # Plantillas HTML
│   ├── static/
│       ├── css/                   # Estilos CSS
│       └── js/                    # JavaScript
├── requirements.txt                # Dependencias
├── examenes/                       # Carpeta de exámenes (se crea automáticamente)
└── scripts/                        # Scripts del sistema
    ├── crear_examen.py             # Script creación exámenes
    └── corregir_examen.py          # Script corrección masiva
```

### 4. Ejecutar la Aplicación
```bash
python app.py
```

En caso de querer arrancar el servidor en un puerto concreto: 

```bash
flask run -p <puerto>
```

### 5. Acceder al Sistema
Abre tu navegador y ve a:

```text
http://localhost:<puerto>
```
Puerto 5000 por defecto.

## 📖 Guía de Uso Completa
### 🆕 Crear un Nuevo Examen
#### Desde la Web

- Haz clic en "Crear Examen" en el navbar
- Completa el nombre (sin espacios) y descripción
- El sistema creará automáticamente la estructura

#### Estructura Creada

```text
examenes/TuExamen/
├── test_examen_dinamico.py    # Tests del examen
├── conftest.py                # Configuración de hooks de test
├── pytest_plugin.py           # Configuración de plugin de test
├── config_examen.json         # Configuración
├── examenes_alumnos/          # Donde poner archivos .py de alumnos
└── resultados/                # Resultados de correcciones
```

### ✏️ Configurar los Tests
#### Editar Tests

- Desde la página del examen, haz clic en "Editar Tests"
- Usa el editor integrado para modificar test_examen_dinamico.py
- Configura los marcadores @pytest.mark.puntos() para cada test

#### Ejemplo de Test

```python
@pytest.mark.puntos(1.0)
@pytest.mark.funcion('calcular_suma')
def test_suma_basica():
    resultado = calcular_suma(5, 3)
    assert resultado == 8
```

### 👥 Gestionar Alumnos
#### Recolectar Archivos

- Los alumnos envían sus archivos .py con las funciones implementadas
- Los archivos deben mantener los mismos nombres de función

#### Organizar Archivos

- Coloca todos los archivos .py de alumnos en examenes/TuExamen/examenes_alumnos/
- Ejemplo: examenes/MiExamen/examenes_alumnos/juan_perez.py

### ✅ Ejecutar Corrección
#### Desde la Web

- Ve a "Corregir" en el navbar
- Selecciona el examen y modo de corrección
- El sistema limpiará automáticamente resultados previos
- Se generarán archivos JSON con los resultados

#### Modos de Corrección

Pytest Detallado: Genera JSON completos con análisis por función

### 📊 Analizar Resultados
#### Dashboard Principal

- Estadísticas generales del examen
- Distribución de notas en gráfico interactivo
- Porcentajes de aprobados y promedios

#### Vista por Alumno

- Nota final y calificación
- Tests aprobados/fallidos
- Desglose por función evaluada

#### Análisis por Función

- Dificultad de cada función (alta/media/baja)
- Porcentaje de éxito por función
- Identificación de áreas problemáticas

## 🗂️ Estructura del Proyecto
```text
sistema-correccion-examenes/
├── 📁 examenes/                          # Carpeta principal de exámenes
│   ├── 📁 PrimerExamen/                  # Examen individual
│   │   ├── 📄 test_examen_dinamico.py    # Tests personalizados
│   │   ├── 📄 config_examen.json         # Configuración
│   │   ├── 📄 pytest_plugin.py           # Plugin de puntuación
│   │   ├── 📄 conftest.py               # Configuración pytest
│   │   ├── 📁 examenes_alumnos/         # Archivos de alumnos
│   │   │   ├── 📄 alumno1.py
│   │   │   ├── 📄 alumno2.py
│   │   │   └── ...
│   │   └── 📁 resultados/               # Resultados generados
│   │       ├── 📄 resultado_alumno1.json
│   │       ├── 📄 resultado_alumno2.json
│   │       ├── 📄 resumen_consolidado_*.json
│   │       └── 📄 resultados_detallados_*.csv
│   └── 📁 SegundoExamen/
│       └── ...
├── 📄 app.py                            # Aplicación Flask principal
├── 📁 templates/                    # Plantillas HTML
│   ├── 📄 base.html                 # Plantilla base
│   ├── 📄 index.html               # Página principal
│   ├── 📄 examen.html              # Vista de examen
│   ├── 📄 alumno.html              # Detalle de alumno
│   ├── 📄 editor.html              # Editor de código
│   ├── 📄 crear_examen.html        # Formulario creación
│   └── 📄 corregir_examen.html     # Formulario corrección
├── 📁 static/                      # Archivos estáticos
│   ├── 📁 css/
│   │   └── 📄 style.css            # Estilos personalizados
│   └── 📁 js/
│       └── 📄 script.js            # JavaScript interactivo
├── 📄 crear_examen.py                   # Script creación exámenes
├── 📄 corregir_examen.py                # Script corrección masiva
├── 📄 requirements.txt                  # Dependencias Python
└── 📁 scripts/                     # Scripts sistema
    ├── 📄 crear_examen.py                   # Script creación exámenes
    └── 📄 corregir_examen.py                # Script corrección masiva
```


## 🎯 Características Técnicas Avanzadas
### Sistema de Puntuación
- Puntos configurables por test con @pytest.mark.puntos(X.X)
- Agrupación por funciones con @pytest.mark.funcion('nombre_funcion')
- Cálculo automático de notas en escala 0-10
- Clasificación en Sobresaliente/Notable/Aprobado/Suspenso

### Plugins de Pytest
- Hooks personalizados para capturar resultados
- Generación automática de JSON estructurados
- Seguimiento en tiempo real de ejecución

### Gestión de Errores
- Timeout automático para tests largos
- Manejo de excepciones sin interrumpir corrección
- Logs detallados para debugging

## 📝 Licencia
Este proyecto está bajo la Licencia Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International.

### Puedes:
- ✅ Compartir — copiar y redistribuir el material en cualquier medio o formato

- ✅ Adaptar — remezclar, transformar y construir upon el material

### Bajo los siguientes términos:
- 📝 Atribución — Debes dar crédito apropiado, proporcionar un enlace a la licencia, e indicar si se hicieron cambios.

- 🚫 NoComercial — No puedes usar el material para fines comerciales.

- 🔄 CompartirIgual — Si remezclas, transformas o creas a partir del material, debes distribuir tu contribución bajo la misma licencia.

Texto completo de la licencia: https://creativecommons.org/licenses/by-nc-sa/4.0/deed.es

## 🤝 Contribuciones
Las contribuciones son bienvenidas. Por favor:

- Haz fork del proyecto
- Crea una rama para tu feature (git checkout -b feature/AmazingFeature)
- Commit tus cambios (git commit -m 'Add some AmazingFeature')
- Push a la rama (git push origin feature/AmazingFeature)
- Abre un Pull Request

## 🐛 Reportar Problemas
Si encuentras algún bug o tienes sugerencias:

- Revisa los issues existentes en GitHub
- Crea un nuevo issue con:
    - Descripción detallada del problema
    - Pasos para reproducirlo
    - Capturas de pantalla si es aplicable
    - Información de tu entorno (SO, versión de Python)
