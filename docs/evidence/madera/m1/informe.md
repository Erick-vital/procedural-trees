# M1 · Pintura procedural sobre la horquilla de E

30 de diciembre de 2026 · [Comparador local del Toshiba](../../../../artifacts/produccion/madera-02/index.html)
· [Parámetros, versiones y huellas](verification.json) · **Se conserva la corteza actual**.

Tras revisar la muestra, el usuario prefirió aplazar los cambios de textura.
El registro técnico refleja el momento de la captura, previo a esa decisión.

![Comparación de tronco y rama con follaje](comparacion.jpg)

## Qué se compara

El maduro optimizado 4.10.0 se regeneró con las semillas 3100/17/2718.
La preparación coincide por SHA-256 con el control E. La muestra conserva
el tronco con raíces, las primarias p:0 y p:1 y sus descendientes. Sigue
la jerarquía de la madera y los identificadores de soporte de las láminas.
El tronco termina a la vista porque se han omitido los demás brazos y la copa central.

La columna izquierda usa la corteza B aprobada. Las tres propuestas mantienen
la malla, los colores de vértice de entrada, las UV, la pintura de hojas y la luz
de cada toma. Se eligieron 1254 × 1254 píxeles para igualar la resolución de B.

| Pintura | Lectura en Godot |
| --- | --- |
| Miel | Las placas anchas y doradas iluminan la base. Es la rama que más destaca junto al verde. |
| Siena | Las grietas oscuras delimitan placas pequeñas y se distinguen incluso en el reverso. |
| Bosque | Los tonos más apagados y los líquenes verdosos conectan el tronco con las hojas. Es la propuesta recomendada. |

![Las tres pinturas sin iluminación](pinturas.jpg)

La referencia [Shadeland](https://github.com/xikhar/shadeland) inspiró la idea de generar
el acabado pictórico por código. El algoritmo es propio. Produce el color antes de exportar,
sin añadir trabajo al shader de viento. Sobre una retícula periódica, la distancia entre
los dos centros más próximos delimita las placas. La veta se desvía alrededor de tres
nudos y se interrumpe con grietas, cicatrices y trazos cortos. Bosque superpone islas
de líquenes. Se ajustaron paletas, posición del nudo y borde de los líquenes tras
la primera revisión. Las pinturas finales son de la versión 0.1.1.

## Verificación y límites

- Blender 5.2.1 y Godot 4.7.2, Compatibility con MSAA 4×. Se inspeccionaron 32 capturas
  finales, ocho por material de corteza. Se ven las sombras proyectadas y los huecos
  entre las hojas con recorte alfa a 0.5. Se verificaron los mipmaps y la doble cara.
- Cada muestra suma 1640 triángulos de madera y 392 de follaje, dos materiales y 64 grupos.
  Los cuatro GLB coinciden en posiciones, normales y UV. Los tallos mantienen contacto
  con error máximo de 0.000000353 m y alfa mínimo 244/255. La base apoya en el plano
  con 41 vértices. Estos recuentos corresponden solo a la muestra.
- Las tres pinturas se regeneraron píxel a píxel y las cuatro exportaciones se repitieron
  con GLB idénticos. El salto RGB medio al envolver cada eje, dividido entre el salto
  medio interior, estuvo entre 0.65 y 1.19 en las propuestas. Es una alarma de costuras
  en el PNG, insuficiente para detectar discontinuidades entre mallas.
- Sigue visible el giro de la veta en los cuellos y el perfil anguloso de algunas raíces.
  La posición de los líquenes se repite con la textura. Falta estudiar su distribución
  según el árbol, musgo, edades y geometría en M2 tras aprobar pintura y rama.
  No se modificaron las recetas completas ni se midió rendimiento.

## Reproducción

Con el [almacenamiento preparado](../../../almacenamiento.md), instalar
`requirements-madera.txt` en el entorno del proyecto. Se usó Python 3.14.4.
El proceso admite `BLENDER_BIN` y `GODOT_BIN` y requiere pantalla para las capturas.
Elegir una carpeta de salida nueva. Las 18 pruebas de esta selección pasaron.

```sh
PYTHONPATH=src:tests python3 -m unittest test_oak_wood_sample test_bark_study test_oak_roots test_oak_lod
python3 scripts/review_wood_sample.py artifacts/produccion/madera-repeticion
```

Abrir `index.html` en la carpeta generada. El selector permite revisar la pintura plana
y las ocho tomas. Las fuentes editables están en `models/<variante>/tree.blend`,
los GLB en los mismos directorios y los controles de cámara en `review.json`.
