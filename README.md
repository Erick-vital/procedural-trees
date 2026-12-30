# Árboles procedurales con blueprints

Python/Blender → GLB → Godot. Cinco tipos y 53 recetas explícitas.
Para producción se admiten hasta 6999 triángulos y dos materiales. Hay recetas
históricas que exceden esos límites. La aprobación artística abarca los casos
revisados de cada versión.

| Uso | Receta |
| --- | --- |
| Robles aprobados joven, maduro y centenario | 3.2.0, 3.0.0 y 3.5.0 de `roble_copa_ancha` |
| Robles adaptativos experimentales | 4.0.0–4.5.0, [comparación de dos presupuestos](docs/evidence/roble-adaptativo/informe.md) |
| Sauce adulto S5 | [Claros entre cortinas frente a S4 en ambas calidades](docs/evidence/sauce-pintado/claros-01/informe.md) · `./scripts/ver-sauce.sh --s5` |
| Sauce adulto S3 y S4 | [Bóveda, optimizado y detalle con viento](docs/evidence/sauce-pintado/capas-01/informe.md) · `./scripts/ver-sauce.sh --s4` |
| Sauce adulto con viento, ensayo S2 | [Bóveda frente a 1.1.0](docs/evidence/sauce-pintado/boveda-01/informe.md) · `./scripts/ver-sauce.sh --adulto` |
| Sauce con viento, muestra de rama | [Comparativa Cascada y visor interactivo](docs/evidence/sauce-pintado/cascada-01/informe.md) |
| Madera estilizada del roble | [Pinturas y rama de muestra en Godot](docs/evidence/madera/m1/informe.md) |
| LOD automático en Godot | [Cinco niveles, visor y reproducción](docs/evidence/lod/informe.md) a partir del maduro D |
| Viento procedural en Godot | Maduro 3100 en E y D · [visor, vídeo y reproducción](docs/evidence/viento/informe.md) |
| Robles con ramillas optimizadas | 4.9.0–4.11.0, [comparación de las tres edades hasta 6999 tris](docs/evidence/follaje-detalle/optimizadas/informe.md) |
| Robles con ramillas curvas | 4.6.0–4.8.0, [comparación en Godot](docs/evidence/follaje-detalle/f8/informe.md) y [rama aprobada](docs/evidence/follaje-detalle/f3/informe.md) |
| Robles candidatos maduro y centenario | 3.6.0 y 3.7.0 de `roble_copa_ancha`, [consolidación](plans/consolidacion.md) |
| Roble maduro con colonización espacial | 3.8.0, [comparativa y controles](docs/evidence/colonizacion/informe.md) |
| Roble parametrizable pintado | `roble_copa_ancha` 2.2.0 |
| Pino pintado, abedul y sauce | `pino_conico` 2.3.0, `abedul_pintado` 1.0.0 y `sauce_colgante` 1.1.0 |
| Pasto de muestra | [Experimento aparte](plans/pasto-pintado.md) |

[Estado vigente](ESTADO.md) · [Guía de uso](docs/uso-blueprints.md) ·
[Contrato](docs/contrato-blueprints.md) · [Plan y cierre](plans/sistema-blueprints.md)

## Pedir árboles en el chat de Codex

Abrir Codex en este repositorio y pedir «créame 10 robles con alturas variadas
y copas abiertas». F4 conserva ese flujo: Codex traduce la intención a perfiles,
semillas y cambios permitidos; valida el plan completo y genera resultados
reproducibles con menos de 7000 triángulos y dos materiales como máximo.
Solo las recetas experimentales de detalle 4.1.0, 4.3.0 y 4.5.0–4.8.0 de roble
usan el intervalo autorizado de 10 000 a 12 000 triángulos.
No necesita otro proveedor ni proceso de Codex. [Guía F4](docs/uso-lenguaje-natural.md)
y [alcance](plans/f4-lenguaje-blueprints.md). Los comandos históricos siguen disponibles.

## Inicio rápido con un maduro aprobado

Usar una carpeta nueva. En la estación local `artifacts/produccion` enlaza al
Toshiba. [Almacenamiento y restauración](docs/almacenamiento.md).

