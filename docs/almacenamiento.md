# Almacenamiento local

El código, los presets, los atlas fuente y la evidencia compacta siguen en Git.
Esta estación usa el Toshiba externo para GLB, archivos Blender, proyectos Godot
de revisión, capturas, repeticiones y lotes. Las carpetas de salida son locales
e ignoradas. Un disco externo con una sola copia sigue necesitando respaldo
para todo material irreemplazable.

## Comprobar antes de generar

```sh
findmnt -n -o SOURCE,UUID,FSTYPE,TARGET -T artifacts/produccion
df -h artifacts/produccion
```

En esta estación el UUID es `7C1A75141A74CCA0` y el punto de montaje es
`/run/media/tao/TOSHIBA EXT`. Usar `artifacts/produccion/<nombre-nuevo>` como
destino. Si falta el disco, volver a conectarlo antes de acceder a los modelos.
No reemplazar enlaces rotos por directorios vacíos. Cerrar Godot, Blender y
los procesos de escritura antes de desmontar el dispositivo.

## Vincular una copia nueva del repositorio

En un equipo diferente se puede usar una carpeta local en `artifacts/produccion`.
Para volver a enlazar el disco en esta estación, ejecutar desde la raíz y
solo si los destinos locales no existen. Los enlaces históricos mantienen
las rutas usadas por los informes y las galerías.

```sh
disco="/run/media/tao/TOSHIBA EXT"
base="$disco/procedural-arboles"
test "$(findmnt -no UUID -T "$disco")" = 7C1A75141A74CCA0 || exit 1
mkdir -p artifacts
ln -sT "$base/resultados" artifacts/produccion
ln -sT "$base/resultados/validacion-consolidacion" artifacts/consolidacion
for ruta in "$base"/historico/*; do
    ln -sT "$ruta" "artifacts/$(basename "$ruta")"
done
```

Los verificadores que necesitan temporales rápidos pueden trabajar en un
directorio temporal en RAM con espacio suficiente. Copiar la entrega al
Toshiba, verificarla y mantener rutas relativas para navegar por las galerías.

## Migración del 2026-12-29

Se trasladaron 35 carpetas históricas con 45 099 archivos, 11 763 directorios
y nueve enlaces. El inventario de 29 392 587 992 bytes de contenido se cotejó
por ruta, tipo, tamaño, destino de enlaces y SHA-256 de cada archivo. Tras
volver a leer el SSD y comprobar los enlaces y los 13 GLB de referencia, se
borraron los originales locales. Se recuperaron 27,5 GiB de espacio asignado.
El inventario inicial queda en el Toshiba fuera de la carpeta histórica,
en `procedural-arboles/inventario-historico-20261229.json`, con SHA-256
`a20f1ce73bfa2180fbf8e36c229cfe2c8e05a9949d4195fd1957c36523bd9909`.
Cinco enlaces internos de oak-growth conservan rutas absolutas de esta
estación. Al cambiar la ubicación del repositorio hay que adaptar esas rutas.

Los diagnósticos nuevos de `artifacts/consolidacion` se verificaron y
trasladaron por separado a `resultados/validacion-consolidacion`.
La entrega de robles vigente para revisión está en `resultados/consolidacion-02`.
El primer ensayo en `consolidacion-01` conserva las vistas lejanas fallidas
del centenario y la muestra válida de pasto.
