# Pino P1 · Distribución de acículas

30 de diciembre de 2026 · [Plan](../../../../plans/consolidacion.md)
· [Mediciones y huellas](verification.json) · [Generador](../../../../src/treegen/pine_distribution.py)

Se comparó la primera rama baja `pine:p:0:0` del [pino 2.3.0](../pp4-laminas/informe.md)
con tres formas de distribuir las acículas. Las cuatro muestras de cada
semilla tienen la misma madera y los mismos atlas de corteza y follaje.
La cámara y la luz permanecen fijas al cambiar de variante.

![Pino 5100 de frente en Godot](comparacion.jpg)

- **Actual** conserva nueve grupos de láminas cruzadas del adulto aprobado.
- **A · Abanico** abre seis pares laterales y remata el extremo con dos brotes.
- **B · Cascada** dirige seis grupos hacia abajo y curva sus puntas hacia arriba.
  Otros seis grupos rectos acompañan la rama y su extremo.
- **C · Estratificada** alterna grupos anchos a dos alturas. Los inferiores
  tienen una caída más suave que en B. Se escalonan las salidas de ambos lados.

![Vista oblicua del mismo ejemplar](oblicua.jpg)

## Medición y límites

Recomiendo **C** por la lectura de los brotes superiores y la caída de los
inferiores. Vista desde la punta conserva espesor y, en oblicua, deja ver
parte del eje. La revisión del conjunto deberá comprobar que la superposición
de varias ramas no cierre en exceso los claros entre los pisos.

| Variante | Área proyectada frente a 2.3.0 | Huecos verticales |
| --- | ---: | ---: |
| Actual | Referencia | 27,54 % |
| A | +20,64 % | 28,06 % |
| B | +32,52 % | 30,25 % |
| C | +63,94 % | 26,42 % |

Se suman los píxeles visibles de madera y acículas en 24 encuadres por
variante, seis ángulos y cuatro semillas. El umbral es una diferencia
mayor de 12 en algún canal RGB respecto al fondo. Los huecos son los
píxeles de fondo entre el primer y el último píxel de rama de cada columna,
como fracción de la franja medida. Son medidas de la rama aislada.


La versión original suma 40 triángulos de madera y 54 de follaje. Cada propuesta
suma 40 y 84. A usa 14 cruzadas de seis triángulos. B y C usan seis cruzadas
de seis y seis de ocho, con un pliegue en el último tercio. La cota para
el adulto con la madera de 2.3.0 es 2300 + 48 × 84 + 18 = **6350 triángulos**
y dos materiales. La madera futura, el solapamiento de pisos y el viento
quedan pendientes de la elección de rama. No se midió rendimiento.

En las propuestas se ajustó el borde inferior de las láminas para evitar
que la fila central recogiera agujas de la fila inferior. El margen común
se fija en el canal transparente que corresponde a la fila 840 del atlas
de 1254 píxeles. Cambiar la semilla de pintura conserva los vértices.
El control mantiene el recorte original, incluidas pequeñas motas visibles de cerca.

![Otros ángulos y semillas de control](controles.jpg)

## Verificación y reproducción

- Semillas base 5100–5103, copa 97–100, pintura 2718. Blender 5.2.1 LTS.
  Dos exportaciones idénticas por GLB, con reimportación, validación de
  caras, UV, normales, dos materiales y huellas de pintura.
- 304 anclajes de láminas nuevas verificados a partir de las UV exportadas.
  Alfa mínimo 247/255 y distancia máxima al eje inferior a 0,13 micras.
  El control conserva las guías de las secundarias del adulto.
- 53 pruebas. La regresión del visor compartido reprodujo los 16 GLB y
  las 160 capturas de A1 del abedul con las mismas huellas.
- Godot 4.7.2 Compatibility, MSAA 4×, 900 × 900. Diez vistas por modelo,
  seis orientaciones, fondo oscuro, dos distancias adicionales y sombra.
  Se inspeccionaron las comparativas y una selección de esos controles.
  El proceso se interrumpió tras la tercera semilla. Se validaron de nuevo
  los modelos, protocolos y capturas existentes y se completó 5103 con
  `--review-only`. Se verificaron las 160 capturas.

Con el [Toshiba montado](../../../almacenamiento.md), ejecutar
`./scripts/ver-pino.sh`. Las teclas 1 a 4 muestran la referencia, A, B y C.
Las flechas cambian de semilla. Arrastrar para girar y usar la rueda para
ampliar. Espacio activa el giro, B cambia el fondo, R centra y H oculta el texto.
Los modelos están en `artifacts/produccion/pino-p1-03/<semilla>/models/<variante>/`.

Para repetir con Blender y Godot con pantalla, usar carpetas nuevas.

```sh
PYTHONPATH=src:tests python3 -m unittest test_birch_distribution test_birch_clusters test_birch_joints test_pine_distribution test_pine test_pine_painted test_pine_painted_cards test_pine_painted_review test_pine_painted_sample test_pine_painted_volume test_pine_painted_wood test_pine_revision test_pine_performance
python3 scripts/pine_distribution.py artifacts/produccion/pino-p1-repeticion
python3 scripts/birch_distribution_evidence.py artifacts/produccion/pino-p1-repeticion artifacts/produccion/pino-p1-repeticion/informe
./scripts/ver-pino.sh artifacts/produccion/pino-p1-repeticion/godot
```
