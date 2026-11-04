# C3 — centenarios completos sobre bare y rama aprobados

Fecha:2026-11-04. **Implementado y verificado; arte de las copas completas
con cambios solicitados por el usuario**. [Revisión C3](user-review.json):
más copa central y fatiga desigual; C4 implementa la nueva petición.
La aprobación de rama C2 autorizó esta integración:
[aceptación C2](../c2/user-acceptance.json). Las cuatro maderas bare C1 y su
pintura permanecen exactas. Scaffold sigue solo diagnóstico histórico y no se
incluye como asset final.

## Resultado

Nueva receta experimental `roble_copa_ancha@3.3.0`, contrato1.9, perfil fijo
centenario15 m. Semillasbase3100–3103/distribución17/pintura2718, sin overrides.
264 grupos/792 láminas cruzadas fijas/1584 tris de follaje y dos materiales en
cada individuo. Sin cambios por semilla ni retoques de atlas.

| Semilla | Madera | Follaje | Total | Ejes con follaje distal |
|---|---:|---:|---:|---:|
|3100|4281|1584|**5865**|126 de126|
|3101|4867|1584|**6451**|152 de152|
|3102|4022|1584|**5606**|114 de114|
|3103|4156|1584|**5740**|118 de118|

Cota de diseño5415+1584=6999, no solo un límite observado en estos cuatro.
Entradas fuera del contrato, capacidades insuficientes o presupuestos excedidos
se rechazan. La cota no otorga aceptación artística de semillas sin revisar.

![Cuatro copas completas y vista superior](overview.jpg)

[Cuatro frentes](front.jpg), [distancias](distance.jpg), [madera completa](wood.jpg).
Galería:`artifacts/roble-centenario/c3-completo-01/index.html`.
GLB:`artifacts/roble-centenario/c3-completo-01/trees/centenario-3100/tree.glb`
y equivalentes3101–3103, con manifiesto, blend editable y recursos embebidos.

## Integración y conservación

Componentes `oak-growth-centenarian@0.5.0`, `oak-centenarian-groups@0.1.0` y
`oak-centenarian-crossed@0.1.0`; contrato y ejecución separados de joven1.8 y
maduro1.7. Nueva distribución completa conserva las mismas reglas e IDs de C2,
incluido el prefijo de semillas de esa muestra: cupo distal por eje, resto por
longitud/vigor,32 candidatos/12 grupos máximo por eje,span/H.16/núcleo0,
marcos inclinados y profundidad recuperada. No se recorta o añade madera.

Piloto conserva exactamente los42 grupos y caras/atributos de la rama aprobada
3100/p:0 dentro del GLB completo. Pintura de follaje0.3.0 y corteza0.2.0 intacta.
Tronco superior también recibe follaje; se conservan regiones abiertas y ramas
principales visibles. No se declara copa rellena uniformemente.

CLI/API/F4 integradas desde fuentes. F4 congela los cuatro ejemplares y explica
cada uno antes de generar; interpretación de Codex en el chat, sin llamada
independiente a modelo. No requiere GLB de ensayos previos para generar.
Los verificadores sí usan las salidas C1/C2 para comparar contra lo aprobado.

## Verificación

**373 pruebas en79 archivos correctas**, incluida la ruta completa y los
contratos anteriores. **31 checks de cierre correctos** y diez comprobaciones
GLB por exportación: presupuesto, materiales, PNG, grupos, contactos, uniones,
caras/UV de madera/follaje y configuración de materiales.

- Cuatro GLB repetidos byte por byte idénticos, cuatro geometrías distintas,
  mismas entradas congeladas y mismas fuentes. Generación directa CLI del
  piloto idéntica al lote F4.
- Madera float32 exacta en posiciones/normales/UV frente a los bare aprobados
  C1. Grupos de p:0 con hash igual a la aprobación C2 y madera/follaje de la
  muestra contenidos exactamente como caras/atributos dentro del piloto.
- Contactos sobre madera real y raíz pintada opaca correctos en los cuatro GLB;
  máximo error del lote **.000769 mm**, inferior a.01 mm. Esto no certifica cada
  nervio dibujado ni convierte las uniones solapadas en malla soldada.
- Materiales doble cara, follaje MASK.5, rugosidad.95, PNG embebidos exactos,
  caras/UV y conteos auditados. Maduro3.0.0 y joven3.2.0 regenerados con GLB
  idénticos a sus aceptaciones; recetas históricas sin modificar.

