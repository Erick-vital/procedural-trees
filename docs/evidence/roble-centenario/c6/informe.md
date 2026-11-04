# C6 — fatiga moderada del centenario

Fecha:2026-11-04. **Implementado, verificado y aprobado por el usuario.**
[Aceptación artística y hashes](user-acceptance.json).
Revisión solicitada tras aprobar la pintura integrada C5:
[decisión y alcance](../c5/user-acceptance.json). Se conserva esa pintura y se
reduce el contraste sectorial, manteniendo el carácter de árbol viejo.

Nueva receta `roble_copa_ancha@3.5.0`, distribución/representación0.3.0 y base0.6.0,
contrato1.9 compatible. C4/3.4.0 y C5/3.4.1 históricos se conservan.

![Fatiga anterior arriba; moderada abajo](comparison.jpg)

## Cambio

La regla anterior multiplicaba el peso sectorial débil por.10, reducía sus grupos
a escala.62, excluía la última orden de ramificación y terminaba en t.68 como
máximo. Los sectores activos usaban peso1.8/escala1.14; el contraste era marcado.

La nueva regla mantiene la misma selección reproducible de uno/dos brazos
fatigados y dos focos activos. Peso débil.55 y escala.90, activo1.30/1.07,
normal1.0/1.02. Los sectores débiles admiten ramas terminales y colocación hasta
t.94, con primer grupo próximo a.87. Se recuperan terminaciones sin garantizar
follaje uniforme en cada eje. Se reasignan los210 grupos sectoriales; los54
centrales son exactos, al igual que toda la madera y las texturas aprobadas.
No se retoca ningún ejemplar por semilla ni se simula fisiología calibrada.

| Semilla | Grupos por sector fatigado, antes→ahora | Triángulos totales |
|---|---|---:|
|3100|p:0:4→19|6102|
|3101|p:2:2→11; p:6:4→18|6688|
|3102|p:1:2→10|5843|
|3103|p:0:4→22; p:6:5→24|5977|

Cada árbol:264 grupos/792 láminas cruzadas/1584 tris de follaje, dos materiales.
Madera completa y extensión central conservadas exactamente; cota6999.
Semillas:base3100–3103/distribución17/pintura2718. Atlas C5 propio sin rehornear.

Galería:`artifacts/roble-centenario/c6-equilibrado-01/index.html`.
GLB y fuente Blender por ejemplar:
`artifacts/roble-centenario/c6-equilibrado-01/trees/centenario-3100/tree.glb`
y `tree.blend`, análogos3101–3103. Texturas embebidas; sin nuevos materiales.

## Verificación y revisión visual

36 checks correctos de cierre:cuatro GLB repetidos byte por byte idénticos,
entradas/fuentes exactas, madera exportada exacta,54 grupos y162 láminas centrales
exactos, pintura y recursos embebidos conservados, mismo presupuesto y dos
materiales. Cada exportación valida mallas/UV, contactos opacos y uniones.
El piloto3.4.1 regenerado coincide byte por byte con su referencia C5.

Tres pruebas nuevas correctas:conservación de madera/centro/pintura/presupuesto,
menor contraste y cobertura terminal en los cuatro controles, determinismo y
semillas separadas, contratos estrictos y rechazo de componentes mezclados.
**384 pruebas correctas/82 archivos**, incluida API local y las rutas históricas
C3/C4/C5, joven/maduro y otras especies. Resultados en `tests.json`; sin fallos
ni reintentos en esta revisión. Cada archivo se ejecutó con límite180 s.

120 capturas reales Godot:92 nuevas(23 por árbol) y28 anteriores con cámaras y
luces idénticas por pareja. Se inspeccionaron todas como miniaturas en cuatro
láminas de vistas y cuatro comparaciones; frentes3100/3103 también en900×900.
MSAA4, filtrado anisótropo/mipmaps y sombras; frente,perfil,reverso,perspectiva,
arriba,giros,tres distancias,fondo oscuro,luz alternativa y madera sola.

La revisión muestra recuperación lateral y de terminaciones, especialmente en
3101/3103; aún se distinguen zonas débiles y huecos entre brazos. El centro
conserva su masa original y la asimetría cambia según semilla. Los grupos se
redistribuyen hacia los sectores fatigados, por lo que algunos focos previamente
más densos se abren. Persisten cantos, repetición y solapamientos del follaje
cruzado, y luces frontales claras sobre la pintura. No se certifica cada píxel
ni ausencia de halos o parpadeo en movimiento. **Equilibrio aprobado por el usuario**.
Sin mediciones de rendimiento ni afirmaciones de envejecimiento biológico.

## Reproducción

Destinos nuevos; generación≤120 s y revisión/pruebas≤180 s por subproceso.
Blender/Godot/API fuera del sandbox si bloquea escritorio/audio/sockets locales.

```sh
PYTHONPATH=src python3 -m treegen plan-blueprints blueprints/roble_copa_ancha/3.5.0.json --request configs/language/roble-centenario-equilibrado-v1.json --output artifacts/roble-centenario/mi-c6/plan
PYTHONPATH=src python3 -m treegen generate-blueprint-plan artifacts/roble-centenario/mi-c6/plan --output artifacts/roble-centenario/mi-c6/trees
PYTHONPATH=src python3 -m treegen generate-blueprint-plan artifacts/roble-centenario/mi-c6/plan --output artifacts/roble-centenario/mi-c6/repeat
python3 scripts/verify_oak_centenarian_balance.py --output artifacts/roble-centenario/mi-c6 --stage audit
python3 scripts/verify_oak_centenarian_balance.py --output artifacts/roble-centenario/mi-c6 --stage review
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/3.4.1.json --instance presets/blueprints/roble-centenario-pintura/centenario-3100.json --output artifacts/roble-centenario/mi-c6/regression-341 --no-render
python3 scripts/run_tests_bounded.py --output artifacts/roble-centenario/mi-c6/tests
```

La comparación usa C5 de `artifacts/roble-centenario/c5-pintura-02/` o `--baseline`;
reconstruir según [su informe](../c5/informe.md) si falta. Git conserva recursos,
fuentes y evidencia seleccionada; GLB/blend/capturas completas/logs regenerables.
Sin benchmarks, viento ni LOD; pintura y nueva copa aprobadas por el usuario.
