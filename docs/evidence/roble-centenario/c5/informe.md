# C5 — pintura envejecida sobre el centenario C4

Fecha:2026-11-04. **Implementado y verificado técnicamente; pintura integrada aprobada.**
[Aceptación de pintura y solicitud de moderar fatiga](user-acceptance.json).
La copa requiere la revisión C6; no hay aprobación global de su fatiga. [Pintura aprobada y autorización](../pintura-01/user-acceptance.json).
El usuario confirmó expresamente **3.4.0** como base. La variante **3.4.1**
conserva su geometría completa y aplica la nueva pintura;3.4.0 sigue disponible.
La petición autoriza aplicar directamente esta pintura al árbol completo C4.

![Pintura anterior arriba; nueva abajo](comparison.jpg)

## Resultado

Contrato1.9 y componentes C4 idénticos. Misma madera, distribución, vértices,
normales, UV y triángulos en GLB;264 grupos/792 láminas cruzadas y dos materiales.
Semillas explícitas:estructura3100–3103/distribución17/pintura2718.

| Semilla | Triángulos totales | Materiales |
|---|---:|---:|
|3100|6102|2|
|3101|6688|2|
|3102|5843|2|
|3103|5977|2|

Nueva fuente `assets/roble-centenario/v0.1.0/source-foliage.png`:PNG aprobado,
generado antes mediante `image_gen.imagegen`; no se generó otra imagen en C5.
Atlas2000×2000 horneado con las ocho plantillas/24 proyecciones históricas,
Cycles CPU/8 muestras/seed2718, emisión sin luces. Se sustituye el color y se
conserva exactamente el alfa histórico para mantener contorno y contactos.
Donde el alfa de la propuesta difiere, se mezcla color histórico de respaldo,
evitando introducir negro opaco en el borde. Corteza y plantillas intactas.

La propuesta contiene verdes oliva/salvia menos saturados y pequeñas manchas
pardas/bordes ocres. El cambio se aprecia suavemente en Godot; las marcas de
desgaste pierden lectura a distancia y la iluminación sigue aclarando las hojas.
Se conservan los huecos, brazos desnudos, cruces y cantos de láminas de C4.
No se atribuyen mejoras de naturalidad, FPS o rendimiento.

Galería local:`artifacts/roble-centenario/c5-pintura-02/index.html`.
GLB y fuente Blender por ejemplar:
`artifacts/roble-centenario/c5-pintura-02/trees/centenario-3100/tree.glb`
y `tree.blend` (análogos3101–3103). Texturas embebidas, GLB autocontenido.

## Verificación y límites

- 30 checks de cierre:cuatro GLB repetidos byte por byte idénticos, geometría y
 colocación exactas frente a C4, hashes de entradas/fuentes/recursos embebidos,
 dos materiales y presupuesto, alfa atlas exacto y color distinto.
- Auditoría de exportación por árbol:contactos pintados opacos, uniones, materiales,
 triángulos, mallas/UV y recursos resueltos. Detalle en `summary.json`.
- 381 pruebas correctas/81 archivos, incluidas tres de pintura:identidad geométrica
 en cuatro semillas, rechazos de catálogos/rutas/hash y alfa/color/aprobación.
 Una prueba API falló dentro del sandbox por prohibición de sockets loopback;
 se repitió fuera correctamente. Prueba final de pintura repetida después de
 corregir los bordes; éxito. Logs iniciales conservados en artifacts.
- Rehorneado final en destino nuevo:RGBA idéntico al atlas congelado. Cero píxeles
 casi negros (RGB máximo<12) entre los946702 píxeles con alfa≥128.
- Piloto histórico3.4.0 regenerado:GLB idéntico a la referencia anterior.

120 capturas reales Godot:92 nuevas(23 por árbol) y28 de3.4.0 con cámaras y luces
idénticas por pareja.92 finales inspeccionadas como miniaturas en las cuatro
láminas de vistas; frente del piloto también en resolución900×900. Las28 de
referencia se inspeccionaron en las cuatro comparaciones del primer ensayo y
se verifican RGBA idénticas en la entrega final.
Protocolo:MSAA4, mipmaps, filtrado anisótropo, recorte alfa.5, doble cara,
varios ángulos, tres distancias, fondos, luz alternativa, sombras y madera sola.
No se inspecciona cada captura a resolución nativa ni se certifica ausencia de
halos a todas las distancias/movimientos. Sin viento, LOD ni benchmark.

Intentos conservados:`c5-pintura-01/` contiene el primer atlas/GLB y comparación,
la exportación fallida por dependencia `jsonschema` en Blender y el fallo de
audio al cerrar el primer horneado dentro del sandbox. El adaptador comparte
ahora un módulo de recursos sin esa dependencia. Un segundo horneado corrige
los1409 píxeles casi negros del primer atlas (0,149 % de los opacos).
La entrega final y evidencia son exclusivamente `c5-pintura-02/`.

## Reproducción

Destinos nuevos; generación≤120 s y revisión/pruebas≤180 s por subproceso.
Blender/Godot y pruebas API fuera del sandbox si bloquea audio/escritorio/sockets.
Los recursos fuente y el PNG final están congelados con hashes en su manifiesto;
no es necesario volver a consultar un modelo para reproducir los árboles.

```sh
PYTHONPATH=src python3 -m treegen plan-blueprints blueprints/roble_copa_ancha/3.4.1.json --request configs/language/roble-centenario-pintura-v1.json --output artifacts/roble-centenario/mi-c5/plan
PYTHONPATH=src python3 -m treegen generate-blueprint-plan artifacts/roble-centenario/mi-c5/plan --output artifacts/roble-centenario/mi-c5/trees
PYTHONPATH=src python3 -m treegen generate-blueprint-plan artifacts/roble-centenario/mi-c5/plan --output artifacts/roble-centenario/mi-c5/repeat
python3 scripts/verify_oak_centenarian_paint.py --output artifacts/roble-centenario/mi-c5 --stage audit
python3 scripts/verify_oak_centenarian_paint.py --output artifacts/roble-centenario/mi-c5 --stage review
python3 scripts/run_tests_bounded.py --output artifacts/roble-centenario/mi-c5/tests
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/3.4.0.json --instance presets/blueprints/roble-centenario-fatiga/centenario-3100.json --output artifacts/roble-centenario/mi-c5/regression-340 --no-render
```

La comparación necesita `artifacts/roble-centenario/c4-fatiga-01/` o `--baseline`;
reconstruir C4 según [su informe](../c4/informe.md) si falta. Para comprobar el
horneado del atlas sin sobrescribir el congelado:

```sh
timeout 120 /home/tao/repos/blender/.tools/blender-5.2.1-linux-x64/blender --background --factory-startup --python blender/bake_centenarian_paint.py -- --output artifacts/roble-centenario/mi-c5/rebake.png
```

Comparar píxeles RGBA; los metadatos PNG de fecha pueden diferir. Git conserva
solo fuentes, texturas y evidencia seleccionada. GLB/blend/capturas completas y
logs quedan regenerables. Pintura integrada aprobada; moderación de fatiga solicitada para C6.
