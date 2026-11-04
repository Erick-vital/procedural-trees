# Contrato B1: blueprints y ejemplares, versión 1.0

Fecha: 2026-10-23. Implementado en `src/treegen/blueprints.py`, sin `bpy`,
sin generación de geometría ni ejecución de scripts desde las recetas.
[Plan](../plans/sistema-blueprints.md), [referencia B0](evidence/blueprints/b0/informe.md).

## Documentos e identidad

- [TreeBlueprint](../schemas/tree-blueprint.schema.json) describe una familia:
  `schema_version`, `id`, `version`, nombre/descripción, componentes, parámetros,
  apariencia, rangos editables, perfiles, perfil predeterminado y límites.
- [TreeInstance](../schemas/tree-instance.schema.json) pide resolver un ejemplar:
  identidad y versión exactas de blueprint, semillas explícitas `base` y `canopy`,
  perfil opcional y cambios opcionales de parámetros.
- No hay semillas en el blueprint ni en sus perfiles. La repetición de un
  ejemplar usa la receta exacta y las semillas de su petición.
- `id` usa minúsculas, dígitos y guion bajo; la versión usa `mayor.menor.parche`.
  No hay resolución implícita de una versión «latest».
- Los documentos no admiten campos desconocidos. Los cargadores rechazan claves
  repetidas, números no finitos y archivos mayores de 64 KiB. Semillas, conteos,
  profundidad y límites enteros requieren enteros reales, no booleanos ni `24.0`.

## Registro de componentes

El registro inicial solo acepta esta combinación existente:

| Responsabilidad | Identificador |
| --- | --- |
| Base, madera y moldes Q3 | `oak_geometry_nodes@0.4.0` |
| Ocupación, muestreo y soportes RF3 | `foliage-canopy@0.1.0` |
| Representación de seis rombos por conexión | `rf3-diamond-six@0.1.0` |

Son identificadores de capacidades de resolución. No son rutas de archivos,
imports dinámicos ni un nuevo motor de generación. La representación identifica
la regla RF3 existente; no crea un algoritmo adicional con geometría distinta.
Un nuevo componente requiere una estrategia explícita en código y pruebas de
compatibilidad; introducir otro texto en el JSON causa un rechazo.

La integración B2 está implementada en `blender/generate_blueprint.py` y el
ejecutor compartido. [Registro y reproducción](evidence/blueprints/b2/informe.md).
Los contratos históricos `TreeSpec` y `foliage-canopy` permanecen intactos.

## Parámetros, unidades y precedencia

`parameters.base` contiene los diez parámetros históricos Q3. Altura, radio y
escala de masas están en metros; inclinación en grados desde la vertical;
curvatura, asimetría y densidad son adimensionales. Incluye `foliage_density` y
`foliage_scale_m` porque **la base Q3 también define moldes invisibles**: esos
controles no son tamaño ni cantidad de las hojas RF3 finales.

`parameters.canopy` contiene los parámetros RF3 sin semilla ni versión:
`group_count`, `leaf_length_m`, `shell_depth_m`, `twig_radius_m`,
`tip_radius_ratio`, `profile_width_scale` y los cuatro `region_weights`.
Las longitudes son metros, los pesos y razones adimensionales. Añade
`layout_leaf_length_m`, en metros: escala explícita usada al planificar soportes.
Esto permite reducir la representación de hoja conservando la planificación.
Al resolver se separa de `canopy_spec`; no se añade al contrato RF3 histórico.

Orden de aplicación:

1. Parámetros predeterminados del blueprint.
2. `overrides` del perfil elegido, o `default_profile` si se omite la selección.
3. `overrides` de la petición del ejemplar.

Los cambios son parciales por campo, incluidos los pesos regionales: cambiar
solo `canopy.region_weights.east` conserva norte, sur y oeste.

Cada cambio de perfil o ejemplar debe figurar en `editable_ranges`, indexado por
ruta, por ejemplo `base.height_m` o `canopy.region_weights.east`. Se valida su
intervalo contra el contrato del componente, sus valores por defecto y los
valores resueltos. Un campo ausente de esa lista es fijo para el ejemplar;
editarlo exige una revisión de la receta. No hay cambios de componentes,
materiales ni límites desde una petición de ejemplar.