Primera prueba previa:un error del propio test consultaba `axis_quotas` en la
raíz de la preparación en vez de `ledger`; se corrigió el acceso y pasaron las
cuatro pruebas nuevas. La primera suite aún ejecutó la versión anterior del
test y la prueba API falló al abrir un socket loopback dentro del sandbox.
Se conservaron esos resultados y se repitieron solo los dos archivos fallidos,
la API fuera del sandbox, ambos correctos. El inventario final combina77
archivos correctos iniciales y dos repeticiones correctas:373 pruebas/79 archivos.
Registro de reintentos en `test-retries.json` y corrección previa en
`preflight-test-correction.json`; no hubo fallo geométrico por ese error.

## Revisión visual y límites

**92 capturas finales reales Godot**(23 por árbol), inspeccionadas en láminas,
y cuatro frentes originales900×900. Frente,perfil,reverso,perspectiva,arriba,
elevada,tres distancias,fondo oscuro,luz alternativa,sombra,ocho giros y tres
vistas de madera completa. Sin vistas scaffold como assets de producción.
No se declara revisión nativa de cada imagen.

Cámaras, luz, MSAA4 y encuadre comunes a los cuatro casos, protocolo congelado
antes de capturar. Perspectiva provisional FOV50°, fracciones objetivo.85/.50/
.25 de esfera común; no representa una cámara final del juego. Mipmaps,
anisotropía y sombras configurados explícitamente en Godot. Motor y GPU en
`summary.json` y `review-protocol.json`.

Primera revisión:las cuatro tomas lejanas quedaron vacías porque el plano
lejano fijo200 m cortaba estos árboles más anchos y sus cámaras alejadas.
Intento preservado en `review-clipped-01/`. Adaptador C3 aislado calcula ahora
`far=max(200,distancia al centro+2*span)` por toma; se repitieron las92 capturas
con mismos GLB, cámaras y luces. Las cuatro tomas lejanas finales muestran el
árbol. No se modificó el adaptador histórico ni el asset para corregirlas.
[Registro](review-clipping-correction.json).

Observaciones del agente:

- Copas anchas, lobuladas y abiertas; mantienen grandes huecos y madera visible,
  especialmente desde arriba. Todos los ejes reciben grupos, sin implicar
  cobertura continua de toda su longitud o plenitud artística suficiente.
- Los individuos conservan asimetría y distinto alcance. La distribución radial
  y cruces de madera C1 siguen presentes; no se han ocultado rediseñando ramas.
- Cantos de láminas y repetición de pintura visibles según el ángulo; no se ven
  grandes rectángulos opacos en las vistas inspeccionadas. La iluminación cambia
  mucho la lectura de algunas masas.
- Sombras presentes con algunos extremos recortados en el encuadre; lejos se
  pierde detalle y la copa ocupa poca pantalla. No se evaluaron movimiento,
  parpadeo subpíxel, viento, LOD ni costes de alfa/FPS.

**Siguiente paso:valoración artística del lote completo**. C1/C2 están aprobadas;
estas cuatro copas no se consideran aprobadas hasta la respuesta del usuario.
Sin nuevos benchmarks ni afirmaciones de mejora de rendimiento.

## Reproducción

Blender/Godot fuera del sandbox por el bloqueo conocido de audio/escritorio.
Usar destinos nuevos. Generaciones≤120 s/subproceso; capturas/pruebas≤180 s.

```sh
PYTHONPATH=src python3 -m treegen plan-blueprints blueprints/roble_copa_ancha/3.3.0.json --request configs/language/roble-centenario-c3-v1.json --output artifacts/roble-centenario/mi-c3/plan
PYTHONPATH=src python3 -m treegen generate-blueprint-plan artifacts/roble-centenario/mi-c3/plan --output artifacts/roble-centenario/mi-c3/trees
PYTHONPATH=src python3 -m treegen generate-blueprint-plan artifacts/roble-centenario/mi-c3/plan --output artifacts/roble-centenario/mi-c3/repeat
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/3.3.0.json --instance presets/blueprints/roble-centenario/centenario-3100.json --output artifacts/roble-centenario/mi-c3/pilot-cli --no-render
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/3.2.0.json --instance presets/blueprints/roble-joven-volumen/joven-3100.json --output artifacts/roble-centenario/mi-c3/regression-320 --no-render
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/3.0.0.json --instance presets/blueprints/roble-central/maduro-3100.json --output artifacts/roble-centenario/mi-c3/regression-300 --no-render
python3 scripts/verify_oak_centenarian_canopy.py --output artifacts/roble-centenario/mi-c3 --stage audit
python3 scripts/verify_oak_centenarian_canopy.py --output artifacts/roble-centenario/mi-c3 --stage review
python3 scripts/run_tests_bounded.py --output artifacts/roble-centenario/mi-c3/tests
```

`summary.json` conserva fuentes, hashes, entradas, conteos y revisión;
`frozen-plan.json`/`resolved-cases.json` registran el lote F4. GLB/blend/PNG
completos y logs quedan regenerables; Git conserva evidencia seleccionada.
