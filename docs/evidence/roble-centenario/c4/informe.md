# C4 — copa central y fatiga por sectores del centenario

Fecha:2026-11-04. **Implementado y verificado; aceptación artística pendiente**.
Petición del usuario: más follaje cerca de la copa como el adulto, con menor
vigor en algunas terminaciones, uno/dos brazos relativamente desnudos y focos
fuertes de masa en otros sectores. C3 queda como referencia con cambios
solicitados:[revisión](../c3/user-review.json).

## Resultado y comparación

Receta nueva experimental `roble_copa_ancha@3.4.0`, contrato1.9 compatible,
base0.6.0/distribución y representación0.2.0. Centenario fijo15 m,semillas
3100–3103,distribución17/pintura2718. No se ajustaron reglas por individuo.

| Semilla | C3 tris | Madera C4 | Follaje | C4 tris | Centro alto:anclajes C3→C4 |
|---|---:|---:|---:|---:|---:|
|3100|5865|4518|1584|**6102**|1→44|
|3101|6451|5104|1584|**6688**|5→50|
|3102|5606|4259|1584|**5843**|6→44|
|3103|5740|4393|1584|**5977**|5→58|

Todos conservan264 grupos/792 láminas y dos materiales. «Centro alto» cuenta
anclajes a radio<.30H y altura>.52H; es una medida reproducible de ubicación,
no volumen físico, cobertura opaca ni aceptación artística.

![C3 arriba; C4 centro y fatiga abajo, mismas cámaras](top-comparison.jpg)

[Comparación perspectiva/arriba](comparison.jpg), [vista general](overview.jpg),
[distancias](distance.jpg), [madera completa](wood.jpg).
Galería:`artifacts/roble-centenario/c4-fatiga-01/index.html`.
Modelos:`artifacts/roble-centenario/c4-fatiga-01/trees/centenario-3100/tree.glb`
y equivalentes3101–3103, con blend editable y manifiestos.

## Solución central derivada del adulto

OF11 añadía tres ejes centrales reales y trasladaba24 grupos hacia su madera
alta. C4 conserva ese principio de contacto físico, con una adaptación nueva
y ligera al centenario:un eje ascendente desde el tronco y dos desde primarias
interiores con vigor. Selección angular finita de16 candidatos para el primero,
y búsqueda acotada sobre primarias existentes para los otros; no soportes flotantes.
Los brazos fatigados no se utilizan como base de los ejes nuevos.

Tres ejes con dos laterales cada uno:nueve ramas nuevas, **237 triángulos**.
Raíces ajustadas/embebidas sobre padres copiados; **toda la madera bare original
permanece idéntica**, como subconjunto del nuevo árbol. No se presenta como una
madera completa sin cambios:se añadieron estos soportes expresamente solicitados.
Horquillas bajas originales y uniones siguen visibles.

Se reservan**54 grupos** centrales,seis por rama nueva,tamaño nominal.185H,
con láminas inclinadas fijas. Búsqueda hasta12 orientaciones por grupo; ningún
vértice de lámina central baja de.45H(6.75 m), ni el follaje supera1.18H.
Los contactos se mantienen en raíces opacas del atlas actual. La masa central
es mayor y alta, sin añadir láminas sin madera de unión.

## Fatiga desigual y focos activos

La semilla estructural determina uno/dos brazos fatigados; si son dos, la regla
elige el segundo por cercanía angular del extremo al primero. Se escogen dos
focos activos alejados angularmente de ese sector. No se usan listas especiales
para las cuatro semillas. Es una dirección artística, no una simulación de
senescencia, enfermedad, edad o vigor biológico calibrados.

Los210 grupos restantes se reparten por longitud/vigor ponderados por sector:
fatigado.10,normal.85,activo1.8. Escala de grupo:fatigado.62,normal1.02,activo1.14.
En fatigados se excluyen terminales de orden4 y los anclajes quedan antes de
.70 del eje; no se garantiza un grupo en cada punta. Se mantienen pequeños
restos de follaje interior, sin cortar ramas para simular desnudez.

| Semilla | Brazos fatigados:grupos C3→C4 | Focos activos C4:grupos |
|---|---|---|
|3100|p:0:42→4|p:4:43,p:6:39|
|3101|p:2:25→2,p:6:44→4|p:1:51,p:5:65|
|3102|p:1:24→2|p:0:55,p:7:59|
|3103|p:0:45→4,p:6:50→5|p:5:47,p:7:60|

Los cupos exactos y coeficientes quedan en `summary.json`. Las cifras anteriores
proceden de los manifiestos/distribuciones, no de una apreciación a ojo.
El follaje no se distribuye homogéneamente ni se cubren todas las terminaciones.
La muestra C2 aprobada permanece histórica; su distribución exacta no restringe
esta nueva corrección explícita de centro/fatiga. Las pinturas siguen intactas.
La propuesta de pintura centenaria separada, si existe en el workspace, no se
integra aquí:la revisión C4 se compara con los mismos atlas aprobados de C3.

## Presupuesto y contratos

