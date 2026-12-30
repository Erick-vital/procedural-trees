# Roble 3.8.0 y cobertura de follaje en Godot

Experimento del 29 de diciembre de 2026. La columna izquierda es el maduro
3.6.0, el centro usa el perfil `espacial` y la derecha el perfil `hibrido`.
En cada pareja de filas se compara la misma semilla en perspectiva y desde
arriba. Copa 17 y pintura 2718 en los doce casos.

![Comparación de siluetas](overview.jpg)

El híbrido conserva el tronco y las primarias de la base. En 5 la masa
derecha se ve más continua y en 22 se llena parte del centro. En 3100
persisten huecos entre los brazos inferiores y la copa. La variante espacial
también cambia las primarias. En 11 abre más el lateral izquierdo. Las
vistas cenitales aún revelan una disposición radial. Aprobación artística
pendiente. [Comparación de madera](wood.jpg).

## Generación

La nueva receta mantiene el presupuesto de madera, los atlas y los 216
grupos. Genera 512 puntos reproducibles dentro de una envolvente con lóbulos.
En cada paso, las puntas activas compiten por los puntos más cercanos. Se
retiran los alcanzados. La dirección en planta combina los votos con la
dirección original y conserva las cotas de los tramos para mantener altura
y suelo. Cada hijo vuelve a anclarse por longitud de arco. Se conserva la
topología de ramificación, sin crear horquillas nuevas. La extensión central
se recalcula al final. Los huecos inferiores siguen parcialmente protegidos
por diseño.

| Control en `overrides.base` | Intervalo | Efecto |
|---|---|---|
| `first_order` | 1 o 2 | Iniciar en primarias o secundarias. El perfil fija el valor inicial. |
| `width`, `depth` | 0.90–1.12 | Escalas independientes de X e Y. |
| `lean` | −0.14–0.14 | Desplazamiento lateral de la envolvente superior respecto a la altura. |
| `asymmetry` | 0–0.32 | Intensidad de lóbulos irregulares. |
| `roundness` | 0.20–1 | Estrechamiento de extremos y curvatura de la cima. |
| `pull` | 0.15–0.75 | Peso de la atracción en el avance horizontal. |

Los controles orientan el crecimiento. Las dimensiones finales también
dependen de la semilla. Se validan los rangos y se rechaza geometría
incompatible con los límites del árbol.

## Uso en Godot

Adjuntar [foliage_coverage.gd](../../../godot/foliage_coverage.gd) al nodo
raíz de una escena heredada del GLB, o a un Node3D que lo contenga. Seleccionar
el atlas en el inspector antes de iniciar la escena. Usar un nodo por tipo
de atlas. Las opciones son roble 5×5 (3.6.0, 3.7.0 y 3.8.0), pino 1×3
(2.3.0) y pasto 2×2. Requiere material `Painted_Foliage` y umbral 0.5.
La corrección se aplica en Godot. El GLB independiente conserva el PNG de
origen. Dos instancias del mismo recurso comparten la textura corregida.

En cada región se calcula el histograma alfa y el umbral que aproxima
mejor la fracción visible de la imagen original. Se remapea el alfa a ambos
lados de 0.5 sin cambiar RGB, el nivel base o los píxeles transparentes.
Cuando una región tendría menos de cuatro píxeles de ancho o alto se usa
el atlas completo. La aproximación es discreta. En 1×1 el corte binario
pierde el follaje y no se fuerza un plano opaco.

[Mediciones en Godot](coverage.json). En el roble la cobertura inicial es
23.67 %. A 31×31 pasa de 22.1 % a 23.3 % y a 7×7 de 8.2 % a 24.5 %.
La diferencia en las capturas lejanas es sutil. Las vistas `far-original`
y `far` usan la misma geometría y cámara. Las perspectivas de las tres
columnas usan la misma corrección. No se midieron FPS.

## Verificación

[Semillas y hashes](semillas.csv). Los perfiles espacial e híbrido completaron
31/31 preparaciones cada uno con semillas 0 a 29 y 3100. Se exportaron doce
controles con dos materiales y entre 5689 y 6783 triángulos. Las celdas sin
hash corresponden a preparación sin exportación. La semilla 3100 se repitió
con F4 y produjo dos GLB idénticos a sus respectivos controles. Pasaron 49
pruebas de siete módulos Python y la comprobación de cuatro atlas en Godot.

Se generaron 216 capturas, incluidas sombras, madera y pares de distancia.
Se inspeccionaron las comparaciones de perspectiva, cenital, madera, distancia
y la lámina del híbrido 5. El controlador de renderizado simulado de Godot
emitió un error de material al cerrar la prueba de dos instancias. La carga
con GPU real pasó sin errores. Los números de cobertura corresponden a texeles
de atlas, no a la fracción de pantalla cubierta por cada árbol.

## Reproducción

Python 3.14.4, Blender 5.2.1 LTS y Godot 4.7.2, OpenGL, RTX 5060.
Ejecutar desde la raíz, con el Toshiba conectado y un destino nuevo.
La revisión requiere escritorio. Para repetir la medición de atlas, usar
el ejecutable local de Godot en `GODOT_BIN`.

```sh
export PYTHONPATH=src
out=artifacts/produccion/otra-copa
python3 scripts/compare_oak_crowns.py --output "$out" --stage generate
python3 scripts/compare_oak_crowns.py --output "$out" --stage review
"$GODOT_BIN" --headless --path godot --script res://check_coverage.gd -- "$PWD/assets" "$PWD/$out/coverage.json"
python3 -m treegen plan-blueprints blueprints/roble_copa_ancha/3.8.0.json --request configs/language/colonizacion-maduro.json --output "$out/plan"
python3 -m treegen generate-blueprint-plan "$out/plan" --output "$out/repeat"
python3 scripts/check_oak_seeds.py --profile hibrido > "$out/hibrido.jsonl"
python3 scripts/check_oak_seeds.py --profile espacial > "$out/espacial.jsonl"
```

Inspiración conceptual en [la colonización de ProcThreeTree](https://github.com/SamG-Coder/ProcThreeTree/blob/0a246aff3b4439c457edbe6ea6d10490749690b3/src/branch-fill.js)
y [su tratamiento de mipmaps](https://github.com/SamG-Coder/ProcThreeTree/blob/0a246aff3b4439c457edbe6ea6d10490749690b3/src/foliage-mips.js).
Implementaciones locales en Python y GDScript sin incorporar sus fuentes ni
activos. La galería completa está en `artifacts/produccion/copa-38-01/abc/index.html`.
