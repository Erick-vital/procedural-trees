# Abedul A3 · Raíces y uniones

30 de diciembre de 2026 · [Plan](../../../../plans/consolidacion.md)
· [Mediciones y huellas](verification.json) · [Algoritmo](../../../../src/treegen/birch_joints.py)

A la izquierda está [Racimos A2](../racimos-01/informe.md). A la derecha,
A3 con el mismo follaje y la misma pintura. El usuario descartó la base de A3. [A4](../base-restaurada/informe.md) recupera las raíces de A2.

![Comparación del pie del abedul en dos semillas de Godot](raices.jpg)

## Del tronco al suelo

Las cuatro raíces independientes de A2 dejan paso a una prolongación de la
propia malla del tronco. A partir de 83 cm del suelo se mantienen los anillos
originales. Por debajo hay cinco niveles de 8, 12, 32, 32 y 32 vértices.
Conservan las cuatro direcciones de salida de A2, con longitudes y curvas
determinadas por la semilla. Los flancos se estrechan hacia la punta.
El pigmento de la madera se oscurece gradualmente al llegar al suelo.
La textura de corteza se prolonga desde el tronco y se estira en las crestas.

El primer ensayo formaba puntas muy afiladas. Se ajustó la distribución
angular, se redondeó el extremo y se redujo el ancho de las crestas.
El resultado conserva aristas visibles de cerca y una disposición de
cuatro raíces dominantes reconocible desde arriba. El pie está diseñado
para suelo plano. No sigue pendientes.

| Semilla base | Alcance máximo desde el origen | Margen mínimo de las bocas interiores en reposo |
| --- | ---: | ---: |
| 6100 | 68,7 cm | 1,15 mm |
| 6101 | 67,7 cm | 1,02 mm |
| 6102 | 63,6 cm | 0,98 mm |
| 6103 | 65,5 cm | 1,03 mm |

## Ramas

Cada una de las 18 ramas principales tiene una sección oblicua adicional.
Se calcula la salida por las caras del tronco para cada lado de la sección
ensanchada, con más apoyo por debajo. Blender aproxima las normales de
los nacimientos a la superficie de la madera madre. Las 108 secundarias
y brotes interiores reciben ese tratamiento de luz sin desplazar los tallos.

![Primeros planos de las ramas en Godot](ramas.jpg)

Las ramas siguen siendo tubos solapados. La unión de raíz y tronco sí
comparte vértices. En algunas horquillas se distingue el giro de la veta.
Se retiraron únicamente las tapas de arranque interiores de las 126 ramas.
Para cada una se midió la distancia mínima desde su centro, situado en
el eje de la madera madre, hasta los triángulos de esta. Se descontó el
radio máximo del anillo para calcular el margen de la tabla.

## Coste y verificación

| Cambio sobre A2 | Triángulos |
| --- | ---: |
| Árbol completo de partida | 6950 |
| Sustitución de la base y las raíces | +114 |
| Cuellos principales | +216 |
| Tapas interiores retiradas | −288 |
| **A3 completo** | **6992** |

Cada A3 suma 4382 triángulos de madera y 2610 de follaje con dos materiales.
Se conservaron las semillas de copa 197–200 y de pintura 2718.

- 58 pruebas dirigidas. Blender 5.2.1 reimportó los ocho GLB y las
  repeticiones fueron idénticas byte por byte. Los controles A2 y sus
  archivos de viento coinciden con la entrega anterior.
- En cada tronco se verificaron las 633 aristas compartidas por dos caras,
  también sobre el GLB por posición. Los 32 vértices del contorno inferior
  y su centro están a altura cero. Blender comprobó que no se cruzan
  triángulos sin vértices comunes en el tronco con raíces.
- Las 1305 láminas conservan geometría, UV, normales, pigmento y
  movimiento. Se verificaron los apoyos en reposo y los siete coeficientes
  de flexión con error menor de una micra. La base permanece fija.
- 121 capturas Godot 4.7.2 Compatibility. Se inspeccionaron selecciones
  de raíces, ramas y árboles completos. El visor compara a igual luz
  y cámara. Los controles de viento arrancan en intensidad cero.
  Sin cambios en catálogo ni medición de rendimiento.

![Vista superior, dorso, suelo y árbol completo](controles.jpg)

## Uso y reproducción

Con el [Toshiba montado](../../../almacenamiento.md), abrir
`./scripts/ver-abedul.sh --a3`. Elegir raíces, una de las tres
primeras ramas o el árbol completo. Las teclas 1, 2 y 3 muestran A2, A3
o ambos. H oculta el panel y R centra. Arrastrar para girar, usar la rueda
para ampliar y el botón derecho para desplazar. Para comparar con viento
en la misma posición, pausar el reloj y alternar 1 y 2 con intensidad positiva.

Los GLB y las fuentes Blender están en
`artifacts/produccion/abedul-a3-04/<semilla>/models/a3/`. El proyecto de
Godot contiene los atributos y shaders de viento. Para reproducir desde
la raíz con Blender y Godot con pantalla, usar una carpeta nueva.

```sh
PYTHONPATH=src:tests python3 -m unittest test_birch_joints test_birch_clusters test_birch_distribution test_birch test_birch_sample test_blueprints test_blueprint_controls test_oak_wind test_willow_dome test_willow_cascade
python3 scripts/birch_joints.py --a3 artifacts/produccion/abedul-a3-repeticion
python3 scripts/birch_joint_evidence.py artifacts/produccion/abedul-a3-repeticion artifacts/produccion/abedul-a3-repeticion/informe
./scripts/ver-abedul.sh --a3 artifacts/produccion/abedul-a3-repeticion/godot
```
