# Sauce adulto S5 · Claros entre cortinas

30 de diciembre de 2026 · [Vídeo de 14 s en Godot](../../../../artifacts/produccion/sauce-s5-01/viento.mp4)
· [Receta](../../../../configs/verification/willow-openings.json) · [Mediciones y hashes](verification.json)

El usuario valoró positivamente [S4](../capas-01/informe.md). Se mantiene
como referencia para comparar la nueva distribución. S5 queda pendiente
de valoración artística. El catálogo conserva el sauce 1.1.0.

A la izquierda está S4 y a la derecha S5. Arriba se ve el frente del 7102
en detalle. Abajo se ve el perfil del 7100 optimizado. En este último se
separan las dos caídas largas de la derecha y se abre un hueco junto al pie.

![Frente y perfil de dos sauces con la misma cámara en S4 y S5](comparacion.jpg)

## Distribución

El generador mide las direcciones de las 84 puntas desde la horquilla del
tronco, ponderando las que caen por debajo de 3,85 m. Calcula el eje con
mayor concentración de hebras largas y busca a cada lado el sector cercano
con menos solapamiento. El árbol determina la orientación de los claros.

Dentro de cada sector de 26° a cada lado del centro, el algoritmo eleva
las puntas centrales y desplaza las laterales hasta 55 cm. También acorta
las caídas interiores próximas a la horquilla. Conserva los nacimientos,
los codos, las ramas principales y los 224 grupos de copa alta. Ambas
calidades comparten los extremos nuevos y redistribuyen los grupos según
la longitud disponible. Las láminas se anclan de nuevo sobre las hebras.

| Por árbol, en ambas versiones | Optimizado | Detalle |
| --- | ---: | ---: |
| Triángulos de madera | 2350 | 4294 |
| Triángulos de follaje | 4644 | 7512 |
| **Total** | **6994** | **11 806** |
| Grupos de láminas cruzadas | 718 | 920 |
| Materiales | 2 | 2 |

![Filas 7100–7103. Columnas S4 y S5 optimizados seguidas de S4 y S5 de detalle](cortinas.jpg)

## Visibilidad en Godot

Se compararon los cuatro sauces 7100–7103 con semillas de follaje 17 y
pintura 2718, en dos calidades y doce azimuts separados 30°. Las 192
máscaras se tomaron en reposo, a 1280 × 800, con cámara ortográfica y
recorte alfa de 0,5. En un pase sin iluminación se distingue la madera
entre 0,6 y 4 m de altura a menos de 1,65 m del eje vertical de origen.
Se cuentan los píxeles cuyo canal de la región supera en al menos 128 a
los otros dos. El follaje se mide en la imagen completa. Los porcentajes
comparan el total de píxeles de S5 con el total de S4.

| Calidad | Madera baja visible | Follaje visible | Más / igual / menos madera |
| --- | ---: | ---: | ---: |
| Optimizado | +2,89 % | −2,57 % | 26 / 11 / 11 |
| Detalle | +4,00 % | −2,46 % | 24 / 11 / 13 |
| Conjunto | +3,43 % | −2,51 % | 50 / 22 / 24 |

El cambio se concentra en la parte baja. En 24 de 96 vistas se oculta más
madera que en S4 al desplazarse las hebras hacia los bordes. El frente
del 7101 conserva una cortina densa sobre el tronco. La cobertura proyectada
depende del ángulo y del solapamiento. La cantidad de láminas se conserva.
Estas medidas no determinan la calidad artística ni el rendimiento.

## Verificación y reproducción

- Las 16 exportaciones se repitieron idénticas en Blender 5.2.1. Los ocho
  GLB de control y sus atributos de viento coinciden byte a byte con S4.
  Se comprobaron materiales, imágenes, UV, pigmentos, caras y contactos.
- En los ocho S5 el error de contacto y el residual del pivote fueron
  inferiores a 0,000001 m. Las cinco raíces permanecieron fijas. La
  lámina más baja quedó a más de 0,38 m del suelo en reposo.
- Godot 4.7.2 Compatibility, MSAA 4×. Se generaron 180 capturas de escena
  además de las máscaras. Se revisaron vistas de frente, perfil, dorso,
  copa, madera, sombras, follaje cercano y viento, y fotogramas del vídeo.
  El reposo coincide con las capas apagadas en los 16 modelos.
- Pasaron 50 pruebas dirigidas. El ensayo cubre estos cuatro adultos.

Con el [Toshiba montado](../../../almacenamiento.md), abrir
`./scripts/ver-sauce.sh --s5`. Las teclas 1 y 2 muestran S4 optimizado y
de detalle, 3 y 4 sus equivalentes S5, 5 y 6 las parejas S4/S5 y 7 las dos
calidades S5. Espacio pausa el viento, H oculta los controles y R centra.
En las vistas emparejadas la posición de cada árbol influye en las ráfagas.
Para comparar a igualdad de posición, pausar y alternar las vistas individuales.

Para repetir el ensayo con pantalla, Blender, Godot y GStreamer, usar una
carpeta nueva desde la raíz del repositorio.

```sh
PYTHONPATH=src:tests python3 -m unittest test_willow_openings test_willow_layers test_willow_dome test_willow_cascade test_willow_v2 test_willow_sample test_willow test_oak_wind test_oak_lod
python3 scripts/willow_layers.py artifacts/produccion/sauce-s5-repeticion --s5 --video
./scripts/ver-sauce.sh --s5 artifacts/produccion/sauce-s5-repeticion/godot
```

En `artifacts/produccion/sauce-s5-01/<semilla>/models/`, las carpetas
`open-optimized` y `open-detail` contienen el GLB en reposo y la fuente
Blender de S5. El visor añade los atributos y shaders de viento.
