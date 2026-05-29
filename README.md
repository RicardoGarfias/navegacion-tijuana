# Navegación Tijuana — Ejecución del proyecto

## Requisitos
- Python instalado en Windows
- Ejecutar desde la carpeta raíz del proyecto:
  `C:\Users\juang\OneDrive\Desktop\UABC\PATRONES DE COMPORTAMIENTO\PC-PROY-GARFIAS\navegacion_tijuana`
- Instalar la dependencia:
  ```powershell
  python -m pip install folium
  ```

## Cómo correr los bloques en orden
Ejecuta cada bloque desde la raíz del proyecto:
```powershell
python src/bloque1_grafo_tijuana.py
python src/bloque2_dijkstra.py
python src/bloque3_rutas.py
python src/bloque4_desviaciones.py
python src/bloque5_calles_cerradas.py
python src/bloque6_visualizacion.py
```

## Resultado esperado
- El bloque 6 genera un mapa interactivo en HTML.
- Archivo generado:
  - `output/visualizacion_rutas_tijuana.html`

> Si no abre desde `output/`, busca también `visualizacion_rutas_tijuana.html` en la raíz del proyecto.

## Ejecución automática
Puedes usar el script de PowerShell desde la carpeta raíz:
```powershell
.\run_project.ps1
```

Si PowerShell bloquea el script, ejecuta primero:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## Cómo abrir el mapa
Desde PowerShell en la carpeta raíz:
```powershell
Start-Process .\output\visualizacion_rutas_tijuana.html
```

## Verificar carpeta correcta
Desde PowerShell:
```powershell
pwd
```
Debe mostrar el camino hacia `...\navegacion_tijuana`.

## Nota
El proyecto ya está listo. Solo falta ejecutar los bloques en orden y abrir el archivo HTML generado para ver el mapa de Tijuana.