Para conservar264 grupos/1584 tris de follaje y237 tris de soporte, la nueva
ruta limita madera base a**5178**, frente a5415 en3.3.0:
`5178+237+1584=6999`. Rechaza entradas que no caben, sin recortar madera,
reducir silenciosamente grupos ni relajar límites. Los cuatro controles caben;
no se certifican todas las semillas O5 para esta nueva ruta. Componentes
0.5.0/0.1.0 históricos siguen disponibles, sin mezclarlos con0.6.0/0.2.0.

CLI/API/F4 integradas. Entradas congeladas antes de generar en `plan/`, cuatro
explicaciones por ejemplar; interpretación del chat sin llamada independiente
a otro modelo. Las recetas anteriores no cambian y no hacen falta resultados
previos para generar desde recursos. La comparación usa C3 como referencia.

## Verificación técnica

**40 comprobaciones de cierre y378 pruebas en80 archivos correctas**:

- Cuatro GLB repetidos byte por byte idénticos y geometrías distintas, mismas
  entradas y fuentes; todas las exportaciones pasan auditoría de caras/UV,
  contactos/uniones, materiales, PNG y presupuestos.
- Cada cara/atributo float32 de la madera C3 original está contenido exactamente
  en C4; ramas y mallas originales iguales antes de las nueve añadidas. Aumento
  exacto237 tris de madera por caso, sin madera previa eliminada.
- 54 grupos centrales, protección inferior6.75 m, incremento de anclajes altos
  interiores y uno/dos brazos fatigados reducidos a menos del35 % del cupo C3.
- Contactos pintados opacos sobre madera real correctos, máximo error del lote
  **.000761 mm**, inferior a.01 mm. Uniones por solapamiento, no soldadas.
- Atlas/PNG idénticos, materiales doble cara, follaje MASK.5, rugosidad.95 y
  dos materiales. No se alteró color, textura ni shader para simular fatiga.
- C3/3.3.0,joven3.2.0 y maduro3.0.0 regenerados:GLB idénticos a las referencias
  previas. Cinco pruebas nuevas cubren soportes, madera intacta, fatiga/centro,
  cotas/contratos y determinismo/semillas.

## Revisión visual y límites

**120 capturas reales Godot**:92 de C4(23 por árbol) y28 de C3(siete por árbol),
con las mismas cámaras y luces por pareja. Inspección de las120 miniaturas en
láminas, cuatro frentes C4 originales900×900 y arriba original del piloto.
No se declara inspección nativa de cada captura ni aprobación artística.

Protocolo congelado antes de capturar. MSAA4, mipmaps/anisotropía y sombras
explícitas, perspectiva provisionalFOV50° y tres distancias; farclip dinámico
heredado de C3 para que no desaparezca el árbol por el tamaño del encuadre.
Motor/GPU y hashes de adaptación en los protocolos y `summary.json`.

La comparación muestra mayor masa central alta y focos activos más plenos,
con brazos/puntas desnudos claramente distintos según semilla y ángulo.
Se mantienen huecos amplios entre sectores, cruces de madera y algunos cantos
y repeticiones de pintura. El centro no se convierte en esfera uniforme.
La iluminación altera la lectura del follaje; sombras presentes con algunos
extremos recortados. Lejos disminuye el detalle. Sin evaluar movimiento,
parpadeo subpíxel,coste de alfa,FPS,viento o LOD.

**Siguiente paso:valoración artística C4**. No se atribuye mejora de rendimiento
ni se hacen nuevos benchmarks. La comprobación geométrica no demuestra por
sí misma naturalidad, envejecimiento creíble o aceptación del usuario.

## Reproducción

Carpetas nuevas; Blender/Godot y prueba API local fuera del sandbox cuando
sea necesario. Generación≤120 s y revisión/pruebas≤180 s por subproceso.

```sh
PYTHONPATH=src python3 -m treegen plan-blueprints blueprints/roble_copa_ancha/3.4.0.json --request configs/language/roble-centenario-c4-v1.json --output artifacts/roble-centenario/mi-c4/plan
PYTHONPATH=src python3 -m treegen generate-blueprint-plan artifacts/roble-centenario/mi-c4/plan --output artifacts/roble-centenario/mi-c4/trees
PYTHONPATH=src python3 -m treegen generate-blueprint-plan artifacts/roble-centenario/mi-c4/plan --output artifacts/roble-centenario/mi-c4/repeat
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/3.3.0.json --instance presets/blueprints/roble-centenario/centenario-3100.json --output artifacts/roble-centenario/mi-c4/regression-330 --no-render
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/3.2.0.json --instance presets/blueprints/roble-joven-volumen/joven-3100.json --output artifacts/roble-centenario/mi-c4/regression-320 --no-render
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/3.0.0.json --instance presets/blueprints/roble-central/maduro-3100.json --output artifacts/roble-centenario/mi-c4/regression-300 --no-render
python3 scripts/verify_oak_centenarian_fatigue.py --output artifacts/roble-centenario/mi-c4 --stage audit
python3 scripts/verify_oak_centenarian_fatigue.py --output artifacts/roble-centenario/mi-c4 --stage review
python3 scripts/run_tests_bounded.py --output artifacts/roble-centenario/mi-c4/tests
```

La comparación necesita C3 de `artifacts/roble-centenario/c3-completo-01/` o
`--baseline`; reproducirlo según su informe si falta. GLB/blend/PNG completos y
logs son regenerables; Git guarda evidencia seleccionada y rutas de reproducción.
