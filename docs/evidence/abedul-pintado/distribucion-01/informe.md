# Abedul A1 · Distribución de las ramillas

30 de diciembre de 2026 · [Mediciones, semillas y huellas](verification.json)
· [Plan](../../../../plans/consolidacion.md#a1--ramillas-de-abedul--2026-12-30)

Recomiendo **C · Racimos** para el primer piloto, pendiente de aprobación
artística. En el frente de 6100 se distingue la rama principal entre los
grupos. Desde arriba se conservan claros entre las secundarias. En la
vista inferior de 6103 algunas puntas quedan muy separadas. Habrá que
revisar esa separación al superponer varias ramas en la copa.

![Misma rama del piloto 6100 en Godot con cuatro distribuciones](comparacion.jpg)

## Diferencias

- **Actual** reproduce la primaria `birch:p:6` y sus cinco secundarias del
  [adulto 1.0.0](../arbol-01/informe.md), incluidas las 22 cruzadas originales.
- **A · Abanico** alterna la apertura lateral y acorta las puntas.
  Se distinguen más hojas desde arriba. La caída es menos pronunciada.
- **B · Péndula** incrementa la inclinación y la longitud hacia los extremos.
  Mantiene una masa más continua, bastante densa al mirar desde la punta.
- **C · Racimos** agrupa los nacimientos por parejas y varía la longitud,
  la altura y la inclinación entre secundarias. Conserva puntas colgantes.

Las tres propuestas cambian los 20 grupos de las secundarias. Los dos de
la primaria, la madera, los motivos del atlas y las UV coinciden con la
referencia. [Parámetros y algoritmo](../../../../src/treegen/birch_distribution.py).
Cada rama tiene 204 triángulos de madera y 132 de follaje, dos materiales y
66 láminas fijas. Con la estructura 1.0.0 y el mismo número de grupos, la
cota previa del adulto sigue en 4052 + 2394 = 6446 triángulos. Solo se
exportaron ramas. La futura arquitectura requerirá recalcular la cota.

![Arriba, oblicua, punta y abajo para las semillas 6100 a 6103](controles.jpg)

## Comparación en Godot

Cuatro casos de [birch-v1](../../../../configs/verification/birch-v1.json),
bases 6100–6103, copas 197–200 y pintura 2718. Para cada semilla se usan
la misma cámara ortográfica y la misma luz en las cuatro variantes.
Se miden frente, oblicua, punta, arriba, abajo y dorso a 900 × 900.

| Variante | Fondo interior | Vistas con más fondo interior que la actual | Cambio de área visible |
| --- | ---: | ---: | ---: |
| Actual | 24,61 % | — | — |
| A · Abanico | 29,68 % | 22/24 | −5,52 % |
| B · Péndula | 25,74 % | 15/24 | +3,53 % |
| C · Racimos | 28,62 % | 19/24 | −3,13 % |

Se considera visible un píxel que difiere del fondo en más de 12 unidades
en algún canal RGB. En cada columna se cuenta el fondo entre el primer y el
último píxel visible. El porcentaje divide la suma de esos huecos entre la
suma de las alturas ocupadas incluidos los huecos. El área visible suma los
píxeles de madera y hojas en las 24 vistas. La medición incluye separaciones
entre ramas y depende de la orientación, la iluminación y el tamaño de hoja.
Las franjas claras de arriba y abajo se redujeron por igual en la lámina
frontal. Las mediciones usan las capturas completas.

## Verificación y límites

- 35 pruebas dirigidas. Blender 5.2.1 reimportó las muestras. Los 16 GLB
  coincidieron byte por byte al repetir la exportación. Se comprobaron
  caras, UV, normales, pinturas embebidas y madera idéntica por semilla.
- El primer ensayo extrapolaba el último anclaje en tres casos de Racimos.
  Se redujo su desplazamiento y se rechazan posiciones fuera del recorrido.
  Con todos los anillos conservados, la distancia entre el tallo reconstruido
  por UV y su eje fue inferior a 0,000001 m. Alfa mínimo del anclaje 235/255.
- Godot 4.7.2 Compatibility, MSAA 4×, recorte alfa 0,5 y sombras dobles.
  Se generaron 160 capturas y se revisó una selección de los cuatro casos,
  incluidos fondo oscuro, sombras y escalas reducidas. Algunas ramillas
  finas pierden continuidad a escala lejana. El visor conserva las instancias
  al cambiar de rama para evitar liberar materiales durante cambios rápidos.
- La receta aprobada sigue intacta. Sin viento, otras edades ni benchmark.

## Reproducción

Con el [Toshiba montado](../../../almacenamiento.md), ejecutar
`./scripts/ver-abedul.sh`. Teclas 1–4 para actual, A, B y C. Flechas para
cambiar de semilla, arrastrar para girar, rueda para ampliar, espacio para
giro automático, B para el fondo, R para reiniciar y H para ocultar el texto.

Los modelos y las fuentes Blender están en
`artifacts/produccion/abedul-a1-03/<semilla>/models/<variante>/`.
Para repetir con pantalla en carpetas nuevas desde la raíz del repositorio,

```sh
PYTHONPATH=src:tests python3 -m unittest test_birch_distribution test_birch test_birch_sample test_blueprints test_blueprint_controls
python3 scripts/birch_distribution.py artifacts/produccion/abedul-a1-repeticion
python3 scripts/birch_distribution_evidence.py artifacts/produccion/abedul-a1-repeticion artifacts/produccion/abedul-a1-repeticion/informe
./scripts/ver-abedul.sh artifacts/produccion/abedul-a1-repeticion/godot
```
