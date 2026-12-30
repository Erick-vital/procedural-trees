# Robles adaptativos con dos presupuestos

29 de diciembre de 2026. [Alcance y excepción](../../../plans/consolidacion.md).
[Galería local del Toshiba](../../../artifacts/produccion/adaptativo-02/index.html)
con los GLB, los archivos de Blender y 13 vistas por ejemplar.
[Semillas, métricas y huellas de cada árbol](control.json).
La aceptación artística de los árboles completos sigue pendiente.

![Semilla 3100, las tres edades de frente](frente.jpg)

[Desde arriba](arriba.jpg) · [Estructura](madera.jpg) · [Ramillas](hojas.jpg) ·
[Bajo la copa](interior.jpg) · [Sombras](sombra.jpg)

## Diseño

Cada terna parte del mismo roble de tonos con los mismos atlas y semillas.
El orden de las columnas es A, B y C. Se cotejaron las mallas pintadas del
tronco y las primarias, incluidas las uniones y las raíces que tenía A.
La reserva anterior no alcanzaba para raíces destacadas en los maduros
5, 11 y 22 ni en los centenarios 6 y 24. Las tres versiones conservan en
esos casos la base sin crestas. Las recetas históricas siguen disponibles.

| Edad | Semillas de estructura | A actual | B optimizado | C detalle |
| --- | --- | --- | --- | --- |
| Joven | 3100, 3101, 3102, 3103 | 3.21.0 | 4.0.0 | 4.1.0 |
| Maduro híbrido | 3100, 5, 11, 22 | 3.22.0 | 4.2.0 | 4.3.0 |
| Centenario | 3100, 0, 6, 24 | 3.23.0 | 4.4.0 | 4.5.0 |

Copa 17, pintura 2718. B y C comparten las siguientes reglas.

- A partir del segundo orden se prueban ocho direcciones por extremo.
  La distancia al vecino más próximo favorece el espacio libre. Los grupos
  por encima del punto atenúan la exposición a cielo abierto según su
  distancia a un cono vertical. Esta aproximación es independiente del sol
  de la escena.
- Dos variaciones angulares de vigor por semilla rompen la simetría entre
  sectores. Los brotes laterales compiten por el presupuesto. Cada yema
  prueba hasta diez orientaciones, penaliza la expansión excesiva y reserva
  el espacio ocupado antes de elegir la siguiente.
- La carga aproximada se calcula con las áreas relativas de los grupos
  originales y se propaga hacia el tronco. Las curvas ceden según edad,
  longitud, carga y radio, con recuperación en las puntas expuestas. Los
  brotes nuevos usan una carga nominal. Es una regla de modelado estático.
- Las masas grandes, medias y finas usan distintas escalas relativas a su
  plantilla. Cada grupo lleva tres láminas cruzadas con raíz opaca. En el
  maduro se reemplazan los planos complementarios de A por grupos completos.
  Se protege el espacio inferior alrededor del tronco.
- B puede simplificar un anillo de ramas terciarias para reservar brotes.
  C intercala puntos en hasta 20 curvas secundarias y admite más brotes,
  con cuatro secciones de cuatro lados y hasta cuatro grupos por brote.
  B usa tres secciones triangulares y hasta tres grupos. C también ajusta
  ligeramente la escala de las masas originales. La comparación evalúa el
  uso conjunto del presupuesto adicional. No aísla cada regla por separado.

## Resultados

Se exportaron 36 árboles y se generaron 468 capturas de Godot. La galería
permite navegar por las edades, semillas y cámaras. Las vistas enlazadas
arriba muestran la semilla 3100. Se revisaron visualmente las comparativas
de las tres edades, incluidas tomas de detalle, distancia, madera y sombras.

| Edad | Tris A | Tris B | Tris C | Fondo cenital A / B / C | Área proyectada C frente a B |
| --- | ---: | ---: | ---: | ---: | ---: |
| Joven | 4658–5268 | 6942–6955 | 11 058–11 369 | 9,3 / 7,9 / 6,2 % | +1,8 % |
| Maduro | 6159–6946 | 6894–6932 | 11 297–11 324 | 19,8 / 25,7 / 18,8 % | +10,4 % |
| Centenario | 6568–6994 | 6940–6958 | 11 352–11 394 | 22,0 / 21,6 / 17,2 % | +5,7 % |

