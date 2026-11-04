# Estado del proyecto
Última actualización: 2026-11-04.
## Situación actual

[Sistema de blueprints](plans/sistema-blueprints.md): **B0–B5 cerrado técnicamente**.
Dos tipos al cierre B5; catálogo actual: cinco tipos/veintitrés recetas, incluido sauce.
[F4 lenguaje natural](plans/f4-lenguaje-blueprints.md): **cerrado y aprobado por el usuario**.
[Arquitectura O5/OF11](plans/arquitectura-roble.md): **familia madura3100–3104 aprobada**; registrada como roble3.0.0 con tres ejes ascendentes. O1–O5/OF8–OF10 históricos conservados.
[Sauce pintado](plans/sauce-pintado.md): **1.1.0 cerrado y aprobado; 1.0.0 rechazado artísticamente**.
[Transiciones](plans/transiciones-estacionales.md): **T0–T6 cerradas y lote aprobado; entrega 0.1.0**.
[Abedul](plans/abedul-pintado.md) 1.0.0 integrado/verificado/aprobado.
Roble 2.2.0 cerrado: piloto/joven/adulto/viejo **6812/3132/5820/6900 tris**.
[Resultado y reproducción](docs/evidence/roble-pintado/integracion-madera-01/informe.md).
Pino [PP1–PP4](plans/pino-pintado.md) cerrado: **2.3.0 aprobado**, cuatro casos.
Base: [blueprint de pino](plans/blueprint-pino.md), implementado y revisado en
**1.1.0**; revisión artística del usuario pendiente, acículas conservadas allí.
[Comparación y resultados](docs/evidence/blueprints/pino-revision/informe.md).
[Guía de uso](docs/uso-blueprints.md), [cierre B5](docs/evidence/blueprints/b5/informe.md).
Viejo-09 RF3 y perfiles joven/adulto/viejo de B3 revisada aprobados por el usuario.
Aprobación B3 del 2026-10-23, incluida hoja joven .45 m: [decisión](docs/evidence/blueprints/b3-revision/user-acceptance.json).
Copa columnar experimental. **RF5 ejecutada y verificada: 30/30**, receta
1.2.0, diez por edad; **aprobación artística del lote registrada** el 2026-10-23.
[Aceptación RF5](docs/evidence/rediseno-follaje/rf5/user-acceptance.json).
[Informe y galería seleccionada](docs/evidence/rediseno-follaje/rf5/informe.md).

Objetivo v1: treinta robles low-poly reproducibles/exportables a GLB y evaluación
IA para parámetros/reglas/simplificación. Infraestructura F0–F2 verificada;
F4 adaptada al chat, verificada y aprobada; F5 verificada técnicamente; F6 pendiente. Bosques/mapa/terreno diferidos.
El [plan v1](plans/v1-generador-arboles.md) conserva ese alcance separado.
[Rediseño de follaje](plans/rediseno-follaje.md): RF3 aprobada; integración B2 y
controles RF4/B3 y lote RF5 verificados y aprobados. **Rediseño cerrado para
la familia ensayada**, como alternativa explícita a Q3.

## Avances verificados

- Sauce **1.1.0**, contrato 1.6/componentes 0.2.0: cuatro casos **6694 tris/dos
  materiales**, 587 grupos; tronco corto, brazos distintos, copa y cortinas separadas.
  Pintura conservada, rama sustituida por delegación; **214 pruebas**, ocho defectos
  rechazados, repetición/CLI idénticos y cinco regresiones exactas, incluido 1.0.0.
  120 capturas Godot nuevas revisadas y 30 de referencia idénticas. **Arte aprobado**.
  [Informe y comparación](docs/evidence/sauce-pintado/revision-01/informe.md).
  [Aceptación final](docs/evidence/sauce-pintado/revision-01/user-acceptance.json).
