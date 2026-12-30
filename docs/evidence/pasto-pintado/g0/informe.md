# G0 — primera muestra de pasto pintado

Fecha:2026-11-04. **Implementada y verificada; pintura y aspecto pendientes del
usuario.** [Alcance](../../../../plans/pasto-pintado.md). Experimento separado
de los blueprints de árboles, sin recetas de producción ni población de mundo.

![Mata7100 real en Godot](mata.png)

Cuatro semillas7100–7103, altura nominal.42 m (real~.37–.42 m), tres láminas
cruzadas dobladas en dos tramos: **12 triángulos y un material por mata**.
Atlas1254² RGBA con cuatro pinturas, original de ImageGen integrado congelado
sin retoque de píxeles. Referencia de paleta/pincelada del roble, no su anatomía.
[Prompt y procedencia](../../../../assets/pasto-pintado/v0.1.0/prompt.json).
La geometría usa regiones medidas sobre alfa, con raíz pintada en el suelo.
No se recorta el PNG ni se hornea iluminación o suelo en la textura.

En Godot:MASK.5, doble cara, rugosidad.95, mipmaps/filtro anisótropo y sombras.
Composición fija de96 matas (**1152 tris de pasto**) bajo el roble maduro3.0.0
aprobado5745 tris, importado sin modificar; suelo plano de diagnóstico.
Semilla de composición8123, radio3.3 m y separación radial mínima.75 m al tronco,
rotación/escala.8–1.15 reproducibles. No hay separación mínima entre matas:
algunas se superponen. Material de pasto compartido en la composición.

![Pasto bajo el roble en Godot](bajo-roble.png)

## Verificación y observaciones

**3 pruebas/20 checks correctos**:cuatro GLB repetidos byte por byte idénticos,
12 tris/un material, caras y UV exportadas reconstruidas, raíz geométrica enZ=0,
textura embebida exacta. Entradas estrictas, semillas, trabajo limitado a128
matas y medidas acotadas; pruebas de regiones, degeneración y determinismo.
Las fuentes/semillas/recursos están registrados en `summary.json`.

28 capturas reales Godot900²/MSAA4:seis vistas por mata(24), cuatro variantes
juntas y tres tomas de contexto. Todas inspeccionadas en láminas; mata7100 y
contexto cercano originales. El detalle de contexto recorta intencionalmente
la copa; la toma completa muestra escala del roble y del pasto.

Se leen matas compactas de hojas relativamente anchas, con variación leve y
color oliva/salvia coherente con la dirección elegida. Vista cenital muestra
claramente los tres planos en forma de estrella; no se oculta esta limitación.
Hay repetición entre matas, sombras marcadas y pérdida de detalle a distancia.
Es una primera muestra de hierba en matas, no una alfombra continua de pasto ni
una representación botánica calibrada. Debe valorarse anchura de hoja, tamaño,
saturación y densidad antes de extender la familia.

La escena guardada también carga con salida0, pero el cierre automático de
Godot muestra avisos de recursos/RID aún en uso, tanto headless como gráfico;
se conservan los logs `scene-load*.log`. No se presenta como un visor sin avisos
de cierre. Las28 capturas y auditorías de GLB anteriores pasan por separado.

Sin viento, LOD, colisiones, MultiMesh, biome/terreno procedural ni benchmark.
El conteo bajo no demuestra rendimiento con miles de matas ni coste de alfa.
Las primeras salidas se conservan en `g0-muestra-01/02/03`:el auditor inicialmente
no aplicaba el valor predeterminado.5 de glTF y el montaje de la galería falló
por nombres de captura con semillas decimales de Godot. Corregidos en la entrega
final `g0-muestra-04/`; los fallos no se cuentan como validaciones correctas.

## Entrega y reproducción

Galería:`artifacts/pasto-pintado/g0-muestra-04/index.html`.
Cuatro modelos:`tufts/7100/tree.glb` y `tree.blend`, análogos7101–7103.
Proyecto Godot autocontenido:`godot/`, escena estática `sample.tscn` con roble y
composición. CLI de muestra independiente; no se añadió un nuevo tipo blueprint.

```sh
python3 scripts/prepare_grass_sample.py --output artifacts/pasto-pintado/mi-g0 --stage generate
python3 scripts/prepare_grass_sample.py --output artifacts/pasto-pintado/mi-g0 --stage review
PYTHONPATH=src python3 -m unittest discover -s tests -p test_grass_sample.py -v
```

Destinos nuevos; generación120 s y revisión180 s por subproceso. Blender/Godot
fuera del sandbox si bloquea audio/escritorio. El contexto necesita el GLB
aprobado de `artifacts/roble-central/familia-01/trees/maduro-3100/tree.glb`;
se comprueba su hash contra la aceptación de familia y puede regenerarse con
roble3.0.0 y su preset3100. PNG, fuentes y evidencia seleccionada versionables;
modelos, capturas completas y cachés solo en artifacts, ignorados por Git.
