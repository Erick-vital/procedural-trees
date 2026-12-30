# Abedul adulto A2 · Racimos

30 de diciembre de 2026 · [Vídeo de 14 segundos](../../../../artifacts/produccion/abedul-a2-04/viento.mp4)
· [Receta experimental](../../../../configs/verification/birch-clusters.json)
· [Mediciones y huellas](verification.json)

A la izquierda está el adulto 1.0.0 aprobado. A la derecha, A2 con la
[distribución C aceptada](../distribucion-01/user-acceptance.json).
El árbol completo y su movimiento quedan pendientes de valoración artística.

![Comparación en Godot del abedul 6100 en reposo](comparacion.png)

## Arquitectura y follaje

El adulto mantiene 10 m de altura, cuatro raíces, los nacimientos de las
18 primarias y las pinturas originales. El eje se desvía progresivamente.
Las primarias cambian de rumbo y se arquean. Cada una tiene cinco secundarias
con cuatro grupos en pares según la muestra C, dos grupos propios y un brote
ascendente interior con dos grupos. Se conservan tres grupos en el ápice.

La disposición en parejas deja pasar luz entre las hojas de cada rama. El
brote nuevo ocupa espacio cerca del tronco. El sombreado por vértice usa
distancia al eje y altura como aproximación a la exposición. Conserva el
alfa de las cuatro ramillas del atlas. La parte superior se ve más compacta
desde arriba y quedan claros laterales, en especial a la derecha de 6100
de frente. En vistas lejanas se pierde parte del detalle de los tallos.

| Por adulto | Control 1.0.0 | Racimos A2 |
| --- | ---: | ---: |
| Madera con tapas y raíces | 3860–3884 | 4340 |
| Follaje | 2394 | 2610 |
| Total de triángulos | 6254–6278 | **6950** |
| Grupos de tres láminas | 399 | 435 |
| Materiales | 2 | 2 |

La cota de A2 se calcula antes de mallar. Sus 131 tubos incluyen 13 anillos
de ocho lados en tronco, tres de cinco por raíz, nueve de seis por primaria
y tres de cuatro por secundaria o brote. Cada lámina usa dos triángulos.
Los cuatro GLB de A2 consumen exactamente esa cota, con 49 triángulos de
margen. El viento se aplica en Godot mediante atributos externos al GLB.
La referencia estática tiene un canal de color blanco para el visor.
Sus caras, posiciones, UV, normales e imágenes coinciden con los cuatro
GLB aprobados, cuyos archivos originales se conservaron.

![Arriba, referencia. Abajo, A2 en cuatro orientaciones y semillas](controles.jpg)

## Claros centrales en reposo

Se usaron los [cuatro casos originales](../../../../configs/verification/birch-v1.json)
con semillas base 6100–6103, copa 197–200 y pintura 2718. Godot 4.7.2
Compatibility, MSAA 4×, recorte alfa 0,5, mipmaps y sombras a doble cara.
Cada orientación comparte encuadre, luz y posición entre variantes.

Se tomaron ocho pares de vistas por semilla en pasos de 45 grados, sin suelo,
con fondo magenta. La cámara ortográfica horizontal está centrada a 5 m y
abarca 11,45 m de altura a 1280 × 800. Se midió el fondo en una ventana
central de 140 × 280 píxeles, unos 2 m de ancho entre 4 y 8 m de altura.
Se contó como fondo cada píxel con `min(R,B) - G >= 128` en canales de 8 bits.

| Semilla | Fondo en 1.0.0 | Fondo en A2 |
| --- | ---: | ---: |
| 6100 | 24,30 % | 15,87 % |
| 6101 | 28,36 % | 18,71 % |
| 6102 | 27,61 % | 16,76 % |
| 6103 | 29,55 % | 19,01 % |
| **Conjunto** | **27,45 %** | **17,59 %** |

A2 muestra menos fondo en las 32 parejas. La medida incluye madera y
follaje, se restringe al centro y combina los cambios de arquitectura,
distribución y cantidad de grupos. No permite atribuir el resultado a
un cambio aislado ni mide el rendimiento.

## Verificación y uso

- Pasaron 54 pruebas dirigidas. Se prepararon además en Python las semillas
  base 0–29 con copa 197 y pintura 2718. Pasaron las 30 sin exportación.
- Blender 5.2.1 reimportó ocho GLB y cada uno se repitió idéntico.
  Se cotejaron UV, normales, caras, recursos, pigmentos de A2 y anclajes.
  El aviso de Blender sobre la elección del primer muestreador del atlas
  no impidió verificar las imágenes embebidas y el filtrado en Godot.
- Los 1305 tallos por árbol apoyan sobre triángulos de su rama. En las cuatro
  candidatas, el máximo error de contacto en reposo y el de las siete bases
  de flexión fueron inferiores a una micra. Se verificaron las cuatro raíces
  fijas. Las vistas con intensidad cero y con capas desactivadas coinciden.
- Se generaron 101 capturas de escena y 64 de medición. La inspección visual
  incluyó vistas de copa, madera, laterales, sombras, detalle, escalas reducidas
  y fotogramas del vídeo. La revisión cubre cuatro adultos. No se midieron FPS.

Con el [Toshiba montado](../../../almacenamiento.md), abrir
`./scripts/ver-abedul.sh --adulto`. Las teclas 1, 2 y 3 muestran 1.0.0,
A2 y la pareja. El panel permite elegir semilla, ver la madera y regular
dirección, intensidad, frecuencia, turbulencia y capas. Espacio pausa,
H oculta el panel y R centra la vista. Sin argumentos se conserva el visor A1.

La entrega está en `artifacts/produccion/abedul-a2-04/`. Cada carpeta
`<semilla>/models/racimos/` contiene el GLB estático y la fuente Blender
editable. La carpeta `godot/` contiene las mallas con viento, los shaders
y el visor. Para reproducir en directorios nuevos con Blender, Godot con
pantalla y GStreamer, ejecutar desde la raíz del repositorio.

```sh
PYTHONPATH=src:tests python3 -m unittest test_birch_clusters test_birch_distribution test_birch test_birch_sample test_blueprints test_blueprint_controls test_oak_wind test_willow_dome test_willow_cascade
python3 scripts/birch_clusters.py artifacts/produccion/abedul-a2-repeticion --video
python3 scripts/birch_clusters_evidence.py artifacts/produccion/abedul-a2-repeticion artifacts/produccion/abedul-a2-repeticion/informe
./scripts/ver-abedul.sh --adulto artifacts/produccion/abedul-a2-repeticion/godot
```