Los rangos declarados son **rangos permitidos de entrada**. No garantizan que
todas sus combinaciones sean viables o visualmente aprobadas. Cada perfil incluye
`validation.status` (`reference_only`, `experimental` o `verified_cases`) y enlaces
de evidencia. Son declaraciones de procedencia, no una certificación del cargador.
El resultado registra esa declaración y si los parámetros difieren del perfil;
un nuevo valor o semilla no hereda automáticamente la aprobación del piloto.

## Apariencia y límites conjuntos

`appearance` fija dos roles: `bark` y `leaf`, cada uno con `color_rgba`,
`roughness`, `metallic` y `double_sided`. Son factores de material, sin texturas;
alfa debe ser 1 y esta versión conserva los materiales de doble cara. La madera
de conexión usa las propiedades de `bark` como tercer material, igual que RF3.
La iluminación y las cámaras de evaluación pertenecen al protocolo de evidencia,
no a cambios de apariencia de un ejemplar.

RF3 en este contrato requiere:

- De 24 a 360 grupos, seis hojas por grupo y al menos una región con peso positivo.
- Densidad Q3 suficiente para producir moldes: `floor(4*density + .5) >= 1`,
  es decir, al menos 0.125. Un valor positivo menor también deja la copa sin guías.
- Techo de receta de hasta 12500 triángulos, tres materiales y hasta 120 s por
  generación. Un límite menor de tres materiales es incompatible con RF3.
- Cotas de componente: 8192 muestras y 2048 intentos de conexión. No son controles
  editables del ejemplar. La planificación seguirá fallando explícitamente si no
  puede completar las conexiones, aunque el presupuesto aritmético permita el caso.

Se calcula una cota antes de abrir Blender. Con sección de ocho lados y los
12/9/7 anillos actuales, madera Q3:

`188 + primarias × 140 + (primarias × 3 × 108 si profundidad = 2)`.

Se suman `group_count × 20`: ocho triángulos de conexión y doce de seis hojas.
Los pesos regionales pueden reducir el coste efectivo; la cota no anticipa ese
ahorro. Con once primarias y 264 grupos da 10572; doce primarias y 360 grupos
dan 12956 y se rechazan, aunque cada uno de esos cambios aislado sí quepa.

**Copa vacía no está soportada en la versión 1.0 de esta combinación.** Cero
grupos, cuatro pesos cero o ausencia de moldes se rechazan. No se cambia la
semántica de cero en algoritmos históricos. Admitir una copa vacía requerirá
una revisión explícita del contrato y pruebas de integración antes de B3.
Los cálculos previos no sustituyen la validación de la malla y del GLB final.

## Resultado de resolución y repetición

`resolve_blueprint(blueprint, instance)` no modifica las entradas y produce:

- Definición completa de blueprint, hash canónico, petición original, perfil y
  parámetros resueltos. Cambiar el catálogo después no pierde los valores usados.
- `base_spec` Q3 0.4.0 y `base_seeds` derivadas mediante el protocolo histórico
  `oak-v1`; `canopy_spec` RF3 con su semilla independiente.
- Escala de planificación, apariencia, límites y cota geométrica.
- Declaración de validación del perfil y hash canónico de toda la resolución.

El hash canónico ignora el orden de claves JSON, preserva valores y rechaza
números no finitos. Este resultado es un dato de resolución; todavía no es un
manifiesto de generación terminada. B2 añade ejecución, fuentes/entorno,
artefactos y validación final al manifiesto compartido `kind=blueprint`.

Uso de biblioteca con la receta y el ejemplar registrados en B2:

```python
from treegen.blueprints import load_blueprint, load_instance, resolve_blueprint

blueprint = load_blueprint("blueprints/roble_copa_ancha/1.0.0.json")
instance = load_instance("presets/blueprints/roble-copa-ancha-viejo-09.json")
resolved = resolve_blueprint(blueprint, instance)
```