- Abedul **1.0.0**, contrato 1.5: adulto 10 m, cuatro semillas **6278/6278/6278/6254
  tris**, 399 grupos/1197 planos, dos materiales, PNG de rama 0.1.0 conservados.
  155 pruebas, ocho defectos rechazados, repetición/CLI con GLB idéntico,
  regresiones roble/pino/columnar exactas y 80 capturas Godot inspeccionadas.
  [Informe y aceptación](docs/evidence/abedul-pintado/arbol-01/informe.md). Arte aprobado.
- Pino PP1–PP3: dirección A/cruzadas elegidas; atlas/corteza 0.1.0 y materiales
  Godot verificados. [Pintura](docs/evidence/pino-pintado/pp2/informe.md), [materiales](docs/evidence/pino-pintado/pp3/informe.md).
- Roble **2.2.0** integrado: contrato 1.4, representación 0.2.0; solo secundarias
  simplificadas a 20 mm. Cuatro casos **6812/3132/5820/6900 tris**; dos materiales,
  264 grupos/792 láminas. Tronco/primarias/soportes/follaje exactos; atlas y pintura
  conservados. 145 pruebas, 16 checks, repetición y CLI con GLB idéntico;
  piloto coincide con candidata aprobada, regresiones 2.1.0/pino/columnar exactas.
  288 capturas Godot; nueve láminas inspeccionadas. Cambios leves de secundarias,
  contactos no certificados universalmente. [Informe](docs/evidence/roble-pintado/integracion-madera-01/informe.md).
  Histórica 2.1.0: 7836/3996/6812/7780, atlas rehorneado RGBA idéntico;
  [integración de tres láminas](docs/evidence/roble-pintado/implementacion-01/informe.md).
- Pino PP4 histórico: 2.0.0 ralo según usuario; 2.1.0 aumentó volumen y 2.2.0
  simplificó madera, antes de 2.3.0 aprobado. Fuentes y regresiones conservadas:
  [inicial](docs/evidence/pino-pintado/pp4/informe.md),
  [volumen](docs/evidence/pino-pintado/pp4-volumen/informe.md),
  [madera](docs/evidence/pino-pintado/pp4-madera/informe.md).
- Cruzadas **2.3.0**, representación 0.4.0: **12→6 tris/grupo**, 435 grupos,
  follaje 5220→2610 y total **4518–4554**. Madera/PNG/guías 2.2.0 idénticos.
  Petición posterior: anchura sqrt(.9), longitud/anclajes fijos; −10 % de
  envolvente por grupo (no volumen físico de unión). 119 pruebas y 51 checks;
  repetición y regresiones exactas, 144 capturas reales revisadas. Topología
  aislada: diferencia de máscara ≤0,151 % del área en 36 pares; sin identidad
  absoluta de píxeles. [Informe](docs/evidence/pino-pintado/pp4-laminas/informe.md).
- Benchmark **1.1.0 → 2.3.0**: 24 mediciones Godot/RTX 5060, 1080p/MSAA4/sombras,
  1/128/512 instancias, cuatro repeticiones. 128: 353→589 FPS; 512: 126→228 FPS,
  tiempo por cuadro −40,0/−44,9 %, consistente en cuatro parejas. Un árbol sin
  ganancia útil. Tres pruebas del arnés, auditoría y seis capturas revisadas.
  [Informe, condiciones y reproducción](docs/evidence/pino-pintado/rendimiento-v11/informe.md).
- B0: referencia RF3 aprobada, congelada y reproducida. 133 archivos auditados,
  105 fuentes recuperables de Git. [Informe](docs/evidence/blueprints/b0/informe.md).
- B1/B2: contratos estrictos, registro, resolución determinista y ejecución
  integrada desde fuentes sin ensayos previos. `roble_copa_ancha` 1.0.0 reproduce
  GLB B0 idéntico y doce vistas Godot idénticas; 70 pruebas.
  [Contrato](docs/contrato-blueprints.md), [B2](docs/evidence/blueprints/b2/informe.md).
