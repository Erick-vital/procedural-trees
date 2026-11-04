# C2 — rama centenaria con follaje sobre madera bare aprobada

Fecha:2026-11-04. **Implementada, verificada y aprobada por el usuario**
([aceptación C2](user-acceptance.json),2026-11-04). El usuario autoriza continuar sobre las maderas `bare` aprobadas.
[Aceptación C1](../c1/user-acceptance.json). Las variantes `scaffold` siguen
como diagnóstico histórico; no forman parte de la muestra ni de los assets finales.

## Muestra

Rama3100/`p:0` con toda su descendencia: **18 ejes de madera**, sin recortar,
engrosar ni mover ramas. Madera del preset centenario O5/0.5.0 de15 m.
Semillas:estructura3100/distribución17/pintura2718. Conserva los atlas aprobados
de corteza0.2.0 y follaje0.3.0 y sus raíces pintadas opacas.

- Madera de la rama: **546 triángulos**.
- Follaje: **42 grupos/126 láminas cruzadas/252 triángulos**.
- Muestra completa: **798 triángulos y dos materiales**.
- Árbol sin hojas de referencia:4281 tris, idéntico al `bare` aprobado C1.

![Rama completa con follaje en Godot](perspective.png)

[Madera y follaje con cámaras idénticas](comparison.jpg),
[todas las vistas del follaje](painted-all.jpg), [fondos y distancias](appearance.jpg).
Galería local:`artifacts/roble-centenario/c2-rama-01/index.html`.
GLB:`artifacts/roble-centenario/c2-rama-01/painted/tree.glb`.

## Algoritmo y alcance

Contrato independiente `oak-centenarian-sample-0.1.0`, parámetros cerrados en
`configs/oak-foliage/centenarian-sample-v1.json`. Adaptación separada de J3:
264 grupos globales reservados,span/H.16, profundidad recuperada y marcos
inclinados fijos. Cada eje real tiene al menos un grupo distal cerca de t.91;
el resto se reparte por longitud útil/vigor, máximo12 grupos y32 candidatos
por eje. No hay filtro radial que excluya ejes interiores o cortos.

Se planifican los264 grupos del ejemplar para dar a la muestra un cupo coherente
con el futuro árbol; solo se exportan los42 de `p:0` y su madera completa.
La planificación de las otras ramas no implica integración/exportación visual
de la copa entera. No se crean recetas de producción ni se cambian algoritmos
o recetas joven/maduro históricos.

Presupuesto de familia:5415 madera+1584 follaje=6999 máximo. Cuatro controles
planificados, sobre las mismas maderas C1 aprobadas:

| Semilla | Madera | Follaje reservado | Total proyectado |
|---|---:|---:|---:|
|3100|4281|1584|5865|
|3101|4867|1584|6451|
|3102|4022|1584|5606|
|3103|4156|1584|5740|

Estos totales son proyecciones; solo la rama piloto está exportada con follaje.
La planificación cubre126/152/114/118 ejes respectivamente, pero no certifica
plenitud artística ni contactos de una copa completa aún no exportada.

## Verificación

**23 checks de exportación y17 de cierre correctos**, incluidos:

- Cuatro variantes(`reference`,`bare`,`painted`,`foliage`) repetidas con GLB
  byte por byte idénticos; estructura y distribución también idénticas.
- Madera de la muestra exacta con/sin follaje en posiciones/normales/UV float32;
  todas sus caras pertenecen al `bare` completo aprobado, cuya identidad se
  comprueba contra el hash registrado en la aceptación C1.
- PNG embebidos exactos, dos materiales doble cara, follaje MASK.5, conteos y
  contactos con raíz pintada opaca correctos en el GLB. Máximo error de contacto
  **.000672 mm**(6.713e-7 m), inferior a.01 mm.
- Uniones de madera pasan auditoría; se mantienen por solapamiento, no soldadas.
- Entradas estrictas, reservas de los cuatro controles y fuentes verificadas.

**9 pruebas correctas**:cuatro nuevas de madera íntegra/cobertura, presupuesto,
inmutabilidad/semillas y rechazos; cinco de regresión J3. Logs seleccionados
`tests-c2.txt` y `tests-j3.txt`. No se repitió la suite completa: geometría
compartida y recetas históricas no se modificaron. `summary.json` conserva
checks, fuentes, hashes, parámetros, presupuestos y variantes.

## Inspección visual y límites

36 capturas reales Godot:12 vistas para cada una de las variantes de rama
sin hojas, con hojas y follaje aislado. Cámaras comunes escritas antes de cada
captura:frente,perfil,perspectiva,reverso,arriba,abajo,media,lejana,fondo oscuro,
luz alternativa,sombra y detalle de contacto.900×900/MSAA4, configuración y
motor en `review-protocol.json`. Se inspeccionaron las36 como miniaturas y
perspectiva/detalle de contacto con follaje en resolución original.

Las masas tienen espesor y extremos cubiertos; el tramo proximal de madera
permanece visible. Se conservan huecos y parte de las ramillas entre grupos.
Desde arriba/lateral cambia la lectura de las masas, con cantos de láminas y
repetición de pintura visibles según ángulo. De cerca hay superposiciones;
las verificaciones de contacto no certifican cada nervio dibujado del atlas.
La sombra y la silueta lejana están presentes. No se evaluaron movimiento,
parpadeo subpíxel, costes de alfa ni rendimiento.

**Siguiente paso autorizado:** integrar piloto y tres controles completos con
esta muestra exacta. La aprobación C2 no aprueba por adelantado las copas completas. Sin nuevos benchmarks, LOD, viento ni otras fases.

## Reproducción

Blender/Godot fuera del sandbox por el bloqueo conocido de audio/escritorio.
Carpetas nuevas; generación120 s y revisión180 s por subproceso.

```sh
python3 scripts/prepare_oak_centenarian_sample.py --output artifacts/roble-centenario/mi-c2 --stage all
python3 scripts/prepare_oak_centenarian_sample.py --output artifacts/roble-centenario/mi-c2-repeticion --stage generate
PYTHONPATH=src python3 -m unittest discover -s tests -p test_oak_centenarian_sample.py -v
PYTHONPATH=src python3 -m unittest discover -s tests -p test_oak_young_volume.py -v
```

Para el cierre de evidencia guardar cada salida de pruebas como `tests-c2.txt`
y `tests-j3.txt` en una carpeta de validación y usar destinos nuevos:

```sh
python3 scripts/close_oak_centenarian_sample.py --sample artifacts/roble-centenario/mi-c2 --repeat artifacts/roble-centenario/mi-c2-repeticion --tests artifacts/roble-centenario/mi-validacion --evidence docs/evidence/roble-centenario/mi-c2
```

Las herramientas necesitan los hashes de aprobación C1 y los recursos versionados,
no GLB de resultados antiguos para generar. GLB,blend,PNG completos y logs
quedan regenerables; Git conserva evidencia seleccionada y rutas de reproducción.