`resolve_blueprint` sigue siendo una operación de datos. Para generar se usa
`runner.execute_blueprint` o la CLI `generate-blueprint`, documentada en el
[informe B2](evidence/blueprints/b2/informe.md). Los ejemplos de B1 en
`tests/test_blueprints.py` siguen siendo fixtures separados de la receta registrada.

## Validación B1

Las pruebas cubren la correspondencia exacta de entradas RF3, semillas,
precedencia, cambios regionales parciales, inmutabilidad, repetición desde una
definición congelada, cambios no permitidos y versiones desconocidas. Incluyen
una combinación que excede presupuesto aunque sus cambios aislados quepan,
copa vacía, guías ausentes, enteros estrictos y carga JSON inválida.

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -p test_blueprints.py -v
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

La suite completa contiene una prueba histórica de socket loopback que requiere
ejecución autorizada fuera del sandbox. B1 no genera geometría y sus pruebas
no constituyen validación visual ni generalización del primer tipo de árbol.

## Revisión B3: distribución 0.1.1 y receta 1.2.0

`foliage-canopy@0.1.1` conserva el muestreo, reparto y representación RF3, y
corrige las proyecciones que se separan al menos 0,1 mm de la triangulación real
Blender. Proyecta sobre la misma rama, con desplazamiento máximo de 1 mm; por
encima falla. La evaluación usa triángulos reales y distancia float64, con
la misma tolerancia final de 0,1 mm. La madera base permanece intacta.
El registro acepta explícitamente ambas versiones; la resolución guarda en
`canopy_spec.version` la seleccionada. Las recetas anteriores siguen en 0.1.0.

`roble_copa_ancha` 1.2.0 selecciona 0.1.1 y usa hoja joven de 0,45 m,
con planificación de 1 m, mismos soportes y conteos en los dos jóvenes de
control. No altera los perfiles de edad de las recetas 1.0.0/1.1.0.
[Resultados, límites y conservación del piloto](evidence/blueprints/b3-revision/informe.md).


## Uso y cierre B5

[Guía de uso](uso-blueprints.md): catálogo, rutas/ejemplares exactos, repetición,
comparación y extracción de entradas desde manifiesto. La selección no resuelve
“latest”. Los alias TreeSpec sin versión seleccionan Q3 0.4.0; Q3b se conserva
por rutas explícitas `presets/v0.4.1/`, sin alterar estos contratos de blueprint.
[Decisiones y verificación de cierre](evidence/blueprints/b5/informe.md).

## Ampliación 1.1: pino experimental

El 2026-10-24 se añade `pino_conico` 1.0.0. Los esquemas
`tree-blueprint-pine.schema.json` y `tree-instance-pine.schema.json` usan
`schema_version=1.1` y conservan la identidad, precedencia, semillas explícitas,
límites, carga estricta y resolución congelada del sistema. El contrato 1.0
y las recetas anteriores permanecen intactos. Receta y petición deben usar la
misma versión de contrato; 1.1 admite únicamente la combinación registrada
`pine-whorls@0.1.0` / `pine-distal@0.1.0` / `pine-needle-pairs@0.1.0`.

Parámetros de estructura en `base`: `height_m`, `base_radius_m`,
`crown_base_ratio` (altura relativa del primer piso), `whorl_count`,
`branches_per_whorl`, `crown_radius_ratio` (radio inferior relativo a altura),
`branch_rise_ratio`, `irregularity` y `secondary_length_ratio` (relativa a
la longitud de la primaria). Parámetros `canopy`: `needles_per_twig` (par),
`needle_length_m` y `needle_width_m`. Metros para dimensiones, enteros para
conteos y razones adimensionales para el resto. No hay moldes RF3 en esta ruta.

Con `N = whorl_count × branches_per_whorl`, la cota exacta actual es
`188 + N×124 + (N×5+1)×needles_per_twig×2`. Incluye tronco 12×8,
primarias 4×6, cuatro ramillas 3×4 por primaria, tapas y dos triángulos por
acícula. No hay muestreo por rechazo ni reintentos. Se rechaza superar el
presupuesto, cantidad impar, anchura de acícula mayor del 25 % de su longitud
o radio basal mayor del 4 % de la altura. Necesita dos materiales y mantiene
los techos globales 12500 triángulos/3 materiales/120 s.