- B3 revisada: receta 1.2.0, joven .45 m sin cambiar soportes/raíces; contactos
  contra triángulos reales en float64 y proyección 0.1.1 acotada. 22 éxitos,
  tres rechazos previstos, cuatro repeticiones idénticas, 80 pruebas;
  22 GLB reimportados y 270 capturas reales. Madera/normales/corteza iguales
  a siete Q3; piloto intacto. [Informe](docs/evidence/blueprints/b3-revision/informe.md).
- B4: `arbol_copa_columnar` 1.0.0, 12 m, piloto 4100/controles 4101–4103 y copa 73.
  Reutiliza los tres componentes y ejecutor, sin algoritmo geométrico nuevo.
  Diez generaciones, cuatro repeticiones idénticas, 83 pruebas, 12 GLB Godot
  y 108 capturas. Primer GLB idéntico a B0.
  [Identidad/reutilización](docs/evidence/blueprints/b4/informe.md).
- B5: guía, catálogo y selección histórica explícitos. 85 pruebas y siete
  generaciones CLI en copia sin resultados/evidencia previos; cuatro
  comparaciones exactas, incluida repetición desde manifiesto. Roble/columnar
  idénticos a B0/B4. Alias Q3 y versión explícita idénticos. Sin capturas nuevas.
  [Cierre](docs/evidence/blueprints/b5/informe.md).
- B5: finalización TreeSpec inicializa `files_sha256`; regresión probada y GLB idéntico.
- RF5: treinta casos Q3 con follaje RF3, sin retoques por semilla ni fallos;
  88 pruebas, 74 comprobaciones, tres repeticiones idénticas y viejo-09 igual a B0.
  Madera/normales/corteza iguales a Q3 en treinta GLB; 7920 inserciones válidas
  sobre GLB reimportados. 60 escenas Godot (30 copas/30 maderas), 360 capturas;
  láminas de todos los casos revisadas. Joven/adulto/viejo: 7324/9644/10572
  triángulos. Generación 2.584–3.994 s; receta y componentes intactos.
  Lote aprobado por el usuario.
  [RF5](docs/evidence/rediseno-follaje/rf5/informe.md).
- Base previa: Q1b y Q2 aprobadas; Q2 normaliza solo Z desde madera y conserva
  X/Y/radios. Q3 aprobada; Q3b rechazada. Fusión/addons comparados, sin ganador
  general ni sustitución del generador propio.
  [Q2](docs/evidence/q2/informe.md), [Q3](docs/evidence/q3/informe.md),
  [fusión](docs/evidence/q3-fusion/informe.md), [addons](docs/evidence/comparacion-addons/informe.md).
- RF2/RF3: rama de 144 hojas aprobada; piloto de 9 m, 264 conexiones,
  1584 hojas/10572 tris/3 materiales. [RF2](docs/evidence/rediseno-follaje/rf2-densidad/informe.md), [RF3](docs/evidence/rediseno-follaje/rf3/informe.md).
- Entorno: Blender 5.2.1 LTS `9e2066aef7ef`, Python Blender 3.13.13, orquestación
  3.14.4, jsonschema 4.19.2, Pillow 12.1.1 y Godot 4.7.2 `ed1daf0bf`.

## Decisiones vigentes

- **Nuevos árboles:** [política de producción optimizada](docs/politica-arboles-optimizados.md)
  vigente: cruzadas, pintura manual, ≤2 materiales y **<7000 tris totales**;
  madera simplificada y revisión Godot. Abedul adulto aprobado.
- Receta/perfil/ejemplar separados; semillas explícitas y componentes registrados.
  CLI exige receta y petición; sin selección “latest”. Inicio rápido: roble 1.0.0
  y viejo-09 aprobado. Recetas 1.0.0/1.1.0/1.2.0 del primero conservadas;
  aprobación B3 posterior documentada aparte sin alterar hashes de recetas.
  Columnar y pino geométrico pendientes; pino pintado 2.3.0 aprobado. Contratos 1.1/1.2;
  contratos y recetas históricas 1.0 conservados, componentes no intercambiables.
