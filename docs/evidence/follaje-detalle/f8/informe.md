# Follaje de detalle en el roble completo

30 de diciembre de 2026 · [Comparador B/C/D en el Toshiba](../../../../artifacts/produccion/ramillas-01/index.html) · [Mediciones por semilla y versión](control.json) · [Aceptación de la rama curva](../f3/user-acceptance.json)

![Maduro 3100, frente y detalle de hojas](maduro.jpg)

Recomiendo D para revisar el roble de cerca. Se distinguen los lóbulos,
los tallos y las transiciones de color en las puntas. En la vista frontal
del maduro 3100 las masas superiores se unen y la horquilla sigue visible.
Desde abajo algunas zonas quedan muy oscuras. Aún se ven cantos finos en
las puntas, por ejemplo a la derecha del maduro 5. Conviene revisar también
el centenario, que deja pasar más luz entre sus grupos. Los árboles completos
siguen pendientes de aceptación artística.

## Comparación

B es la receta optimizada de hasta 6999 triángulos. C usa el crecimiento de
detalle con la pintura anterior. D conserva la madera, normales de madera,
anclajes y cantidad de grupos de C. Cambian la distribución de las láminas,
la geometría, el pigmento y la pintura de la copa. El ensayo C/D mide el
conjunto de esos cambios. [F3](../f3/informe.md) permite ver el efecto de
los pliegues en la rama aislada.

| Edad | Versión D | Semillas de estructura | Tris D en ese orden | Más área visible que C | Menos fondo dentro del contorno de C |
|---|---|---|---|---:|---:|
| Joven | 4.6.0 | 3100, 3101, 3102, 3103 | 12000, 11999, 12000, 12000 | 20/20 | 16/20 |
| Maduro | 4.7.0 | 3100, 5, 11, 22 | 11999, 12000, 12000, 11999 | 20/20 | 5/20 |
| Centenario | 4.8.0 | 3100, 0, 6, 24 | 12000 en los cuatro | 7/20 | 0/20 |

Cada semilla tiene cinco vistas ortográficas medidas, de frente, perfil,
arriba, abajo y oblicua. Se cuentan los píxeles cuya diferencia máxima por
canal frente al fondo supera 16/255. Para la medida de huecos se toma la
intersección de los intervalos horizontales y verticales extremos de C.
La primera medida incluye crecimiento en el borde exterior. La segunda
solo mide el fondo que se ve dentro de esa región fija.

En el maduro 3100 el fondo desde abajo pasa de 12,84 % a 11,27 %. En el
centenario la mediana del incremento por ángulo va de 5,6 a 6,9 puntos
porcentuales. Se conserva la diferencia entre edades para comparar el
carácter de las copas. La densidad por sí sola no determina la calidad
artística. Sin pruebas de rendimiento.

[Comparación por edad](familia.jpg) · [Cenital, inferior y sombra](copas.jpg)

## De la rama a la copa

La representación `adaptive-sprigs@0.1.0` reutiliza el [atlas aprobado](../../../../assets/roble-detalle/v0.1.0/ramillas.png).
Las masas grandes exploran primero el espacio disponible. Después se colocan
las medianas y finas. Cada grupo evalúa nueve direcciones alrededor de la
tangente local. La exposición al cielo, la escala de la masa y la posición
sobre la rama intervienen en la pintura y la selección de ramillas. El
interior gana algo de tamaño para compensar los huecos observados en F3.

Los tres paneles fijos de cada grupo cuestan seis triángulos. Se reservan
dos adicionales por pliegue transversal en los brotes largos y expuestos
hasta agotar el margen. Los demás se doblan por la diagonal existente.
Se ajusta cada lámina alrededor del tallo opaco para preservar el suelo,
el techo de copa y la zona central protegida del maduro. Se usan normales
suaves, pigmento por vértice y la iluminación estándar de Godot. No se
añade un shader especial de translucencia. Al importar el GLB, asignar
`godot/oak_bark_import.gd` y reimportar para activar el pigmento.

## Controles y reproducción

- Semillas de copa 17 y pintura 2718. Piloto en `ramillas-piloto-01` y lote
  en `ramillas-01` bajo `artifacts/produccion/`. El GLB maduro 3100
  fue idéntico byte por byte en ambas ejecuciones.
- Se comprobaron los 12 planes F4, las huellas de preparación, el presupuesto,
  ambas texturas, dos materiales, pigmento, uniones, geometría y UV.
  La distancia máxima en los anclajes de D fue inferior a 0,000001 m.
  Los 3 modelos 3100 se validaron de nuevo desde disco. 42 pruebas dirigidas.
- Blender 5.2.1 y Godot 4.7.2 Compatibility, MSAA 4×, recorte alfa 0,5,
  caras dobles, sombras y mipmaps. Se revisaron en láminas las 156 vistas D,
  con ampliaciones seleccionadas. Las 312 capturas B/C de `adaptativo-02`
  se reutilizan con idénticas cámaras, luces y entorno. El comparador
  enlaza los dos directorios. Se comprobó en WebKit el cambio de edad.
- La ejecución de revisión del centenario se interrumpió después de las
  52 capturas válidas. Se completó con `--report-only` sobre esas capturas.

Verificar el [montaje](../../../almacenamiento.md) y usar carpetas nuevas.
La galería requiere el [estudio adaptativo](../../roble-adaptativo/informe.md)
en `artifacts/produccion/adaptativo-02` o indicar su ruta con `--reference`.
Para repetir el piloto añadir `--pilot` a los dos comandos de maduro en
una carpeta aparte. Cada ejemplar se planifica y genera con la CLI F4.

```sh
out=artifacts/produccion/ramillas-repeticion
for age in maduro joven centenario
do
  python3 scripts/adaptive_batch.py "$out" "$age" --ramillas || break
  python3 scripts/review_detail_oaks.py "$out" "$age" || break
done
python3 scripts/detail_oak_evidence.py "$out" "$out/evidencia"
PYTHONPATH=src:tests python3 -m unittest test_oak_detail test_oak_detail_branch test_oak_adaptive test_oak_tones test_oak_fullness test_blueprints test_language
```
