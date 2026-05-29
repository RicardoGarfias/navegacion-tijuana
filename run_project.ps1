# Ejecuta todo el proyecto desde la carpeta raíz de navegacion_tijuana
Set-Location "$PSScriptRoot"

Write-Host 'Instalando folium...'
python -m pip install folium

Write-Host 'Ejecutando bloque 1...'
python src/bloque1_grafo_tijuana.py

Write-Host 'Ejecutando bloque 2...'
python src/bloque2_dijkstra.py

Write-Host 'Ejecutando bloque 3...'
python src/bloque3_rutas.py

Write-Host 'Ejecutando bloque 4...'
python src/bloque4_desviaciones.py

Write-Host 'Ejecutando bloque 5...'
python src/bloque5_calles_cerradas.py

Write-Host 'Ejecutando bloque 6...'
python src/bloque6_visualizacion.py

Write-Host 'Mapa generado en:'
Write-Host "$PSScriptRoot\output\visualizacion_rutas_tijuana.html"