- B5 resuelve los alias TreeSpec `presets/{joven,adulto,viejo}.json`: ahora
  idénticos a Q3 `presets/v0.4.0/`. Sus contenidos Q3b previos se conservaron
  byte por byte en `presets/v0.4.1/`; `q3b-cases.json` histórico intacto.
  [Decisión y hashes](docs/evidence/blueprints/b5/defaults-decision.json).
- `generate` y API siguen recibiendo TreeSpec; `generate-blueprint`, receta y
  ejemplar. API solo loopback, un servidor por carpeta, sin reintentos.
  `batch` conserva F2 histórico como predeterminado; no es lote RF3/blueprint.
- Techo blueprint: **12500 triángulos/3 materiales**; TreeSpec conserva 10000.
  RF3: hasta 360 grupos/2160 hojas, 8192 muestras y 2048 intentos antes de mallar.
  Columnar declara máximo 337 grupos; solo 300 comprobados geométricamente en B4.
  Generación ≤120 s; pruebas/capturas ≤180 s por subproceso terminable.
- Pino pintado: nuevo alcance permite texturas y sustituir ramillas
  completas para cambiar estilo y reducir triángulos. Conservar recetas históricas;
  madera/benchmark autorizados después; roble 2.2.0 selectivo integrado/aprobado; LOD fuera.
  PP4 usa contrato 1.2 y semilla paint separada; canopy identifica el caso histórico
  pero no aleatoriza anclajes. Filtrado/sombras Godot en `painted_pine_asset.gd`.
  Menos triángulos por sí solo no demuestra mejora de rendimiento.
- Referencia RF3: moldes Q3 invisibles, seis rombos por conexión, hoja nominal 1 m.
  Joven 1.2.0 usa .45 m con planificación 1 m y soportes conservados. Columnar
  usa .45 m y planificación .45 m. Sin cambios por semilla ni atribución botánica.
- Perfil/ocupación separados: anchura modifica guías X/Y; peso regional reduce
  su cupo sin reasignación. Rechazar colocaciones fuera de altura no renormaliza
  ni recorta madera. Copa vacía se rechaza (≥24 grupos y una región positiva).
- Contactos: distribución 0.1.1 evalúa triángulos reales en float64; conserva
  proyección dentro de .1 mm, corrige fuera con cota de 1 mm. Mayor corrección B3:
  .534 mm. Ruta 0.1.0 histórica conservada. Semiespacios para raíces en tubos.
- Fuentes/contratos históricos reconstruibles; resultados regenerables ignorados,
  evidencia seleccionada y comandos conservados. Git Q3 `fbe87a4`, etiqueta
  `q3-referencia-0.4.0`; fusión `4fa3d8c`.
- No atribuir mejoras IA sin entradas/condiciones reproducibles. Las métricas de
  ocupación o silueta no acreditan naturalidad, rendimiento o aprobación estética.

