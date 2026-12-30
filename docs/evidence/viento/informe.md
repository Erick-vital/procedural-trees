# Viento procedural en el maduro 3100

30 de diciembre de 2026 · [Vídeo de 14 segundos](../../../artifacts/produccion/viento-02/viento.mp4) · [Proyecto Godot](../../../artifacts/produccion/viento-02/godot/project.godot) · [Semillas, huellas y anclajes](control.json)

![Visor de viento con las cuatro capas del roble E](visor.jpg)

## Probar el movimiento

Con el [Toshiba montado](../../almacenamiento.md), ejecutar desde la raíz del repositorio
`./scripts/ver-viento.sh`. Se puede definir `GODOT_BIN` para usar otra ruta del ejecutable.
El visor arranca en E. Las teclas **1** y **2** alternan E y D sin cambiar la cámara ni
el reloj. **3** muestra los dos árboles separados 23,6 m para observar el paso de la
ráfaga. **H** oculta los controles y **R** centra la vista. Arrastrar con el botón
izquierdo para girar, el derecho para desplazar y la rueda para acercar.

El panel regula dirección (−180° a 180°, desde +X hacia +Z), intensidad
(0–1,5), frecuencia (0–2 veces la velocidad del reloj) y turbulencia (0–1).
Los valores iniciales son 12°, 1, 1 y 0,55. Los mandos son artísticos, sin
calibración meteorológica. Pausar congela la fase y permite cambiar parámetros.
La intensidad cero devuelve la posición original. Para observar qué aporta cada
nivel, desactivar los otros tres. Al apagar la capa de follaje, las láminas
siguen viajando con su rama.

## V1–V6

Los GLB de los lotes F4, con semillas de estructura 3100, copa 17 y pintura
2718, quedan intactos. [Python](../../../src/treegen/oak_wind.py) lee la geometría
preparada y vuelve a localizar los apoyos en los triángulos exportados. El
[adaptador](../../../godot/wind/bake.gd) construye dos ArrayMesh en archivos
`.res` con las mismas posiciones, índices, UV, normales y pigmentos importados.
Las costuras UV se asocian por posición float32 exacta. Se desactivan compresión
de malla, LOD automático y malla simplificada de sombras para esta preparación.
Los dos atlas están compartidos. Cada árbol usa un material de corteza y otro
de follaje, recorte alfa 0,5, mipmaps, filtro anisotrópico y sombras a doble cara.

| Calidad | Receta | Madera | Copa | Total | Ejes | Grupos | Láminas |
|---|---|---:|---:|---:|---:|---:|---:|
| E optimizada | 4.10.0 | 5052 | 1946 | 6998 | 162 | 307 | 921 |
| D detalle experimental | 4.7.0 | 7937 | 4062 | 11 999 | 218 | 560 | 1680 |

Cada vértice añade tres vectores de cuatro componentes float32, 48 bytes antes
de cualquier empaquetado del motor. El [shader común](../../../godot/wind/motion.gdshaderinc)
usa los siguientes canales.

| Canal | Significado |
|---|---|
| CUSTOM0.x | Flexión del tronco en metros. Las raíces quedan fijas. |
| CUSTOM0.yzw | Respuesta de la primaria con término de empuje y dos coeficientes para la fase. |
| CUSTOM1.xyz | Respuesta acumulada de órdenes 2–4. |
| CUSTOM1.w | Fase de la lámina determinada por semilla, grupo y plano. |
| CUSTOM2 | Vector desde el tallo hasta el vértice y distancia longitudinal con signo en la lámina. |

Cada rama hereda la respuesta del eje padre interpolada en su nacimiento.
La flexión propia aumenta hacia la punta según longitud, radio basal y cantidad
de grupos directamente soportados. En las láminas se interpolan los coeficientes
del triángulo de madera por pesos baricéntricos. La rotación del panel y la onda
longitudinal se anulan en la raíz pintada, incluso si cae entre vértices.