El área proyectada cuenta todos los píxeles visibles del árbol, incluidos
los que cambian de posición fuera del contorno original. Se tomó la mediana
de 16 variaciones relativas por edad, con cuatro semillas y cuatro vistas
(frente, perfil, cenital y oblicua). Cada terna comparte cámara y luz.
Los valores por captura están en `silhouette_px`.

C dejó menos fondo en la región de referencia que B en 46 de 48 comparaciones,
pero solo en 24 de 48 frente a A. B lo redujo en 15 de 48 frente a A.
Por ejemplo, en el maduro la mediana de fondo frontal pasó de 10,6 % en A
a 16,2 % en B y 12,9 % en C. La silueta puede crecer y dejar más huecos
en la región original al redistribuirse las ramas.

En el joven, B ya conecta buena parte de las masas separadas de A. C aporta
menos diferencia frontal y puede ocultar la ramificación. En el maduro 5
y el centenario 24 la vista cenital muestra mejor el aporte de los brotes
de C. En el maduro 3100 queda abierto el lado derecho y en el centenario
3100 permanecen claros entre brazos. Desde debajo de la copa se aprecian
algunas láminas de canto y transiciones angulosas en la madera. La preferencia
de revisión es B para joven y C para los otros dos cuando se busca una copa
más continua. Se mantienen las referencias aprobadas hasta la decisión del
usuario.

La medición de huecos usa la [máscara de plenitud](../plenitud-roble/informe.md)
de A para toda la terna. Se mide el porcentaje de fondo visible dentro de
los extremos por fila y columna, incluida la madera en la silueta. Las
medianas corresponden a cuatro semillas por edad y versión. Los cambios
del contorno también influyen en la medida. Una copa más cerrada puede
ocultar ramas interesantes. No se midieron FPS ni se probaron LOD.

## Validación y límites

Se ejecutaron 71 pruebas dirigidas en 13 módulos. Los diagnósticos de F4
y las preparaciones para Blender coincidieron en geometría y recuento.
Se verificaron las uniones en Blender 5.2.1, las caras, UV, contactos,
texturas y pigmentos en los GLB y la importación en Godot 4.7.2 con
OpenGL, MSAA 4×, recorte alfa y sombras. El mayor error de contacto fue
menor de 0,0011 mm. La prueba cubre estos controles y el suelo plano.

En el primer ensayo, al quitar un anillo después de calcular las ramas hijas,
Blender rechazó los centenarios B de semillas 0, 6 y 24. Se conserva el
diagnóstico en `artifacts/produccion/adaptativo-01/`. La simplificación
ahora precede al cálculo de las ramas y se comprueba cada arranque sobre
el eje de la madre. También cambió la geometría de los maduros B 5 y 22.
Los otros 31 GLB coincidieron con el primer ensayo. Se conservaron los planes
de una preparación interrumpida en `adaptativo-02/maduro-interrumpido/`.
Los cinco casos afectados se volvieron a exportar desde los planes definitivos
con `generate-blueprint-plan`. Los cinco GLB coincidieron byte por byte con
su repetición en las carpetas terminadas en `-repeat` del Toshiba.

## Reproducción

Comprobar primero el [montaje](../../almacenamiento.md). Con una carpeta
nueva y una sesión gráfica, ejecutar desde la raíz. Cada ejemplar tiene
un plan F4 y un lote individual. El script prepara todos los planes de
la edad antes de iniciar Blender. La interpretación se hizo en el chat.
Los planes se reproducen sin llamar a un modelo externo.

```sh
set -e
out=artifacts/produccion/otro-adaptativo
for age in maduro joven centenario; do
    python3 scripts/adaptive_batch.py "$out" "$age"
    python3 scripts/review_adaptive.py "$out" "$age"
done
python3 scripts/adaptive_evidence.py "$out" "$out/resumen"
export PYTHONPATH=src:tests
for module in test_oak_adaptive test_oak_tones test_oak_fullness test_oak_roots \
    test_oak_collars test_bark_study test_oak_central_blueprint test_oak_colonization \
    test_oak_young_volume test_consolidation test_oak_centenarian_paint test_blueprints test_language; do
    timeout 180 python3 -m unittest "$module"
done
```

Para usar los GLB fuera del comparador, asignar el script de importación
[oak_bark_import.gd](../../../godot/oak_bark_import.gd) y reimportar en Godot.
Las perspectivas a 2, 10 y 30 m usan altura de ojo de 1,55 m y distancia
horizontal al eje. Las tomas próximas muestran detalle y pueden recortar
la copa. La vista inferior ortográfica deja ver la base del tronco. La
vista bajo la copa parte del interior a altura de ojo.
