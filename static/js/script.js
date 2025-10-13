// static/js/script.js

/**
 * Funcionalidades JavaScript para el Visualizador de Resultados
 */

document.addEventListener('DOMContentLoaded', function() {
    // Mejorar la interactividad de las tablas
    mejorarTablas();
    
    // Añadir tooltips a los elementos
    inicializarTooltips();
    
    // Animaciones para las tarjetas
    inicializarAnimaciones();
    
    // Funcionalidad de búsqueda en tablas
    inicializarBusqueda();
});

function mejorarTablas() {
    // Añadir zebra striping y hover effects a las tablas
    const tablas = document.querySelectorAll('table');
    tablas.forEach(tabla => {
        tabla.classList.add('table-striped', 'table-hover');
        
        // Añadir número de fila automáticamente
        const filasCuerpo = tabla.querySelectorAll('tbody tr');
        filasCuerpo.forEach((fila, index) => {
            const primeraCelda = fila.querySelector('td:first-child');
            if (primeraCelda && !primeraCelda.textContent.trim()) {
                primeraCelda.textContent = index + 1;
            }
        });
    });
}

function inicializarTooltips() {
    // Inicializar tooltips de Bootstrap
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    const tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Añadir tooltips a los badges de calificación
    const badgesCalificacion = document.querySelectorAll('.badge');
    badgesCalificacion.forEach(badge => {
        if (badge.textContent.includes('SOBRESALIENTE') || 
            badge.textContent.includes('NOTABLE') || 
            badge.textContent.includes('APROBADO') || 
            badge.textContent.includes('SUSPENSO')) {
            badge.setAttribute('data-bs-toggle', 'tooltip');
            badge.setAttribute('title', getDescripcionCalificacion(badge.textContent));
        }
    });
}

function getDescripcionCalificacion(calificacion) {
    const descripciones = {
        'SOBRESALIENTE': 'Excelente rendimiento (9.0-10.0)',
        'NOTABLE': 'Buen rendimiento (7.0-8.9)',
        'APROBADO': 'Rendimiento suficiente (5.0-6.9)',
        'SUSPENSO': 'Necesita mejorar (0.0-4.9)'
    };
    return descripciones[calificacion] || 'Sin descripción disponible';
}

function inicializarAnimaciones() {
    // Animación de entrada para las tarjetas
    const tarjetas = document.querySelectorAll('.card');
    tarjetas.forEach((tarjeta, index) => {
        tarjeta.style.opacity = '0';
        tarjeta.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            tarjeta.style.transition = 'all 0.5s ease';
            tarjeta.style.opacity = '1';
            tarjeta.style.transform = 'translateY(0)';
        }, index * 100);
    });
    
    // Efecto hover mejorado para las tarjetas
    tarjetas.forEach(tarjeta => {
        tarjeta.addEventListener('mouseenter', function() {
            this.style.boxShadow = '0 8px 25px rgba(0,0,0,0.15)';
            this.style.transform = 'translateY(-5px)';
        });
        
        tarjeta.addEventListener('mouseleave', function() {
            this.style.boxShadow = '';
            this.style.transform = 'translateY(0)';
        });
    });
}

function inicializarBusqueda() {
    // Añadir funcionalidad de búsqueda a las tablas
    const tablasConBusqueda = document.querySelectorAll('table');
    
    tablasConBusqueda.forEach(tabla => {
        // Crear input de búsqueda si no existe
        if (!tabla.previousElementSibling || !tabla.previousElementSibling.classList.contains('search-container')) {
            const searchContainer = document.createElement('div');
            searchContainer.className = 'search-container mb-3';
            searchContainer.innerHTML = `
                <div class="input-group">
                    <span class="input-group-text">
                        <i class="fas fa-search"></i>
                    </span>
                    <input type="text" class="form-control search-input" 
                           placeholder="Buscar alumno...">
                    <button class="btn btn-outline-secondary clear-search" type="button">
                        <i class="fas fa-times"></i>
                    </button>
                </div>
            `;
            
            tabla.parentNode.insertBefore(searchContainer, tabla);
            
            // Configurar eventos de búsqueda
            const searchInput = searchContainer.querySelector('.search-input');
            const clearButton = searchContainer.querySelector('.clear-search');
            
            searchInput.addEventListener('input', function() {
                filtrarTabla(tabla, this.value);
            });
            
            clearButton.addEventListener('click', function() {
                searchInput.value = '';
                filtrarTabla(tabla, '');
                searchInput.focus();
            });
        }
    });
}

function filtrarTabla(tabla, texto) {
    const filas = tabla.querySelectorAll('tbody tr');
    const textoLower = texto.toLowerCase();
    
    filas.forEach(fila => {
        const textoFila = fila.textContent.toLowerCase();
        if (textoFila.includes(textoLower)) {
            fila.style.display = '';
        } else {
            fila.style.display = 'none';
        }
    });
    
    // Actualizar números de fila
    const filasVisibles = Array.from(filas).filter(fila => fila.style.display !== 'none');
    filasVisibles.forEach((fila, index) => {
        const primeraCelda = fila.querySelector('td:first-child');
        if (primeraCelda) {
            primeraCelda.textContent = index + 1;
        }
    });
}

// Funciones utilitarias adicionales
function exportarDatos(formato = 'csv') {
    // Función para exportar datos (podría expandirse)
    console.log(`Exportando datos en formato: ${formato}`);
    // Aquí se podría implementar la lógica de exportación adicional
}

function generarReporteDetallado(alumnoId) {
    // Función para generar reportes detallados
    console.log(`Generando reporte para alumno: ${alumnoId}`);
}

// Manejo de errores global
window.addEventListener('error', function(e) {
    console.error('Error en la aplicación:', e.error);
});

// Mejoras para los gráficos de Plotly
function configurarGraficos() {
    // Configuración global para los gráficos de Plotly
    if (typeof Plotly !== 'undefined') {
        Plotly.setPlotConfig({
            modeBarButtonsToRemove: ['lasso2d', 'select2d'],
            displaylogo: false,
            responsive: true
        });
    }
}

// Llamar a la configuración de gráficos cuando esté disponible
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', configurarGraficos);
} else {
    configurarGraficos();
}