El [controlador](../../../godot/wind/environment.gd) actualiza uniformes de los
materiales registrados con `register_tree`. En GPU la ráfaga depende del reloj
común y de la posición mundial del árbol. Su fase se repite cada 100 segundos
a frecuencia 1. Para integrar el piloto, conservar las dependencias de los
`.res`, añadir un MeshInstance3D por ejemplar y registrarlo en el mismo
controlador. Usar ejes verticales, giro en Y y escala uniforme. Los GLB por
sí solos siguen siendo estáticos.

## Dirección de la ráfaga · shader 0.1.1

Se conserva el [piloto inicial](../../../artifacts/produccion/viento-01/godot/project.godot).
La ráfaga ahora suma empuje a primarias y secundarias, reduce un 25 % el vaivén
lateral y arrastra las puntas de las láminas según la distancia al tallo.
El reloj, la oscilación del tronco y los atributos binarios se mantienen.

Se repitió la captura frontal a 1,5 s con intensidad 1,3, turbulencia 0,55,
direcciones −168° y 12° y el mismo reloj en las dos versiones. Se midió
el desplazamiento horizontal respecto al reposo del centro de los píxeles
con luminancia inferior a 195/255 en la mitad superior de la imagen.
La separación entre direcciones pasó de 34,0 a 57,2 px en E y de 35,9 a
60,0 px en D. Es una medida de esta vista y este instante. Si el viento va
hacia la cámara, el desplazamiento horizontal pierde visibilidad.

## Comprobación y límites

- Se obtuvieron archivos de atributos idénticos en dos preparaciones. Se
  verificaron todos los vértices de ambos GLB y la lectura de los tres canales
  en Godot. Los 161 vértices añadidos para la base de cada tronco tienen
  coeficientes nulos.
- La [auditoría numérica](../../../src/treegen/oak_wind_evaluation.py) interpola
  los tallos en las UV exportadas y prueba por separado los siete coeficientes
  con los datos binarios. Distancia máxima a la madera de 0,75 µm en E y
  0,65 µm en D. Residuo del pivote inferior a 1 µm en los 2601 paneles.
  Esta prueba de la preparación no mide posiciones de la GPU durante cada fotograma.
- Godot 4.7.2 Compatibility, OpenGL en RTX 5060, MSAA 4×, 1280 × 800.
  [30 capturas](../../../artifacts/produccion/viento-02/shots/) revisadas y
  [medidas de imagen](../../../artifacts/produccion/viento-02/review.json).
  Apagar las cuatro capas y poner intensidad cero producen imágenes idénticas.
  Frente al material original con pigmento, la diferencia absoluta media RGB
  en reposo fue de 0,31 en E y 0,29 en D sobre 255. Las cuatro capas aisladas
  producen cambios visibles. Se probaron los mandos, tres tiempos, detalle
  inferior, vistas de sombra y viento invertido al máximo.
- En la vista de detalle aún se distinguen cantos de láminas y superposiciones
  de ramillas. Las hojas de un mismo dibujo se mueven juntas. La madera se
  flexiona por secciones, sin soldar uniones ni recalcular normales de corteza.
  No se midieron FPS. El usuario aprobó el movimiento con el ajuste de dirección 0.1.1 el 2026-12-30.

## Reproducir

Se necesitan las carpetas F4 de [E](../follaje-detalle/optimizadas/informe.md)
y [D](../follaje-detalle/f8/informe.md), con sus planes, diagnósticos y modelos.
Las opciones `--optimized` y `--detail` permiten indicar otras raíces con
la misma estructura. Usar una salida nueva. La opción `--video` requiere
GStreamer con x264 y añade 420 fotogramas y un MP4 a 30 imágenes por segundo.
Las capturas requieren una sesión gráfica.

```sh
out=artifacts/produccion/viento-repeticion
python3 scripts/oak_wind.py "$out" --video
./scripts/ver-viento.sh "$out/godot"
```

Las 51 pruebas pasaron en ocho módulos. La primera ejecución conjunta alcanzó
el límite de 180 segundos. Para repetirlas con ese límite por proceso
se puede usar el siguiente bucle.

```sh
for suite in test_oak_wind test_oak_detail test_oak_detail_branch test_oak_adaptive test_oak_tones test_oak_fullness test_blueprints test_language
do
  PYTHONPATH=src:tests timeout 180 python3 -m unittest "$suite" || break
done
```
