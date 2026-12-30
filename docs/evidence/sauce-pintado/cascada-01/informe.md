# Sauce · Cortinas de follaje S1

30 de diciembre de 2026 · [Plan](../../../../plans/consolidacion.md) ·
[Vídeo local de 14 segundos](../../../../artifacts/produccion/sauce-cascada-03/viento.mp4)
· [Semillas, fuentes, medidas y hashes](verification.json).

**Pendiente de elección artística.** La rama de la izquierda procede del
[sauce aprobado 1.1.0](../revision-01/informe.md). A la derecha se ve la
propuesta Cascada 0.1.0. Ambas corresponden al primer brazo del piloto 7100,
con semillas 17 de copa y 2718 de pintura. La cámara y la iluminación son
comunes y en esta captura el viento está apagado.

![Rama actual a la izquierda y Cascada a la derecha](comparacion.jpg)

## Qué cambia

Se distribuyen los cinco grupos de cada hebra por distancia recorrida.
El tramo vertical más largo recibe más hojas y las puntas se acortan cerca
del suelo. Cada grupo toma tres dibujos distintos del atlas aprobado, con
inclinación y caída independientes. Una lámina en el segundo y el cuarto
grupo de cada hebra se pliega. El pigmento por vértice oscurece el interior
y deja los extremos más claros. Las pinturas de madera y follaje son las
originales de 1254 × 1254 píxeles. La geometría, las UV y las normales de la
madera coinciden entre los dos GLB de cada pareja.

![Detalle de las cortinas](detalle.jpg)

El visor usa el shader de viento compartido y un acabado de hojas propio
del sauce. La referencia queda estática. La muestra nueva fija la primera
sección de la primaria e interpola la flexión de sus secundarias. En las
hebras largas aumenta el desplazamiento hacia la punta, con retraso progresivo.
Cada lámina se mueve alrededor de un tallo proyectado sobre su soporte.
El viento se prepara en Godot mediante los archivos de atributos junto al
GLB. El GLB por sí solo contiene la geometría en reposo.

## Comparación y límites

| Por rama | Actual | Cascada |
| --- | ---: | ---: |
| Madera | 360 tris | 360 tris |
| Follaje | 444 tris | 472 tris |
| Total | 804 tris | 832 tris |
| Grupos / láminas | 74 / 222 | 74 / 222 |
| Materiales | 2 | 2 |

En el adulto de ocho primarias, 56 hebras × 2 pliegues × 2 triángulos
adicionales dan una **cota prevista de 6918** a partir de 6694. Sigue
pendiente aplicar y comprobar el resultado completo tras aprobar la rama.

En las cuatro ramas se midieron 112 pares consecutivos sobre 28 hebras.
En la referencia, 60 pares tenían un espacio vertical entre la parte inferior
de las láminas superiores y el anclaje siguiente. En Cascada ninguno quedó
separado según esa medida en reposo. El cálculo incluye margen transparente
y solo considera altura. Pueden verse claros al mirar entre las hojas, al
cambiar de ángulo o con viento.

![Semillas 7100 a 7103. Actual, Cascada, perfil de Cascada y viento](controles.jpg)

Se revisaron 50 capturas de Godot 4.7.2 con Compatibility, MSAA 4×, recorte
alfa 0.5, doble cara, sombras y mipmaps. La rama gana continuidad en las cuatro
vistas frontales. En perfil las hebras se solapan más y el verde resulta más
oscuro que el original. La unión de todas las ramas podría cerrar demasiado
la copa. El detalle cercano recorta intencionadamente parte de la rama.

- Los ocho GLB se repitieron idénticos con Blender 5.2.1. Se comprobó el atlas,
  el recuento, las caras, los anclajes y las UV. Los 888 tallos de las láminas
  candidatas tienen alfa ≥240/255 en el anclaje. El error máximo de apoyo
  en reposo y en las bases de flexión medidas fue menor de 0.000001 m.
- La imagen con capas a cero coincide píxel por píxel con el reposo. Se
  comprobó respuesta a cambios de dirección y tiempo. El vídeo es H.264
  1280 × 800 a 30 fotogramas por segundo. Sin mediciones de rendimiento.
- Pasaron 36 pruebas de sauce, viento y LOD. Godot comprobó la sintaxis
  de los tres visores y de sus scripts de preparación de mallas.

## Uso y reproducción

Con el [Toshiba montado](../../../almacenamiento.md), abrir la entrega con
`./scripts/ver-sauce.sh`. Las teclas 1, 2 y 3 muestran la referencia, Cascada
o las dos. El menú selecciona la semilla. Arrastrar para girar, usar la rueda
para el zoom, espacio para pausar, R para centrar y H para ocultar el panel.

Para repetir en una carpeta nueva con Blender, Godot con pantalla y, si se
pide vídeo, GStreamer con x264, ejecutar desde la raíz del repositorio.

```sh
PYTHONPATH=src:tests python3 -m unittest test_willow_cascade test_willow_v2 test_willow_sample test_willow test_oak_wind test_oak_lod
python3 scripts/willow_cascade.py artifacts/produccion/sauce-repeticion --video
./scripts/ver-sauce.sh artifacts/produccion/sauce-repeticion/godot
```

Cada semilla tiene los archivos editables en `models/reference/tree.blend`
y `models/foliage/tree.blend`. El proceso admite `BLENDER_BIN` y `GODOT_BIN`.