```sh
export PYTHONPATH=src
python3 -m treegen blueprints
python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/3.0.0.json --instance presets/blueprints/roble-central/maduro-3100.json --output artifacts/produccion/mi-roble --no-render
python3 -m treegen validate artifacts/produccion/mi-roble
```

Con las semillas del ejemplo el maduro tiene 5745 triángulos y dos materiales.
`--no-render` omite las vistas Blender. Las vistas Godot se generan aparte.

## Referencias anteriores y experimentales

| Receta | Uso y estado |
| --- | --- |
| `roble_copa_ancha` 3.0.0 | Roble OF11 aprobado: tres ejes ascendentes,216 grupos/5745 tris/dos materiales; perfil maduro fijo |
| `roble_copa_ancha` 1.0.0 | Referencia viejo-09 aprobada: 9 m, 10572 triángulos, 1584 hojas |
| `roble_copa_ancha` 1.1.0 | Ensayo B3 inicial conservado, con fallo extremo registrado; no es la revisión recomendada |
| `roble_copa_ancha` 1.2.0 | Perfiles B3 revisados aprobados; hoja joven .45 m. Receta histórica intacta |
| `arbol_copa_columnar` 1.0.0 | Segundo tipo, 12 m y 11756 triángulos; cuatro semillas verificadas, experimental |
| `pino_conico` 1.0.0 | 12 m, 11924 triángulos y dos materiales; cuatro semillas verificadas, experimental |
| `pino_conico` 1.1.0 | Revisión estructural con ramas desfasadas e inclinaciones variadas; conserva cantidades y follaje. Experimental |

La CLI requiere **ruta exacta de receta y JSON de ejemplar**. No selecciona
“latest” ni cambia a un tipo experimental al omitir una versión. Las semillas,
perfil y cambios permitidos están en el ejemplar; el perfil predeterminado se
aplica únicamente dentro de la receta elegida.

Segundo tipo:

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/arbol_copa_columnar/1.0.0.json --instance presets/blueprints/columnar/pilot.json --output artifacts/produccion/blueprints/mi-columnar --no-render
PYTHONPATH=src python3 -m treegen validate artifacts/produccion/blueprints/mi-columnar
```

La [guía](docs/uso-blueprints.md) explica los perfiles, cambios, repetición desde
entradas o manifiesto, comparación, errores, API y acceso a versiones históricas.

Pino experimental:

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/pino_conico/1.0.0.json --instance presets/blueprints/pino/pilot.json --output artifacts/produccion/blueprints/mi-pino --no-render
PYTHONPATH=src python3 -m treegen validate artifacts/produccion/blueprints/mi-pino
```

## Predeterminados resueltos en B5

- Los alias TreeSpec `presets/joven.json`, `adulto.json` y `viejo.json` apuntan
  ahora a **Q3 0.4.0**, la familia poligonal previamente aprobada.
- Sus contenidos Q3b anteriores se conservaron byte por byte en
  `presets/v0.4.1/`. Q3b 0.4.1 continúa accesible como versión histórica rechazada.
- `generate` y la API reciben TreeSpec explícito; `generate-blueprint` recibe
  receta y ejemplar. Los alias TreeSpec no se convierten en documentos blueprint.
- `batch` conserva el lote F2 histórico como valor por defecto; los lotes
  históricos se seleccionan con `--cases`. Esa interfaz no ejecuta RF5/RF3.

La aprobación B3 posterior al cierre B5 se documenta aparte: se conserva la
receta 1.2.0 exacta, incluido su metadato histórico `experimental`. La aprobación
abarca los casos revisados, sin garantizar todos los rangos o nuevas semillas.

## Entorno y resultados

| Herramienta | Versión comprobada |
| --- | --- |
| Blender | 5.2.1 LTS, build `9e2066aef7ef`; Python 3.13.13 |
| Python de orquestación | 3.14.4 |
| jsonschema / Pillow | 4.19.2 / 12.1.1 |
| Godot | 4.7.2 stable official, `ed1daf0bf` |