La resolución 1.1 registra `base_spec` interno `pine-whorls@0.1.0`,
`canopy_spec`, semillas derivadas por SHA256 con prefijo explícito `pine-v1`,
parámetros y receta completos. No amplía TreeSpec ni la API histórica.
`seed(base,'foliage')` se conserva como procedencia de la base; la distribución
de acículas usa exclusivamente la semilla `canopy` explícita. La generación
valida el resultado con los roles `Pine_Bark` y `Pine_Needles`; las funciones
de evaluación conservan los roles históricos como predeterminados.

[Plan](../plans/blueprint-pino.md), [guía](uso-blueprints.md#pino-experimental),
[verificación y revisión visual](evidence/blueprints/pino/informe.md).

Revisión estructural posterior: el contrato 1.1 también admite
`pine-whorls@0.2.0` con la misma distribución/representación 0.1.0.
`pino_conico` 1.1.0 lo selecciona explícitamente; 1.0.0 conserva la estructura
0.1.0. La resolución registra la versión efectiva en `base_spec.algorithm_version`
y el adaptador despacha únicamente estrategias registradas. Mismos parámetros,
cota y semillas; no amplía los rangos ni incorpora otra representación de hoja.
[Comparación reproducible y límites](evidence/blueprints/pino-revision/informe.md).

## Ampliación 1.2: pino pintado PP4

`pino_conico` **2.0.0** usa los esquemas
`tree-blueprint-painted-pine.schema.json` y
`tree-instance-painted-pine.schema.json`, contrato **1.2**. Componentes exclusivos:
`pine-whorls@0.2.0` / `pine-path-groups@0.1.0` /
`pine-painted-crossed@0.1.0`. El ejecutor y la CLI son los comunes;
resolución, representación, recursos, adaptador Blender y evaluación permanecen
separados. Los contratos 1.0/1.1 y sus verificadores opacos no cambian.

Esta receta congela los parámetros de los cuatro casos conocidos de 12 m;
no permite overrides. `canopy.width_scale=1` sustituye a los parámetros de
acículas geométricas. `seeds.base` conserva los recorridos históricos;
`seeds.canopy` conserva la identificación de cada caso, pero no interviene en
la colocación determinista de un grupo por recorrido. `seeds.paint`, obligatoria
y separada, elige únicamente la fila del atlas mediante hash de semilla e ID
del soporte. No altera madera ni posiciones. Valor común de PP4: **2718**.

Con N primarias se retienen tronco y N tubos principales; se sustituyen las
4N secundarias con su follaje y las acículas de las primarias y el eje.
Hay `5N+1` grupos de 12 triángulos, sin billboard. Presupuesto:
`188 + 44N + 12(5N+1)`; N=48 produce **5192**, dos materiales.
Los anclajes usan t=0 en secundarias, .35 en primarias y .90 en el eje.
El follaje del eje termina antes de H; el tronco mantiene 12 m exactos.

`resources` fija rutas del catálogo y SHA256 de los PNG PP2. Se rechazan
recursos ausentes, alterados, fuera del catálogo o mayores del presupuesto;
la evaluación exige los mismos PNG embebidos, UV del atlas planificado,
normales válidas y triángulos exactamente iguales a los grupos/anclajes
resueltos. El manifiesto registra receta, parámetros, semillas, recursos,
fuentes, placements y firmas exportadas. No hay contactos ficticios por acícula.

El GLB lleva corteza opaca, follaje MASK .5, doble cara y rugosidad .95.
El adaptador `godot/painted_pine_asset.gd`, adjunto a la raíz importada,
aplica filtrado anisotrópico con mipmaps y sombras de ambas caras. Esos ajustes
del motor no son propiedades portables de glTF. El visor usa MSAA 4×;
el proyecto de destino debe configurarlo en su viewport si quiere reproducirlo.

[Resultado y límites PP4](evidence/pino-pintado/pp4/informe.md).


Revisión de volumen **2.1.0**: el contrato 1.2 también registra la pareja
`pine-path-groups@0.2.0` / `pine-painted-crossed@0.2.0`, sin admitir mezclas con
0.1.0. Mismos recursos, parámetros y madera; algoritmo de volumen puro separado.
Presupuesto `188+44N+12(9N+3)`; N=48 produce 435 grupos/7520 triángulos.
Múltiples grupos por soporte con IDs propios y `anchor_t` explícito; evaluación
contrasta todos los grupos/anclajes y conserva repetición de 2.0.0.
[Regla común, regresiones y revisión visual](evidence/pino-pintado/pp4-volumen/informe.md).


**2.2.0** registra `pine-painted-crossed@0.3.0` con distribución 0.2.0 y
optimizador `pine-wood-rings-0.1.0`: mismas guías, anillos adaptativos a 5 mm,
tapas basales retiradas solo si están contenidas en el tronco. Los anclajes
usan los recorridos originales, nunca la malla simplificada. UV de madera en
los anillos retenidos conservan longitud/perímetro originales. El presupuesto
7520 es una cota; coste real de madera variable por la misma tolerancia.
El ajuste de copa separado .98 axial/.94 transversal conserva todos los grupos
y registra el hash del grupo previo para verificar que no hay otras modificaciones.
[Validación y comparación](evidence/pino-pintado/pp4-madera/informe.md).

**2.3.0** registra `pine-painted-crossed@0.4.0` con distribución 0.2.0,
madera 2.2.0 idéntica y pentágonos de tres tris por plano. Transformación UV afín
conservada; expansión únicamente sobre transparencia del atlas congelado.
Cota `188+44N+6(9N+3)`; 4910 con N=48. Ajuste de copa adicional explícito:
longitud 1/anchura sqrt(.9), envolvente por grupo .9. Hash del grupo 2.2.0 y
factores en placements. Sin afirmar volumen físico de las superficies o unión.
[Validación y límites](evidence/pino-pintado/pp4-laminas/informe.md).

## Ampliación 1.5: abedul pintado

Receta `abedul_pintado@1.0.0`, esquemas
`tree-blueprint-birch.schema.json` / `tree-instance-birch.schema.json`.
Componentes exclusivos `birch-crown@0.1.0`, `birch-twig-groups@0.1.0` y
`birch-painted-crossed@0.1.0`. Ejecutor/CLI compartidos, algoritmos puros,
adaptador Blender y auditoría de exportación separados. Contratos anteriores
conservados; mezclar componentes con otras familias se rechaza.

Perfil inicial `adulto`, altura fija 10 m y `editable_ranges={}`; no se aceptan
overrides. Base: radio, inicio/anchura de copa, cantidad de primarias y
secundarias, caída e irregularidad. Copa: longitud y grupos por secundaria.
Las cotas individuales del esquema no autorizan superar el presupuesto conjunto.

Para N primarias, S secundarias por primaria y G grupos por secundaria:

`T_max = 204 + 104 + N(108 + 20S) + 6[N(2 + SG) + 3]`.

Incluye tronco 13 anillos/8 lados, cuatro raíces 3/5, primarias 9/6,
secundarias 3/4, tapas y tres planos de dos tris por grupo. N=18/S=5/G=4:
**6446 tris de cota**, 399 grupos y dos materiales. Contrato exige ≤6999 tris,
exactamente dos materiales y ≤120 s/generación. Simplificar anillos puede
reducir el coste, pero no se descuenta ese ahorro de la cota previa.

Semilla `base` deriva streams por el protocolo SHA256 existente `oak-v1`;
el nombre histórico del protocolo no implica reutilizar estructura de roble.
`canopy` controla anclajes, longitudes y orientación de grupos sin tocar madera.
`paint` elige variante de atlas por ID. Cambiar pintura conserva ejes/anclajes
y madera; puede cambiar soportes transparentes y su recorte por variante.
Los tres streams quedan explícitos en resolución/manifiesto.

Recursos fijos con SHA256: corteza, atlas RGBA y metadatos de regiones/anclajes
en `assets/abedul-pintado/v0.1.0/`. Repetición reutiliza esos PNG congelados.
Representación de la rama aprobada: tres planos con inclinación .44 rad,
recorte .5, doble cara, rugosidad .95; Godot aplica mipmaps, filtrado y sombras.
Los grupos próximos al ápice limitan longitud para mantenerse bajo la altura.

Madera de copa: eliminación selectiva de anillos con error de correspondencia
radial ≤5 mm contra todo el tramo, extremos/tapas/UV retenidos. Tronco y raíces
sin simplificar. Los recorridos de anclaje permanecen originales; esta cota
no certifica identidad de superficies ni todos sus contactos.

La auditoría reconstruye la receta y exige caras/UV de madera y follaje exactos,
PNG embebidos, materiales, normales unitarias y conteos. Altura se comprueba
sobre madera. Cuatro semillas verificadas no acreditan naturalidad para todos
los casos; aceptación de pintura/rama separada de la del árbol completo.
[Resultados y reproducción](evidence/abedul-pintado/arbol-01/informe.md).

## Ampliación 1.6: sauce de copa colgante

Receta `sauce_colgante@1.0.0`, esquemas nuevos
`tree-blueprint-willow.schema.json` / `tree-instance-willow.schema.json`.
Componentes exclusivos `willow-weeping@0.1.0`, `willow-hanging-groups@0.1.0`
y `willow-painted-crossed@0.1.0`. Contratos anteriores conservados; no se admite
mezclar componentes de sauce con otros contratos. CLI y ejecutor compartidos.

Perfil inicial adulto de 10 m, parámetros cerrados y sin overrides. Semillas
`base` (streams de estructura derivados por el protocolo existente), `canopy`
(anclajes, longitud y fase de grupos) y `paint` (variante por ID estable).
Recursos fijos y hashes en `assets/sauce-pintado/v0.1.0/`, aprobados en pintura y
rama. Tres planos fijos con inclinación .22 rad; tallo superior anclado al eje
de su soporte, crecimiento descendente. Recorte .5, doble cara, rugosidad .95.

Para N primarias, S secundarias por primaria y G grupos por secundaria:

`T_max = 188 + 104 + N(80 + 28S) + 6[N(3 + SG) + 3]`.

Incluye tapas, tronco de doce anillos/ocho lados, cuatro raíces 3/5, primarias
7/6, secundarias 4/4 y tres planos de dos tris por grupo. N=12/S=8/G=4:
**6478 tris, 423 grupos, 113 recorridos de madera y dos materiales**. Cota previa
independiente de semillas y simplificación; rechaza exceso antes de mallar.
Límites: 6999 tris, dos materiales, generación ≤120 s. Recursos ≤2048².

Las bifurcaciones se concentran debajo de una copa ancha; primarias ascendentes
y arqueadas, con ápice interior y extremos descendentes, sin pisos de pino.
Normalización común solo de Z para ejes y mallas de madera: altura exacta 10 m,
XY y radios nominales conservados; las secciones pueden resultar elípticas.
Simplificación de primarias con error ≤5 mm y extremos/tapas/UV protegidos;
tronco, raíces y secundarias finas conservan anillos. En los cuatro casos no
se eliminan anillos: el presupuesto ya se cumple con la topología inicial.

Antes de registrar/exportar, vértices y ejes de grupos se fijan a doce decimales
para evitar discrepancias de último bit entre Python 3.13 de Blender y 3.14 del
ejecutor. Auditoría del GLB float32 mantiene comparación exacta de caras y UV,
normales finitas/unitarias, canales de pintura, materiales y procedencia.
La altura se audita sobre vértices de madera; `dimensions_m` incluye todos los
márgenes transparentes y `wood_height_m` informa la altura nominal.

Solo cuatro semillas y un perfil verificados. No certifica todos los contactos,
naturalidad o rendimiento; aceptación del árbol completo separada de la rama.
[Resultados y reproducción](evidence/sauce-pintado/arbol-01/informe.md).

### Revisión de sauce 1.1.0, componentes 0.2.0

Contrato 1.6 ampliado solo en capacidades de esta especie: estructura,
distribución y representación admiten triples de versión 0.1.0 o 0.2.0 y se
rechazan combinaciones mixtas. Resolución, ejecutor, API y exportador existentes
conservados. Las rutas 0.1.0 mantienen geometría/receta idénticas; 1.0.0 se
conserva como referencia técnica rechazada artísticamente.

0.2.0 usa un tronco corto (`crown_base_ratio` fija su altura antes de normalizar),
con primarias divergentes Bézier de alturas, alcances y controles diferentes.
Tres secundarias de copa por primaria; las restantes forman hebras largas.
No hay continuación central del tronco. Normalización Z y cuantización de
registro a doce decimales, incluida la nueva madera, mantienen determinismo.

Copa y cortina reciben reglas diferentes: orientaciones volumétricas y ancho
afín ×1.75–2 en copa, frente a caída y ancho ×.75–1 en cortinas, con tamaño
decreciente hacia la punta. Transformación alrededor del tallo, UV y PNG
conservados. No se afirman hojas de forma idéntica al aplicar esa escala.
Se añaden cinco grupos por primaria y por secundaria de copa respecto al
presupuesto anterior:

`T_max_0.2 = T_max_0.1 + 30N(1 + min(3, S))`.

Perfil cerrado N=8/S=10/G=5: **3172 madera + 3522 follaje = 6694 tris**,
307 grupos de copa y 280 de cortina, dos materiales. El presupuesto se
selecciona por versión antes de generar, sin confiar en simplificación posterior.
Pintura 0.1.0 conservada y muestra de rama 0.2.0 seleccionada por delegación;
árbol revisado aprobado artísticamente en el perfil/casos presentados;
[aceptación](evidence/sauce-pintado/revision-01/user-acceptance.json).
[Resultado y comparación](evidence/sauce-pintado/revision-01/informe.md).


### Roble de copa libre3.0.0, contrato1.7

`roble_copa_ancha@3.0.0` registra la versión OF11 aprobada, con componentes
`oak-growth-central@0.1.0`, `oak-central-groups@0.11.0` y
`oak-central-crossed@0.11.0`. Perfil maduro fijo:12 m nominales de madera,216
grupos, atlas histórico de roble; los parámetros no son editables. Semillas
explícitas base/distribución/pintura se conservan sin derivaciones nuevas.
El piloto3100/17/2718 reproduce GLB OF11 exactamente:5745 tris/778 láminas/2 materiales.

La preparación se ejecuta en Python anfitrión y escribe geometría derivada del
blueprint resuelto, no un archivo de geometría externa elegido por el usuario.
Se registra su hash y se comprueba antes de mallar en Blender; la validación
reimporta GLB y verifica presupuesto, materiales, recursos, contactos pintados y
protección del cilindro inferior hasta0.62H. Tiempo compartido≤120 s, máximo6999 tris.
La altura nominal se verifica sobre madera; se conservan los bounds completos
de13.374 m del piloto aprobado, sin recortar o normalizar las láminas.

La aprobación es del piloto; otras semillas se validan o rechazan durante la
generación, y no se afirman nuevos rangos/edades. Rutas1.0–1.6 y recetas previas
permanecen disponibles con sus contratos. [Uso](uso-blueprints.md).

## Contrato1.8 — roble joven O5

Esquemas `schemas/tree-blueprint-young-oak.schema.json` y
`schemas/tree-instance-young-oak.schema.json`; perfil `joven` fijo de5 m,
`oak-growth-young@0.5.0`, sin overrides ni rangos nuevos. Dos alternativas
compatibles del mismo contrato, con distribución/representación emparejadas:

| Receta | Componentes chains/crossed | Grupos | span/H | radio núcleo/H | Cota tris |
|---|---|---:|---:|---:|---:|
|3.1.0 histórica|0.1.0/0.1.0|144|.10|.25|6279|
|3.2.0 experimental|0.2.0/0.2.0|264|.16|0|6999|

No se mezclan versiones ni parámetros entre alternativas; no se intercambian
con los centrales1.7 ni recetas históricas. Madera O5 aprobada, seis tris por
grupo, dos materiales y techo contractual6999.0.1.0 limita el reparto por
capacidad y reasigna;0.2.0 garantiza cupo distal por eje, incluido líder, y
reparte por longitud/vigor con capacidad acotada. Rechazar si falta capacidad,
colocación válida o presupuesto. La regla nueva no altera la resolución3.1.0.

Preparación en anfitrión con hashes de resolución/preset/geometría; exportación
Blender y auditoría de caras/UV/contactos del GLB separadas. Registra cupos,
fuentes y semillas independientes. La evidencia y aceptación artística se
documentan aparte; recetas congeladas con metadato experimental. El lote J3
3100–3103 de3.2.0 está [aprobado](evidence/roble-joven/j3/user-acceptance.json),
sin extender la aceptación a otras semillas.3.2.0 responde
a la petición de más follaje/volumen, sin modificar madera ni PNG aprobados.


## Contrato1.9 — roble centenario O5

Esquemas `schemas/tree-blueprint-centenarian-oak.schema.json` y
`schemas/tree-instance-centenarian-oak.schema.json`. Receta3.3.0, perfil
`centenario` fijo15 m, sin overrides. Componentes registrados
`oak-growth-centenarian@0.5.0`, `oak-centenarian-groups@0.1.0` y
`oak-centenarian-crossed@0.1.0`; solo se admite esa combinación, sin mezclarlos
con joven1.8/maduro1.7. Los contratos y recetas anteriores siguen disponibles.

264 grupos/1584 tris de follaje,span/H.16,núcleo0, madera máxima5415 y cota
completa6999/dos materiales. Rechazar entradas fuera del contrato, falta de
capacidad o trabajo que exceda cotas. La distribución completa conserva IDs,
semillas y geometría de la muestra C2 aprobada, incluida3100/p:0. Madera bare C1
íntegra; scaffold solo evidencia de diagnóstico. Preparación anfitrión separada
de Blender y auditoría GLB de caras/UV/PNG/contactos. La aprobación C2 no
anticipa la aceptación artística de los árboles completos.


Ampliación compatible1.9 para C4/3.4.0: componentes base0.6.0/distribución y
representación0.2.0, sin mezclarlos con0.5.0/0.1.0 de3.3.0. Misma parametría
fija15 m/264 grupos; regla nueva limita madera O5 de entrada a5178 tris y añade
exactamente237 en nueve ramas de tres ejes centrales:5415+1584=6999. No recorta
madera para cumplir la cota. Rechaza seeds que excedan el nuevo límite aunque
sean válidas en la receta anterior. Reserva54 grupos centrales y210 por brazos.
Uno/dos brazos con fatiga y dos focos activos derivados de la semilla base;
distribución, tamaños y puntas reflejan el sector. No es simulación fisiológica.
Madera original como subconjunto exacto, pinturas compartidas sin modificar;
C2/C3 históricas conservadas, nueva aceptación artística del lote pendiente.

C5/3.4.1 conserva componentes y geometría C4/3.4.0. El contrato1.9 admite
un segundo catálogo completo de pintura: `assets/roble-centenario/v0.1.0/`
con `foliage.png` y `source-foliage.png`; corteza, plantillas y distribución de
UV fuente siguen históricos. No se admiten mezclas de atlas nuevo con fuente
histórica ni rutas arbitrarias. Preparación, adaptador Blender y auditoría de
contactos usan el recurso resuelto y sus hashes; alfa de atlas idéntico al
histórico para conservar los anclajes. Las otras recetas mantienen su catálogo.

C6/3.5.0 amplía1.9 con distribución/representación centenarias0.3.0, emparejadas
con base0.6.0. Conserva cotas C4, madera y extensión central; modera fatiga en
los210 grupos sectoriales y conserva54 centrales exactos. Las combinaciones
0.2.0 y0.1.0 históricas siguen resolviéndose por sus módulos originales.