- Limpieza autorizada 2026-11-04: ~15,17 GiB recuperados; entregas y referencias conservadas; registros extensos locales en artifacts. [Inventario y alcance](docs/evidence/mantenimiento/limpieza-20261104/informe.md).
## Siguiente paso y pendientes
**C6 centenario3.5.0 aprobado**:6102/6688/5843/5977 tris,dos materiales.
Fatiga moderada:sectores débiles10–24 grupos; madera/54 grupos centrales exactos.
Pintura integrada C5 aprobada; atlas intacto. [C6](docs/evidence/roble-centenario/c6/informe.md).
[Aceptación C6](docs/evidence/roble-centenario/c6/user-acceptance.json); referencia centenaria vigente.
36 checks/384 pruebas y120 capturas Godot revisadas; cuatro GLB repetidos idénticos.
**J3 joven3.2.0 aprobado**:4536/4817/4256/4842 tris,dos materiales,35 checks/365 pruebas.
[Informe J3](docs/evidence/roble-joven/j3/informe.md), [aprobación](docs/evidence/roble-joven/j3/user-acceptance.json).
J2 histórico conservado; J3 repetido, madera/PNG exactos y120 capturas inspeccionadas.
Sin nuevos benchmarks; recetas y aceptación de las etapas anteriores conservadas.
**Roble3.0.0 maduro3100–3104 aprobado**,5745/6158/5447/6087/6006 tris/dos materiales;
[aceptación](docs/evidence/roble-central/familia-01/user-acceptance.json), cinco GLB repetidos idénticos.
[Entrega y uso](docs/evidence/oak-foliage/of11/informe.md); recetas históricas intactas.
**Benchmark cerrado:**1/128/512, cuatro repeticiones,1080p/MSAA4/sombras/RTX5060:
0.660/1.671/4.139 ms,1514/598/242 FPS. [Informe](docs/evidence/roble-central/rendimiento-01/informe.md).
Decisión2026-11-04: no hacer más pruebas de rendimiento por ahora; sin nuevas mediciones.
F4 aprobada: [aceptación](docs/evidence/f4/lenguaje-01/user-acceptance.json), [guía](docs/uso-lenguaje-natural.md).
T6 cerrada: [entrega de transiciones](docs/entrega-transiciones.md), lote aprobado.
- [T5 verificada](docs/evidence/estaciones/integracion-t5/informe.md): 194 pruebas, 2377 capturas más cuatro en copia limpia; cuatro casos 3132–6900 tris, dos materiales/tres texturas, 16 extremos Blender/Godot.
- T6: `artifacts/estaciones/cierre-t6-02/`; galería, inventario de 266 fuentes/entradas y reconstrucción aislada idéntica. [Auditoría](docs/evidence/estaciones/cierre-t6/informe.md).
- Pintura/calendario T3, normales .35 T4 y **lote T5/T6 aprobados**. [Aceptación final](docs/evidence/estaciones/cierre-t6/user-acceptance.json). Caída sin iniciar; sin benchmark.
- Abedul adulto1.0.0 aprobado; variante anciana consultada, sin iniciar nuevas edades.
- Roble 2.2.0 cerrado; usar `blueprints/roble_copa_ancha/2.2.0.json` y
  `presets/blueprints/roble-madera/`; galería `artifacts/roble-pintado/integracion-madera-01/index.html`.
- Roble2.2.0 sin benchmark ni garantía de rangos completos; posibles separaciones/cantos/costuras.
Pino **2.3.0 aprobado y benchmark cerrado**; `artifacts/pino-pintado/pp4-cards-02/index.html`. Base geométrica 1.1.0 en `artifacts/blueprints/pine-v1.1-review-01/`, aceptación pendiente.
RF5 cerrado con aprobación artística del lote completo. Matriz
`configs/verification/rf5-v1.json`; galería
`artifacts/rediseno-follaje/rf5-lote-01/index.html`. RF3 aprobada como alternativa
explícita a Q3; predeterminados conservados. F4 usa únicamente Codex en este
repositorio, según decisión del usuario del 2026-11-02. F5 conserva Q2 solo Z y radios posiblemente elípticos.

Límites: B4 solo ensaya columna de 12 m/cuatro semillas; intervalos completos y otras
edades no garantizados. Caso 2 m/moldes 3 m técnicamente válido pero visualmente
inadecuado. Extremo de 20 m completa 2021/2048 intentos, cerca del límite de trabajo.
Conexiones superpuestas a Q3, sin soldar ni resolver todas las intersecciones;
hojas angulosas/solapadas. FPS medidos para pino2.3.0 y roble3.0.0; sin viento, LOD ni bosque.
Sin bloqueos técnicos fuera del sandbox. Dentro pueden fallar audio al cerrar
Blender y sockets loopback; ejecución autorizada fuera. T5 captura por lotes acotados,
bucle automático desactivado y dos dibujos explícitos por vista.