Dependencias Python en [requirements.txt](requirements.txt). Rutas locales en
`src/treegen/runner.py` y `scripts/verify_foliage_unit.py`; se pueden sustituir
con `BLENDER_BIN` y `GODOT_BIN`. Generación de blueprint ≤120 s; pruebas y
capturas ≤180 s por subproceso terminable. Fuera del sandbox cuando bloquee
API loopback, audio de Blender o sesión gráfica Godot.

Cada trabajo conserva `tree.glb`, `tree.blend`, `input.json`, `manifest.json`,
log, cámaras y referencia base regenerable. El manifiesto fija receta completa,
versión/hash, perfil, semillas, parámetros, entorno y hashes de fuentes/artefactos.
`artifacts/` está ignorado; evidencia seleccionada en `docs/evidence/`.

## Verificación y evidencia

| Fase | Evidencia y alcance |
| --- | --- |
| B0–B2 | [Referencia y migración](docs/evidence/blueprints/b0/informe.md), [generación integrada](docs/evidence/blueprints/b2/informe.md) |
| B3 revisada | [Edades, controles y contactos](docs/evidence/blueprints/b3-revision/informe.md); 80 pruebas y 270 capturas |
| B4 | [Reutilización en copa columnar](docs/evidence/blueprints/b4/informe.md), [comparación visual](docs/evidence/blueprints/b4/identity.jpg); 83 pruebas y 108 capturas |
| B5 | [Cierre, predeterminados y reproducción](docs/evidence/blueprints/b5/informe.md) |
| RF5 | [Treinta robles, regresión y galería](docs/evidence/rediseno-follaje/rf5/informe.md); 30/30 correctos, 360 capturas Godot |

```sh
python3 scripts/run_tests_bounded.py --output artifacts/produccion/pruebas
python3 scripts/verify_blueprint_closure.py --output artifacts/produccion/otro-cierre
```

El cierre comprueba el catálogo completo en aislamiento con recursos (también disponible con `--catalog-only`), generación, validación y repetición de los dos
tipos originales desde copia sin resultados/evidencia previos, y equivalencia del alias
Q3 con su archivo versionado. Reutiliza las revisiones visuales B3/B4; no crea
un lote ni declara una nueva aprobación artística.

## Lote RF5

```sh
python3 scripts/verify_rf5.py --output artifacts/produccion/otro-rf5 --visual
```

[Resumen de treinta](docs/evidence/rediseno-follaje/rf5/overview.jpg) ·
[Galería completa local](artifacts/rediseno-follaje/rf5-lote-01/index.html).
El [informe](docs/evidence/rediseno-follaje/rf5/informe.md) explica cómo
reconstruir las referencias Q3 si faltan y conservar evidencia seleccionada.

## Alcance que permanece abierto

Tras cerrar B5, el usuario aprobó B3 y autorizó **RF5** el 2026-10-23.
La matriz fija treinta casos Q3, diez por edad; lote completo verificado y
revisado en capturas Godot y aprobado por el usuario. El rediseño queda cerrado
para esta familia, como alternativa explícita a Q3. Viento y LOD se ensayan aparte
en el maduro. Siguen pendientes bosque y terreno. F4 y F5 tienen resultados propios y F6 sigue pendiente según el
[plan v1](plans/v1-generador-arboles.md). Las edades son perfiles artísticos;
los rangos permitidos no acreditan todas sus combinaciones ni rendimiento FPS.

[Operación histórica F0–RF3](docs/operacion-historica.md) conserva comandos,
contratos y enlaces de las fases anteriores. [Rediseño de follaje](plans/rediseno-follaje.md)
conserva el marco RF0–RF5; la integración y controles se coordinaron con B2/B3.

### Robles con ramificación integrada

Generador explícito `generate-branch-tree`: R2 sin hojas y R3 con copa pintada
conservada. [Uso y reproducción](docs/uso-arboles-ramificados.md).

### Arquitectura y madurez del roble

Alternativa `generate-oak-growth`, cuatro órdenes y presets joven/maduro/centenario;
validación desnuda con cinco semillas. [Uso](docs/uso-arquitectura-roble.md).

Revisión de copa `oak-growth-0.2.0`: crecimiento contenido y comparación desnuda
con las mismas cinco semillas. [Resultados O2](docs/evidence/oak-growth/o2/informe.md).
