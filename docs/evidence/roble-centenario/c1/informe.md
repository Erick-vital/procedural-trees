# C1 — cuatro estructuras de roble centenario sin hojas

Fecha:2026-11-04. Implementado y verificado; **cuatro maderas `bare` aprobadas por el usuario**.
[Aceptación C1](user-acceptance.json),2026-11-04. `scaffold` queda excluido
como asset final: solo es una ablación de diagnóstico.
El usuario autorizó comenzar por cuatro estructuras sin hojas antes de rama y
copa completas. Se utiliza la madera centenaria O5 existente: no se modificaron
algoritmos, presets históricos, recursos pintados, recetas joven/maduro ni CLI.
«Centenario» designa una etapa gráfica, no una edad biológica calibrada.

## Entrega

Preset `presets/oak-growth/0.5.0/centenario.json`, versión0.5.0, altura nominal
15 m, madurez.95/vigor1.0. Semillas3100–3103 explícitas; corteza pintada existente.
Dos variantes por individuo: madera completa(`bare`) y tronco/primarias
(`scaffold`), con un material `Painted_Bark`. No hay follaje integrado.

| Semilla | Madera completa | Tronco/primarias | Madera + reserva1584 |
|---|---:|---:|---:|
|3100|4281|1004|5865|
|3101|4867|1004|6451|
|3102|4022|1004|5606|
|3103|4156|1004|5740|

La cota analítica de madera es5415; con1584 tris reservados para follaje llega
al máximo6999. Las sumas de la tabla son **presupuestos**, no árboles completos
exportados ni prueba de plenitud futura. No asignar aún un número final de
grupos ni garantizar esta densidad para la copa centenaria.

![Cuatro estructuras, cámara común](overview.jpg)

[Ocho variantes y cuatro vistas](wood.jpg),
[comparación de etapas](age-comparison.jpg).
Galería completa: `artifacts/roble-centenario/c1-madera-02/index.html`.

## Verificación

Nueve comprobaciones del lote correctas: cuatro validaciones de exportación,
repetición exacta de ambas variantes del piloto3100, identidad histórica de
ambas variantes centenario3100/maduro3100 y cuatro maderas distintas.
Cada una de las seis ejecuciones pasa además sus diez controles del ejecutor:
exportación/material, cota, reserva, altura nominal, cuatro órdenes,
conexiones de ejes, radios y uniones embebidas. Las uniones son por
solapamiento, no malla soldada. GLB finales y fuentes comprobados por SHA256.
Altura exportada15.003–15.006 m por grosor de puntas; nominal15 m.

Seis pruebas existentes `test_oak_periphery.py` correctas, incluidos presupuestos,
conservación de estructura y controles de otras semillas. Sin cambios en la
geometría compartida; no se repitió toda la suite del proyecto. Resultado y
comandos en `tests.txt`; inventario seleccionado en `summary.json`.

Primer intento dentro del sandbox: Blender exportó3100, pero quedó bloqueado
al cerrar el audio y el ejecutor lo terminó al límite de120 s. Intento fallido
conservado y registrado en `sandbox-failure.json`. El lote definitivo se generó
completo fuera del sandbox en una carpeta nueva, con validación correcta.

## Revisión visual y límites

48 capturas reales Godot,900×900,MSAA4:32 de los cuatro centenarios y sus
ablaciones, ocho del maduro O5 y ocho del piloto centenario a altura normalizada.
Frente, perfil, perspectiva y arriba. Inspección del agente de las48 miniaturas
en láminas y los cuatro frentes centenarios originales. No se declara revisión
nativa de cada captura ni aceptación artística del usuario.

Los cuatro centenarios comparten encuadre métrico, iluminación y fondo. La
comparación de etapas usa cámaras con escala relativa a altura nominal, sin
alterar geometría ni aplicar normalización anisótropa. Compara **maderas O5**:
el maduro de referencia no es la copa completa aprobada3.0.0 con sus ejes
centrales adicionales. El protocolo conserva entradas previas a captura y hashes.

Observaciones:

- Tronco corto, base ancha, ocho ramas principales bajas y extendidas; silueta
  más ancha que el maduro O5, con alcance y huecos diferentes entre semillas.
- Desde arriba persiste cierta organización radial; de frente/perfil aparecen
  cruces y solapamientos entre ramas. No se certifica ausencia de colisiones.
- Curvas angulosas, puntas muy finas y repetición de corteza visibles en las
  tomas cercanas. La copa desnuda no permite evaluar plenitud con follaje.

No se midió rendimiento ni se hicieron cambios de LOD, viento o escenarios.
**Siguiente paso autorizado:** preparar una rama representativa con el atlas
aprobado sobre la madera `bare`, y revisar su volumen antes de integrar el
árbol completo y tres controles. La aprobación C1 no aprueba follaje por adelantado.

## Reproducción

Carpetas nuevas; Blender/Godot fuera del sandbox cuando el audio o escritorio
lo requieran. Generación120 s y revisión180 s como máximo por subproceso.

```sh
python3 scripts/prepare_oak_centenarian_wood.py --output artifacts/roble-centenario/mi-c1 --stage generate
python3 scripts/prepare_oak_centenarian_wood.py --output artifacts/roble-centenario/mi-c1 --stage review
PYTHONPATH=src python3 -m unittest discover -s tests -p test_oak_periphery.py
```

La comprobación histórica lee `docs/evidence/oak-growth/o5/verification.json`;
no necesita GLB de ensayos anteriores para generar. El ejecutor exporta modelos
reconstruibles, fuentes y manifiestos con versiones/semillas/hashes. Git conserva
esta evidencia seleccionada; modelos, PNG completos y logs quedan regenerables.
