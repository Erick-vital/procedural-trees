# Estado del proyecto
Última actualización: 2026-12-30.
## Situación actual
Fase activa de [consolidación](plans/consolidacion.md) · [Pino P2](docs/evidence/pino-pintado/estratificada-01/informe.md) · `./scripts/ver-pino.sh --adulto`.
5100–5103 · Rama C aprobada. 6750 tris, dos materiales, [viento GPU](artifacts/produccion/pino-p2-02/viento.mp4). 63 pruebas, 165 capturas.
[Abedul A4 · Raíces A2](docs/evidence/abedul-pintado/base-restaurada/informe.md) · `./scripts/ver-abedul.sh --uniones`.
6100–6103, 20/20 vistas del pie idénticas a A2 y ramas de A3. 6878 tris, dos materiales, viento. 59 pruebas.
[Rama C aceptada](docs/evidence/abedul-pintado/distribucion-01/user-acceptance.json). [A2 Racimos](docs/evidence/abedul-pintado/racimos-01/informe.md) · [Vídeo](artifacts/produccion/abedul-a2-04/viento.mp4). Catálogo 1.0.0.
[Sauce S5, claros entre cortinas](docs/evidence/sauce-pintado/claros-01/informe.md) · `./scripts/ver-sauce.sh --s5`
· [Vídeo](artifacts/produccion/sauce-s5-01/viento.mp4). 7100–7103/17/2718, dos materiales y viento GPU.
6994 tris en optimizado y 11 806 en detalle por excepción del usuario. 50 pruebas y 16 GLB repetidos.
[S4 valorado positivamente](docs/evidence/sauce-pintado/capas-01/informe.md) · `./scripts/ver-sauce.sh --s4`.
S5 deja ver más madera baja en 50/96 vistas y menos en 24. El catálogo conserva 1.1.0.
[Ensayos previos S1 y S2](plans/consolidacion.md#actualización-de-especies--2026-12-30).
El usuario conserva las texturas de madera. [M1](docs/evidence/madera/m1/informe.md) queda como estudio sin integrar.

[LOD automático 0.1.0](docs/evidence/lod/informe.md) valorado positivamente por el usuario.
Maduro D 3100/5/11/22, cinco niveles hasta impostor, 15/35/65/120 m. 12 GLB derivados repetidos idénticos,
132 capturas Godot y 22 pruebas. `./scripts/ver-lod.sh` · [Vídeo](artifacts/produccion/lod-01/3100/lod.mp4).
[Viento 0.1.1 aprobado](docs/evidence/viento/informe.md) en 3100 E/D · `./scripts/ver-viento.sh`.

[Ramillas optimizadas E](docs/evidence/follaje-detalle/optimizadas/informe.md)
4.9.0/4.10.0/4.11.0, [comparador B/E/D](artifacts/produccion/ramillas-opt-01/index.html). 12 GLB, 6998–6999 tris,
dos materiales, madera y grupos de B. 45 pruebas y 156 vistas E revisadas. Maduro 3100 repetido idéntico.
[Atlas y rama curva aprobados](docs/evidence/follaje-detalle/f3/user-acceptance.json). [Detalle D](docs/evidence/follaje-detalle/f8/informe.md)
4.6.0–4.8.0, [comparador B/C/D](artifacts/produccion/ramillas-01/index.html). 12 GLB, 11 999–12 000 tris.
Solo C y D admiten la excepción de detalle. E es la referencia optimizada aceptada. D sigue pendiente.

[Crecimiento adaptativo
de roble](docs/evidence/roble-adaptativo/informe.md), contrato 1.10. Sobre
[tonos](docs/evidence/tonos-roble/informe.md) 3.21.0–3.23.0, B optimizado
4.0.0/4.2.0/4.4.0 mantiene 6999 como máximo. C detalle 4.1.0/4.3.0/4.5.0
admite 10 000–12 000 triángulos por excepción experimental del usuario.
[Galería A/B/C del Toshiba](artifacts/produccion/adaptativo-02/index.html).
36 GLB verificados, 468 capturas Godot y 71 pruebas dirigidas superadas.
B 6894–6958 tris, C 11 058–11 394. Se corrigió el anclaje al simplificar.
C dejó menos fondo que B en 46/48 vistas y que A en 24/48. Arte pendiente.
Dos materiales, mismas pinturas. Usar `godot/oak_bark_import.gd` y reimportar.
Se conservan las [copas de plenitud](docs/evidence/plenitud-roble/informe.md)
3.18.0–3.20.0, las recetas anteriores y sus aprobaciones.

[Raíces superficiales](docs/evidence/raices-roble/informe.md). 3.15.0–3.17.0, 3/5/6 raíces
en 3100/17/2718, 4962/6159/6568 tris. Dos materiales, contacto en plano, misma copa y uniones.
Con presupuesto insuficiente baja la resolución o se conserva la base anterior. 50 pruebas y 42 vistas
Godot. [Comparador](artifacts/produccion/raices-01/index.html). Árboles completos sin aprobación artística.

[Uniones de roble](docs/evidence/uniones-roble/informe.md). 3.12.0–3.14.0, 19 ramas principales
con ensanchamiento y sombreado. 4656/5869/6294 tris, follaje exacto. 47 pruebas y 36 vistas Godot.
Modelos en `artifacts/produccion/uniones-01/` del Toshiba.

[Corteza pintada de roble](docs/evidence/corteza-roble/informe.md). B aprobada en la muestra de
joven y maduro, C en centenario. Recetas 3.9.0–3.11.0 en `presets/blueprints/corteza/`.
Control 3100/17/2718 con 4536, 5725 y 6102 tris. Entrega local en `artifacts/produccion/corteza-02/`.

El maduro experimental 3.8.0 incorpora colonización espacial y silueta ajustable. El perfil híbrido
protege las primarias. [Comparativa, controles y reproducción](docs/evidence/colonizacion/informe.md).
Se verificaron 62 preparaciones, 12 GLB de comparación, dos repeticiones F4,
216 capturas Godot y 49 pruebas dirigidas. El adaptador opcional
`godot/foliage_coverage.gd` conserva cobertura alfa en mipmaps de cuatro atlas.
Galería local en `artifacts/produccion/copa-38-01/abc/index.html`.
Persisten huecos cenitales. Revisión artística pendiente.

Las candidatas 3.6.0 (maduro) y 3.7.0 (centenario) reservan madera para el centro y protegen la copa
del suelo. Se mantienen las aprobaciones y recetas anteriores. [Pasto con `--spread` y resultados](docs/evidence/consolidacion/informe.md).

F4 comprueba dependencias y diagnostica antes de Blender con el alcance que
permite cada contrato. El roble 2.2.0 necesita auditoría explícita en Blender.
Se verificó la reanudación de seis casos con referencia RF3. Los planes
históricos deben volver a prepararse para ejecutar. [Guía](docs/uso-lenguaje-natural.md).
El cierre B5 verifica el catálogo en copia aislada con los atlas.
Matriz de edades con copa 17 y pintura 2718, semillas 0–29. Se pasó de 67/90
preparaciones a 90/90 y se verificaron los 90 GLB, 4348–6994 triángulos y
dos materiales. Control 30–59 en Python, 90/90 sin exportar. Se generaron
184 vistas Godot de ocho controles y 28 de pasto. Pasaron 397 pruebas en
84 archivos y 62 comprobaciones de exportación y repetición. Los ocho GLB
fueron idénticos byte por byte al repetir.

Conectar el Toshiba antes de usar `artifacts/produccion/` para lotes y modelos.
[Montaje y restauración](docs/almacenamiento.md).

## Avances verificados

[Sistema de blueprints](plans/sistema-blueprints.md): **B0–B5 cerrado técnicamente**.
Dos tipos al cierre B5; catálogo actual: cinco tipos y 53 recetas, incluido sauce.
[F4 lenguaje natural](plans/f4-lenguaje-blueprints.md): **cerrado y aprobado por el usuario**.
[Arquitectura O5/OF11](plans/arquitectura-roble.md): **familia madura3100–3104 aprobada**; registrada como roble3.0.0 con tres ejes ascendentes. O1–O5/OF8–OF10 históricos conservados.
[Sauce pintado](plans/sauce-pintado.md): **1.1.0 cerrado y aprobado; 1.0.0 rechazado artísticamente**.
[Transiciones](plans/transiciones-estacionales.md): **T0–T6 cerradas y lote aprobado; entrega 0.1.0**.
[Abedul](plans/abedul-pintado.md) 1.0.0 integrado/verificado/aprobado.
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

## Decisiones vigentes

- **Nuevos árboles:** [política de producción optimizada](docs/politica-arboles-optimizados.md)
  vigente: cruzadas, pintura manual, ≤2 materiales y **<7000 tris totales**;
  madera simplificada y revisión Godot. Abedul adulto aprobado.
- Receta/perfil/ejemplar separados; semillas explícitas y componentes registrados.
  CLI exige receta y petición; sin selección “latest”. Inicio rápido con el maduro aprobado 3.0.0. Recetas 1.0.0/1.1.0/1.2.0 del primero conservadas;
  aprobación B3 posterior documentada aparte sin alterar hashes de recetas.
  Columnar y pino geométrico pendientes; pino pintado 2.3.0 aprobado. Contratos 1.1/1.2;
  contratos y recetas históricas 1.0 conservados, componentes no intercambiables.
- B5 mantiene los alias TreeSpec iguales a `presets/v0.4.0/` (Q3). Q3b se conserva en `presets/v0.4.1/`.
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

Valorar el pino P2 y su viento frente al 2.3.0 estático. A4 recupera el pie de A2. Sauce S5 pendiente.
Sigue pendiente el arte de D.
El centenario E deja más huecos que B en 20/20 vistas medidas. Persisten huecos cenitales,
cambios de dirección en la veta y algunas aristas bajo las ramas.

Revisar siluetas 3.6.0 y 3.8.0, ocho robles de control y cuatro matas antes
de cambiar referencias. Sin nuevas especies ni mediciones de rendimiento.

## Referencias y límites

**G0 pasto implementado; arte pendiente:**cuatro matas12 tris/un material, semilla7100–7103.
[Plan](plans/pasto-pintado.md), [muestra y reproducción](docs/evidence/pasto-pintado/g0/informe.md).
3 pruebas/20 checks/28 capturas Godot; composición96 matas bajo roble, sin benchmark.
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
F4 usa únicamente Codex en este repositorio (decisión del 2026-11-02). F5 conserva Q2 solo Z y radios posiblemente elípticos.

Límites: B4 solo ensaya columna de 12 m/cuatro semillas; intervalos completos y otras
edades no garantizados. Caso 2 m/moldes 3 m técnicamente válido pero visualmente
inadecuado. Extremo de 20 m completa 2021/2048 intentos, cerca del límite de trabajo.
Conexiones superpuestas a Q3, sin soldar ni resolver todas las intersecciones;
hojas angulosas/solapadas. FPS medidos para pino2.3.0 y roble3.0.0 sin viento. Sin benchmark de LOD ni bosque.
Sin bloqueos técnicos fuera del sandbox. Dentro pueden fallar audio al cerrar
Blender y sockets loopback; ejecución autorizada fuera. T5 captura por lotes acotados,
bucle automático desactivado y dos dibujos explícitos por vista.
