# Primera exploración de pasto pintado

Fecha:2026-11-04. Autorizada por el usuario después de consolidar los árboles
aprobados en el commit0db3f16. Cambio de alcance explícito:vegetación baja como
experimento independiente, sin abrir especies/edades de árboles ni F3 de bosque.

## G0 — primera mata y composición de muestra

Preparar una pintura RGBA compartida de cuatro matas, estilo mate y pincelada
coherente con los árboles aprobados. Imagen generada con ImageGen, con prompt y
fuente congelados; no atribuir pintura humana. Mantener atlas≤2048².

Construir una mata con tres láminas cruzadas fijas y ligeramente dobladas:
12 tris, un material, alfa.5/doble cara. Cuatro semillas7100–7103, escala de
referencia de aproximadamente.4 m; los límites son propios de la muestra, no
el techo6999 de los árboles. Mantener contratos, geometría pura y adaptadores
Blender/Godot separados. Validar entradas y tiempo por subproceso≤120/180 s.

Exportar GLB autocontenido y fuente Blender; comprobar textura, materiales,
geometría y determinismo. Revisar Godot desde varios ángulos y distancias,
fondo oscuro y sombras. Una pequeña composición fija bajo el roble maduro
aprobado comprueba escala/coherencia; suelo plano y colocación diagnóstica,
no terreno ni sistema de población procedural del mundo. Cuantificar las matas
sin atribuir rendimiento. Sin viento, LOD, colisiones ni catálogo de producción.

Entregar pintura, matas y composición para valoración artística. Si no funciona,
registrar el defecto y ajustar esta muestra antes de extender tipos de pasto,
arbustos o flores. No reutilizar automáticamente los controles de árboles.

## Archivos y evidencia

Fuentes bajo `src/treegen/`, `blender/`, `godot/`, `scripts/`, `configs/` y
`assets/pasto-pintado/`; salidas completas en `artifacts/pasto-pintado/` ignoradas.
Conservar solo pintura/receta de muestra y evidencia seleccionada en Git.

Resultado G0:PNG1254² original con cuatro matas; tres láminas dobladas/12 tris/un
material por ejemplar. Semillas7100–7103, cuatro GLB repetidos idénticos y raíces
geométricas en suelo.3 pruebas/20 checks correctos;28 capturas Godot inspeccionadas,
mata7100/contexto cercano originales. Composición96 matas/1152 tris de pasto
bajo roble maduro aprobado, con variación de escala/rotación y suelo diagnóstico.
Vista cenital revela estrella de tres planos; repetición, sombras y hoja ancha
por valorar. Pintura y aspecto pendientes del usuario, sin catálogo de producción
ni rendimiento medido. [Informe G0](../docs/evidence/pasto-pintado/g0/informe.md).

## Ajuste de muestra del 2026-12-29

Dentro de la [consolidación](consolidacion.md), conservar G0 y evaluar una
opción `--spread` con inclinaciones más variadas, separación mínima entre
matas y escena Godot reutilizable. Mismo atlas y presupuesto. Pendiente de
aprobación antes de ampliar especies o densidad. [Comparación](../docs/evidence/consolidacion/informe.md).
