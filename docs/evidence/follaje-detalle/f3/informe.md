# Ramillas de detalle sobre la rama p:5/1

29 de diciembre de 2026 · [Comparador del Toshiba](../../../../artifacts/produccion/detalle-rama-03/index.html) · [Mediciones](control.json) · [Atlas](../../../../assets/roble-detalle/v0.1.0/ramillas.png) · [Origen y prompt](../../../../assets/roble-detalle/v0.1.0/manifest.json)

![Frente y detalle en Godot](rama.jpg)

## Lectura de la muestra

Usaría la curva como candidata para el maduro. Al acercarse se distinguen
los lóbulos y tallos del roble. La mayor diferencia ya está en la plana,
que combina el nuevo dibujo, orientación y color. El tercer modelo aísla
el efecto de plegar y suavizar las láminas. Las puntas caen y las hojas
reciben luz en planos distintos. En las [vistas giradas](giros.jpg) se ven
huecos más grandes y alguna lámina de canto. Conviene mirar también
[desde abajo, la sombra y la madera sola](luz.jpg).

| Rama | Madera | Follaje | Total | Píxeles de frente | Píxeles desde abajo |
|---|---:|---:|---:|---:|---:|
| 4.3.0 | 275 | 144 | 419 | 148 921 | 129 395 |
| Plana | 275 | 144 | 419 | 138 031 | 107 549 |
| Curva | 275 | 186 | 461 | 137 274 | 99 787 |

La curva pierde entre 7,8 % y 22,9 % de área proyectada frente a 4.3.0 en
las cinco vistas completas sin suelo. Se cuentan píxeles de rama y follaje
cuya diferencia máxima por canal respecto al fondo excede 16/255.
Al integrar conviene vigilar la plenitud de las masas grandes y los
huecos desde el suelo. La muestra aislada no predice la cobertura de
una copa con ramas superpuestas. Sin medición de rendimiento.

## Construcción y verificación

- Referencia adaptativa 4.3.0, maduro 3100, copa 17, pintura 2718.
  Se aislaron nueve ejes conectados y sus 24 grupos. Las 72 láminas
  comparten los puntos de apoyo de la referencia.
- Atlas RGBA 1254 × 1254 generado con image_gen a partir de las
  [tres propuestas F1](../f1/index.html). El PNG queda fijo por SHA-256.
  El generador de imágenes no expuso semilla. Se usaron los 16 dibujos.
  La primera fila abre las puntas, las dos centrales aportan pincelada y
  la última da profundidad. Las UV se ajustan al tallo de cada dibujo.
- Cada grupo explora nueve orientaciones alrededor de la tangente local.
  Se favorece espacio entre brotes y luz superior. La posición en la rama,
  la exposición y la escala del grupo determinan mezcla y pigmento.
  Se conserva el atlas de corteza B y el importador de pigmento existente.
- En la curva, 21 paneles tienen un pliegue transversal de 20° a 36°
  con dos triángulos adicionales cada uno. Los otros 51 se doblan de
  15° a 25° por la diagonal existente. Las normales se suavizan por panel.
  Los 21 se eligieron al priorizar longitud y luz en la lista global del
  control. Con 7937 tris de madera y 560 grupos de seis tris caben hasta
  351 pliegues transversales. **11 999 es una proyección**, sin exportar
  un árbol nuevo.
- Blender 5.2.1 generó dos veces cada GLB con resultados idénticos.
  Se compararon geometría y UV exportadas, imágenes, pigmento del
  follaje, dos materiales y contacto de los tallos con la madera
  mediante interpolación de UV y alfa ≥ 192. Error máximo inferior
  a 0,000001 m. La prueba cubre el origen pintado de cada panel.
- Godot 4.7.2, Compatibility, MSAA 4×, 900 × 900, recorte alfa 0,5, dos
  caras y mipmaps. Se inspeccionaron 24 capturas con cámara y luz comunes
  por vista. Los tres PNG de madera sola son idénticos. Se probó el
  comparador local en WebKit. Las muestras preliminares 01 y 02 sirvieron
  para ajustar las luces, la escala y los pliegues. Se conserva aquí la 03.

## Reproducción

Comprobar el [montaje](../../../almacenamiento.md) y elegir un destino nuevo.
La preparación se reconstruye y se contrasta con la huella de la referencia.
Con `--cached` se puede dar el `prepared-canopy.json` del mismo control.
El comparador se genera como `index.html` junto con GLB, Blender y capturas.

```sh
python3 scripts/review_detail_branch.py artifacts/produccion/detalle-rama-repeticion
PYTHONPATH=src:tests python3 -m unittest test_oak_detail_branch test_oak_adaptive test_oak_tones test_oak_fullness
```

17 pruebas dirigidas superadas, incluido el cálculo de presupuesto para
los 12 controles C de las tres edades. [Atlas y rama curva aprobados](user-acceptance.json) el 30 de diciembre de 2026.
[Integración y comparación de las tres edades](../f8/informe.md).
