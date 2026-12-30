# Ramillas curvas en los robles optimizados

30 de diciembre de 2026 · [Comparador B/E/D del Toshiba](../../../../artifacts/produccion/ramillas-opt-01/index.html) · [Mediciones y huellas](control.json) · [Árboles por edad](familia.jpg) · [Copas y sombras](copas.jpg)

![Maduro 3100 en Godot, de frente y en detalle](maduro.jpg)

## Resultado

El usuario aceptó E como referencia optimizada para el límite de 6999 triángulos. El maduro
3100 conserva los 5052 triángulos de madera y los 307 grupos de B. El follaje
pasa de 1842 a 1946 triángulos. Con 6998 en total se distinguen los lóbulos,
las nervaduras y los tallos de la misma pintura que usa D. La copa llena
los huecos de la zona alta sin ocultar la bifurcación del tronco. En primer
plano se ven hojas más grandes, algún canto y menos subdivisión que en D.

El centenario deja más huecos interiores que B en las 20 vistas medidas.
Según el ángulo, la mediana del aumento va de 1,8 a 4,5 puntos porcentuales.
Su silueta exterior sigue siendo amplia. Es la edad que revisaría primero
para elegir la densidad.

| Edad | Receta E | Semillas de estructura | Tris en ese orden | Pliegues transversales | Menos fondo que B |
|---|---|---|---|---|---|
| Joven | 4.9.0 | 3100, 3101, 3102, 3103 | 6998, 6999, 6998, 6998 | 26, 22, 23, 28 | 18/20 |
| Maduro | 4.10.0 | 3100, 5, 11, 22 | 6998 en los cuatro | 52, 34, 33, 35 | 16/20 |
| Centenario | 4.11.0 | 3100, 0, 6, 24 | 6998 en los cuatro | 29, 21, 22, 20 | 0/20 |

## Qué cambia en la copa

La variante E hereda la estructura y los apoyos de [B](../../roble-adaptativo/informe.md)
y el [atlas aprobado de 16 ramillas](../f3/user-acceptance.json) de [D](../f8/informe.md).
Se mantienen las tres láminas cruzadas por grupo y las normales suaves.
Se reservan primero la madera y seis triángulos por grupo. El resto permite
un pliegue transversal de dos triángulos por grupo elegido, hasta agotar
los pares disponibles. Se priorizan luz, longitud, distancia al eje del tronco
y posición distal. El resto de los paneles se dobla por su diagonal original.

La escala de las masas se compensa hasta un 17 % en función del número
de grupos y la altura. Se usan dibujos más densos hacia dentro, ramillas
medianas en el cuerpo y puntas abiertas más pequeñas. Se mantienen el
límite de altura, la protección de la horquilla baja y el contacto con la
madera. Las tres edades usan dos materiales y el mismo importador que D.

## Qué se verificó

- Planes F4 con copa 17 y pintura 2718. Los 12 GLB E se validaron desde
  disco, además de seis controles B y D con semilla 3100. E conserva la
  estructura, mallas pintadas y grupos de B. Se cotejaron también caras,
  UV y normales de madera en los GLB. Error máximo de contacto inferior
  a 0,000001 m. El GLB del piloto maduro 3100 y el del lote son idénticos.
- Blender 5.2.1 y Godot 4.7.2 Compatibility, 900 × 900, MSAA 4×, mipmaps,
  recorte alfa 0,5 y sombras a doble cara. Se revisaron las 156 vistas E
  en láminas y se ampliaron vistas del piloto. El comparador reutiliza
  las 312 capturas B y D y comprueba cámara, iluminación y entorno.
  Se probó la vista de ramillas en WebKit. Pasaron 45 pruebas dirigidas.
- Se midieron frente, perfil, cenital, oblicua e inferior por semilla.
  Se cuenta el área con diferencia máxima de canal superior a 16/255 frente
  al fondo, y el fondo dentro de la intersección de los intervalos horizontales
  y verticales ocupados por B. Esta vez la región de referencia es B, por lo
  que los porcentajes de huecos de F8 sobre C no son directamente comparables.
  E ocupa más píxeles que B en 59 de 60 vistas. En el maduro 3100 frontal,
  el fondo dentro de B baja del 14,02 % al 8,99 %. El área proyectada no
  cuantifica la calidad artística. No se midieron FPS ni se implementó LOD.

## Reproducción

Comprobar el [montaje](../../../almacenamiento.md). La galería y los enlaces
a GLB y Blender requieren conservar los directorios hermanos del Toshiba
`adaptativo-02`, `ramillas-01` y `ramillas-opt-01`. Para regenerar B y D,
consultar los estudios enlazados arriba. Para un árbol individual ver la
[guía de recetas](../../../uso-blueprints.md). En Godot asignar
`godot/oak_bark_import.gd` y reimportar el GLB para activar el pigmento.

Usar carpetas nuevas. Para repetir el piloto `ramillas-opt-piloto-01`
ejecutar solo maduro y añadir `--pilot` al generador y a la revisión.

```sh
out=artifacts/produccion/ramillas-opt-repeticion
for age in maduro joven centenario
do
  python3 scripts/adaptive_batch.py "$out" "$age" --optimizadas || break
  python3 scripts/review_detail_oaks.py "$out" "$age" --detail artifacts/produccion/ramillas-01 || break
done
python3 scripts/detail_oak_evidence.py "$out" "$out/evidencia" --optimizadas
PYTHONPATH=src:tests python3 -m unittest test_oak_detail test_oak_detail_branch test_oak_adaptive test_oak_tones test_oak_fullness test_blueprints test_language
```
