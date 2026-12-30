# Consolidación del generador · 2026-12-29

El usuario amplía el alcance tras la revisión de fiabilidad. Conservar recetas
históricas, sus recursos y aprobaciones. Nuevas candidatas de maduro y centenario
con restricciones de suelo y reserva central, distribución y continuidad de copa.
Comparar preparación 0–29 por edad, copa 17 y pintura 2718, contra la revisión
local. Objetivo superior al 95 % por edad. Separar preparación, GLB y vistas Godot.

F4 debe diagnosticar lotes, congelar dependencias y permitir continuar trabajos
sin sobrescribir resultados ni cambiar semillas. Consolidar registro y prueba en
copia limpia. Mejorar la muestra de pasto y su visor antes de ampliar variedades.
La ampliación del catálogo empieza con variantes de los robles existentes.
Nuevas pinturas, ramas y especies requieren las aprobaciones habituales. Sin
benchmark nuevo. Usar Toshiba para resultados pesados, mantener fuentes en Git.

## Ampliación visual solicitada el 2026-12-29

Aplicar al maduro una variante de colonización espacial y otra híbrida con
primarias protegidas. Comparar con 3.6.0 a igualdad de semillas, topología
disponible, pintura y cámaras. Controlar la envolvente y la asimetría con
parámetros acotados. Preservar cobertura alfa en Godot al reducir texturas
sin modificar los atlas aprobados. Mantener 6999 triángulos, dos materiales
y aprobación artística por separado. Quedan fuera iluminación, viento y bosque.

## Corteza pintada solicitada el 2026-12-29

Comparar tres pinturas de roble en la misma muestra de tronco y rama con
follaje. Adaptar UV al diámetro y longitud, variar el tono por semilla y
altura sin cambiar la malla. Revisar en Godot frente a la pintura anterior.
La aprobación de pintura y rama precede a la integración en joven, maduro
y centenario. Conservar las referencias anteriores. Evaluar después cada
especie por separado.

El usuario aprobó la muestra B para joven y maduro y la C para centenario.
Integrar como 3.9.0, 3.10.0 y 3.11.0 respectivamente. Conservar geometría
y follaje de 3.2.0, 3.8.0 híbrido y 3.7.0 para los controles. Validar el
pigmento en Godot. [Resultados](../docs/evidence/corteza-roble/informe.md).

## Uniones de madera solicitadas el 2026-12-29

Comparar ensanchamiento y sombreado de los nacimientos de ramas principales
con las referencias B/B/C, a igual semilla, cámara y luz. Mantener follaje,
puntos de anclaje, dos materiales y el máximo de 6999 triángulos. Usar recetas
experimentales separadas y distinguir revisión técnica de aceptación artística.

[Comparativa y reproducción de las uniones 3.12.0–3.14.0](../docs/evidence/uniones-roble/informe.md).

## Raíces superficiales solicitadas el 2026-12-29

Extender la base del tronco con raíces estilizadas, más marcadas al envejecer.
Conservar uniones, copas, pinturas B/B/C y recetas anteriores. Comparar sobre
suelo plano con las mismas semillas, iluminación y cámaras. Comprobar contacto,
continuidad de la malla, dos materiales y el límite de 6999 triángulos.

[Resultados y reproducción de raíces 3.15.0–3.17.0](../docs/evidence/raices-roble/informe.md).

## Plenitud de las copas solicitada el 2026-12-29

Reducir discontinuidades en las tres edades con los atlas pintados aprobados,
la misma madera y las mismas bases de las láminas cruzadas. Conservar las
raíces, el presupuesto y las versiones anteriores. Evaluar cobertura y huecos
en vistas comparables de Godot, con especial atención a la vista cenital.

[Comparativa y reproducción de las copas 3.18.0–3.20.0](../docs/evidence/plenitud-roble/informe.md).

## Variación cromática del follaje solicitada el 2026-12-29

Dar profundidad al interior de la copa y más luz a las puntas mediante
pigmentos reproducibles. Conservar los atlas y el alfa de la pintura, el
tamaño y la orientación de las láminas, la madera y el presupuesto. Comparar
las tres edades con las recetas de plenitud en Godot a igual cámara y luz.

[Comparación de los tonos de follaje 3.21.0–3.23.0](../docs/evidence/tonos-roble/informe.md).

## Crecimiento adaptativo y detalle experimental · 2026-12-29

El usuario autoriza comparar las recetas de tonos (A) con crecimiento hacia
espacio libre, competencia por luz, tres escalas de masas, asimetría y
curvatura según carga (B y C). Se registra una excepción al presupuesto
solo para C, entre 10 000 y 12 000 triángulos por GLB completo, incluidas
raíces, madera y hojas. B conserva el límite de 6999. Contrato 1.10,
recetas separadas con pinturas y muestras de rama ya aprobadas y dos
materiales. Conservar todas las referencias, sin promover candidatas.

Piloto maduro 3100, 5, 11, 22 y extensión al joven y centenario, copa 17,
pintura 2718. Comparar en Godot a cámara y luz comunes, desde cuatro ángulos,
bajo la copa, con madera sola, detalle, sombras y perspectivas a 2, 10 y 30 m.
Separar validación, juicio artístico y rendimiento. Sin LOD, benchmark ni
extensión a otras especies en esta prueba.

El contrato 1.10 fija las versiones 4.0.0 y 4.1.0 para joven, 4.2.0 y
4.3.0 para maduro híbrido y 4.4.0 y 4.5.0 para centenario. En cada pareja
la primera es B y la segunda es C. [Resultados, diagnóstico y reproducción](../docs/evidence/roble-adaptativo/informe.md).

## Follaje de detalle · F1 de pintura · 2026-12-29

El usuario solicita comenzar por tres propuestas visuales para el roble
de alta calidad. Este F1 de pintura es independiente de las fases de
infraestructura. [Comparador](../docs/evidence/follaje-detalle/f1/index.html)
y [vista conjunta](../docs/evidence/follaje-detalle/f1/comparativa.png).

Se generaron tres conceptos independientes en PNG RGBA de 1254 × 1254 con
la herramienta integrada image_gen. Comparten la descripción de una ramilla
con tres brotes. Varían la silueta, los huecos, la paleta y la pincelada.
La semilla no está disponible. Se conservan los originales con sus
[instrucciones y huellas](../docs/evidence/follaje-detalle/f1/propuestas.json).
La cobertura del lienzo con alfa superior al 50 % fue 23,0 % en A Botánica,
28,2 % en B Pincel plano y 38,2 % en C Bosque antiguo. Se revisó la página
en WebKit con miniaturas a tres tamaños. Estas letras identifican pinturas
y son independientes de las versiones de geometría del ensayo anterior.

## Follaje de detalle · F2 y F3 · 2026-12-29

El usuario eligió la combinación recomendada de A en puntas, B como
pincelada principal y C para el interior, y pidió continuar. F2 incluye
atlas compartido, anclajes y dos geometrías de tres láminas fijas. F3
las compara en una rama real del maduro 3100, con las mismas cámaras,
madera y luces. [Informe, límites y reproducción](../docs/evidence/follaje-detalle/f3/informe.md).

Se ensayaron en la rama la distribución jerárquica por exposición y
el sombreado con pigmento y normales suaves. Antes de integrar el árbol se requiere
aprobación de la muestra. El alcance comprende distribución y luz de copa (F4–F5), piloto maduro (F6),
otras edades (F7) y comparación (F8). Mantener las recetas existentes,
dos materiales y la excepción de 10 000–12 000 solo para detalle.
El ensayo no modifica el límite de 6999 de los perfiles optimizados.


## Follaje de detalle · Integración F4–F8 · 2026-12-30

El usuario [aprobó el atlas y la rama curva](../docs/evidence/follaje-detalle/f3/user-acceptance.json)
y pidió continuar. Se amplía la excepción de detalle a D, con el mismo
intervalo de 10 000–12 000 triángulos y dos materiales. Se conservan
B, C y las recetas anteriores. En el contrato 1.10, D usa las recetas
4.6.0, 4.7.0 y 4.8.0 para joven, maduro y centenario respectivamente.

F4 distribuye las ramillas en la copa por masa, espacio y exposición.
F5 conserva los pliegues y el pigmento de F3, con normales suaves.
F6 verifica el piloto maduro 3100 y F7 las otras edades. F8 compara las
12 candidatas con B y C a igual cámara y luz. [Resultados y reproducción](../docs/evidence/follaje-detalle/f8/informe.md).
Aceptación artística de árboles completos pendiente. Sin nuevas pruebas de FPS.

## Ramillas curvas optimizadas · 2026-12-30

El usuario solicita trasladar el follaje de D a la madera de B y mantener
el máximo de 6999 triángulos y dos materiales. Se reutilizan el atlas y la
rama F3 aprobados. La variante E compensa la menor cantidad de grupos
con densidad interior, puntas abiertas, diagonales y pliegues selectivos.
Contrato 1.10, recetas 4.9.0 joven, 4.10.0 maduro y 4.11.0 centenario.
El piloto maduro 3100 precedió al lote de cuatro semillas por edad.
[Comparación B/E/D y reproducción](../docs/evidence/follaje-detalle/optimizadas/informe.md).
Sin cambios en los presupuestos de B, C o D, las referencias ni el alcance de LOD.
El usuario aceptó E como referencia optimizada para los casos presentados.
Se conservan los perfiles predeterminados y las recetas anteriores.

## Viento procedural en Godot · 2026-12-30

El usuario amplía el alcance al viento en GPU. Piloto sobre el maduro
3100/17/2718 en E (4.10.0, ≤6999) y D (4.7.0, excepción existente de
10 000–12 000). Conservar las exportaciones originales, pigmentos, dos
materiales y atlas. El trabajo se limita al viento, sin iniciar LOD, bosque,
otras especies, crecimiento ambiental ni cambios de pintura.

1. V1 genera atributos reproducibles de flexión y anclaje a partir de la
   estructura y los triángulos reales de la madera.
2. V2 mantiene fijas las raíces y flexiona el eje y las primarias.
3. V3 propaga el movimiento del padre y superpone flexión de órdenes 2–4.
4. V4 anima cada lámina pintada alrededor de su tallo.
5. V5 comparte ráfagas y turbulencia con dirección, intensidad y frecuencia
   regulables en tiempo real.
6. V6 compara ambas calidades en Godot. Comprobar reposo, aislamiento de
   capas, contactos, silueta, alfa y sombras. Separar la verificación técnica
   de la aceptación artística. Sin nuevas mediciones de rendimiento.

[Resultados V1–V6 y reproducción del piloto](../docs/evidence/viento/informe.md).
La revisión técnica del maduro 3100 no amplía la aceptación artística de E a
la animación ni cambia el estado de D.

El usuario valoró positivamente el piloto y pidió hacer más visible la dirección.
El ajuste 0.1.1 del shader refuerza el empuje de las ráfagas sobre la copa.
Se compara con el piloto a igual cámara, tiempo e intensidad en sentidos opuestos.

El usuario aprobó el viento del maduro 3100 con el ajuste 0.1.1 el 2026-12-30.
La aceptación comprende el movimiento de E y D. La evaluación de la geometría
de D como referencia de detalle sigue separada.

## LOD automático solicitado el 2026-12-30

El usuario activa la segunda prioridad tras aprobar el viento. Derivar del
mismo maduro D 3100/17/2718 cuatro mallas y un impostor en Godot. D conserva
la excepción existente de 12 000 triángulos. Para LOD1 rige el máximo de
6999, LOD2 y LOD3 apuntan a 3500 y 1200. Probar cambios a 15, 35, 65 y
120 m, conservando el origen, el movimiento y las pinturas. Comparar
silueta, color, contactos, sombras y transiciones con controles reproducibles.
Mantener E como referencia independiente. Sin otras especies ni benchmark.

[Resultados LOD 0.1.0, integración y reproducción](../docs/evidence/lod/informe.md).
Piloto 3100 y controles 5, 11 y 22. La prueba de distancia incluye una banda
de retorno y fundido temporal. El impostor utiliza 16 vistas y viento reducido.

## Madera estilizada solicitada el 2026-12-30

El usuario dio una valoración positiva del LOD y activó la tercera prioridad.
[Shadeland](https://github.com/xikhar/shadeland) es una referencia opcional de
pintura generada por código. Mantener los atlas y contratos anteriores.

1. M1. Proponer pinturas repetibles sobre la horquilla con raíces y follaje
   del maduro optimizado E 3100/17/2718. Comparar con la corteza B a igualdad
   de malla, luz y cámara en Godot. Revisar veta, nudos, cicatrices, líquenes,
   costuras y contacto. Obtener aprobación de pintura y rama antes de integrarlas.
2. M2. Tras la elección, estudiar edad, musgo localizado, continuidad en los
   cuellos, silueta de las raíces y reparto por curvatura. Preservar anclajes,
   dos materiales y el máximo de 6999 triángulos en el árbol optimizado completo.
3. M3. Validar las recetas nuevas en Godot, incluyendo sombras, viento y LOD
   sobre las calidades correspondientes. No ampliar excepciones de presupuesto.

[M1, resultados y reproducción](../docs/evidence/madera/m1/informe.md).
El 2026-12-30 el usuario eligió conservar la corteza actual y aplazar los
cambios de textura. Miel, Siena y Bosque quedan como estudios sin integrar.
M2 y M3 siguen sin iniciar.

## Actualización de especies · 2026-12-30

El usuario prioriza la actualización de las especies existentes y mantiene la
corteza actual. Empezar por el sauce, seguido del abedul y el pino. Conservar
las recetas aprobadas y distinguir la revisión de rama de la integración.

1. S1. Usar la primera rama real del sauce adulto 1.1.0, piloto 7100/17/2718
   y controles 7101–7103. Revisar profundidad, continuidad de las cortinas y
   movimiento con las pinturas actuales. Comparar en Godot con la rama 0.2.0.
   Presupuestar el árbol antes de integrar, con dos materiales y ≤6999 tris.
2. S2. Tras aprobación de la muestra, validar el sauce completo en una receta
   aparte, revisar anclajes, suelo, sombras y viento en los cuatro casos.
3. Estudiar a continuación la transparencia de las ramillas de abedul y los
   pisos de acículas del pino con sus propias muestras.

[S1, rama Cascada y visor de viento](../docs/evidence/sauce-pintado/cascada-01/informe.md).
Se verificaron las primeras ramas de las cuatro semillas. La aceptación
artística y la integración en los árboles completos quedan pendientes.

## S2 · Replanteamiento del sauce adulto · 2026-12-30

El usuario valora positivamente el follaje de la muestra Cascada y solicita
un cambio fundamental del sauce inspirado en ProcThreeTree. Se conserva S1
para el follaje y se amplía S2 a una arquitectura propia, con tronco sinuoso,
brazos que se bifurcan en profundidad, copa escalonada y hebras que descienden
hasta un contorno irregular. Referencia de diseño en la
[guía de sauce de TreeGen](https://github.com/SamG-Coder/ProcThreeTree/blob/0a246aff3b4439c457edbe6ea6d10490749690b3/docs/trees/weeping-willow.md).
Sin importar modelos, código ni pinturas externas.

Ensayar una receta experimental separada con las semillas 7100–7103/17/2718,
el mismo atlas y la misma corteza. Comparar frente, perfil, estructura, copa
y movimiento en Godot con 1.1.0. Mantener dos materiales y ≤6999 tris.
La valoración del follaje no supone aprobación de la silueta ni reemplaza
la receta anterior en el catálogo.

[Resultados del ensayo S2 y reproducción](../docs/evidence/sauce-pintado/boveda-01/informe.md).
Bóveda 0.1.0 se verificó en cuatro adultos. Pendiente de valoración artística
antes de decidir su incorporación al catálogo.

## S3 y S4 · Sauce adulto en dos calidades · 2026-12-30

El usuario valoró positivamente Bóveda y pidió continuar con S3 y S4.
Autoriza expresamente una excepción al límite de 6999 triángulos solo
para una variante de detalle del sauce, de 10 000 a 12 000 triángulos
incluida la madera. La variante optimizada conserva el máximo de 6999.
Ambas mantienen las dos pinturas aprobadas, dos materiales y viento GPU.

- S3. Redistribuir la geometría entre madera fina, copa y cortinas según
  curvatura y recorrido. Derivar ambas calidades de la misma estructura
  S2 con las semillas 7100–7103/17/2718.
- S4. Enlazar los abanicos de copa con las caídas, agrupar las hebras por
  rama, variar su recorrido y afinar los remates. Reservar curvas más
  resueltas y ramillas finas adicionales para la variante de detalle.
- Verificar presupuesto, contactos, movimiento y repetibilidad. Comparar
  con Bóveda en Godot desde varias orientaciones. Mantener el catálogo
  y las recetas anteriores hasta valoración artística.

[Resultados de S3 y S4](../docs/evidence/sauce-pintado/capas-01/informe.md).
Verificados cuatro adultos en ambas calidades, con 6994 y 11 806
triángulos. El usuario valoró positivamente S4.

## S5 · Separación de las cortinas del sauce · 2026-12-30

El usuario valoró positivamente S4 y pidió continuar. Como siguiente
ajuste del sauce se ensayarán claros laterales en las cortinas bajas,
el punto pendiente de la última comparación. Mantener S4 como referencia
artística y conservar sus presupuestos, materiales, copa superior y viento.
La excepción de detalle sigue limitada a la variante de 10–12 mil tris.

- Derivar ambas calidades de los mismos claros, determinados por las hebras
  del árbol y su horquilla, independientemente de la cámara.
- Comparar con S4 en 7100–7103/17/2718 desde varias orientaciones. Medir
  la visibilidad de la madera baja y el volumen aparente de la copa.
- Verificar GLB, viento y contactos. Mantener el catálogo histórico.
  Después de esta revisión del sauce, continuar con la muestra de abedul.

[Resultados y reproducción de S5](../docs/evidence/sauce-pintado/claros-01/informe.md).
En 96 comparaciones la superficie proyectada de madera baja aumentó
un 3,43 % en conjunto y la de follaje disminuyó un 2,51 %. S5 pendiente
de valoración artística. S4 se conserva como referencia.

## A1 · Ramillas de abedul · 2026-12-30

El usuario pide comenzar la actualización del abedul. Comparar tres
distribuciones con una rama de media copa del adulto 1.0.0. Mantener
la misma primaria y sus cinco secundarias, el atlas, la corteza, los dos
materiales y las semillas originales de los cuatro casos 6100–6103.
Estudiar apertura lateral, caída progresiva y agrupación irregular sin
aumentar el coste de las cruzadas. Proyectar el presupuesto completo antes
de mallar, con máximo de 6999 triángulos. Verificar anclajes, repetición
y vistas en Godot con luz y cámara comunes por caso. La aprobación de la
muestra precede a la integración. El ensayo se limita a distribución
estática. Se conservan el catálogo y la valoración pendiente de sauce S5.

[Resultados de A1 y reproducción](../docs/evidence/abedul-pintado/distribucion-01/informe.md).
Se verificaron 16 ramas de 336 triángulos con cámara común por caso.
Racimos conserva más área aparente que Abanico y deja más huecos que
la referencia en 19 de 24 vistas. Recomendación pendiente de revisión
artística. El adulto 1.0.0 permanece como referencia.

## A2 · Abedul adulto con Racimos · 2026-12-30

El usuario [acepta la muestra recomendada](../docs/evidence/abedul-pintado/distribucion-01/user-acceptance.json)
y pide continuar. Integrar C en una candidata experimental de 10 m, con
tronco sinuoso, ramificación irregular, brotes interiores, tono según
exposición y viento en Godot. Mantener atlas, corteza, dos materiales y
máximo de 6999 triángulos. Comparar 6100–6103 con el adulto 1.0.0 bajo
las mismas cámaras y luz. Revisar conexiones en reposo y en flexión,
sombras, transparencia y repetición. Conservar el catálogo y separar
aceptación artística de la revisión técnica. Sin LOD ni benchmark.

[Resultados y reproducción de A2](../docs/evidence/abedul-pintado/racimos-01/informe.md).
Cuatro adultos de 6950 triángulos con viento. El fondo central bajó en
32 de 32 comparaciones frente a 1.0.0. El adulto A2 y su movimiento
quedan pendientes de valoración. Se mantiene 1.0.0 en catálogo.

## A3 · Uniones del abedul · 2026-12-30

El usuario pide mejorar las uniones de las ramas y, sobre todo, la
conexión entre raíces y tronco del adulto A2. Prolongar la superficie
del tronco hasta el suelo y dar volumen a los nacimientos de las
primarias. Revisar también la transición visual hacia las secundarias.
Preservar copa, pintura, viento, dos materiales y máximo de 6999 tris.
Comparar A2 y A3 a cámara y luz comunes en 6100–6103, con primeros planos,
madera aislada y árboles completos. Mantener las candidatas separadas
y el catálogo histórico. La petición no aprueba el adulto completo.

[Resultados de A3](../docs/evidence/abedul-pintado/uniones-01/informe.md).
Cuatro adultos de 6992 triángulos. Base continua hasta el suelo, 18 cuellos
principales y suavizado de los nacimientos. Las ramas conservan solapes.
Follaje A2 intacto. El usuario descartó la forma de la base de A3.

## A4 · Recuperación de las raíces del abedul · 2026-12-30

El usuario pide mejorar la base o volver a la anterior. Se recuperan el
tronco y las cuatro raíces de A2 con su pintura y sombreado, manteniendo
los cuellos y el suavizado de las ramas de A3. Se conserva A3 como
ensayo histórico. El catálogo sigue sin cambios.

[Resultados de A4](../docs/evidence/abedul-pintado/base-restaurada/informe.md).
Las cinco vistas del pie coinciden exactamente con A2 en las cuatro
semillas. 6878 triángulos y dos materiales. Pendiente de valoración artística.

## P1 · Distribución de acículas del pino · 2026-12-30

El usuario autoriza empezar la revisión del pino. Comparar la primera rama
baja del adulto pintado 2.3.0 con A · Abanico, B · Cascada y C · Estratificada.
Mantener la madera, la corteza y el atlas de acículas en las cuatro muestras.
Revisar desde varios ángulos, con fondo claro y oscuro, sombras y distancia
en Godot. Usar las cuatro semillas históricas 5100–5103. El visor de ramas
y las comprobaciones de exportación se comparten con A1 del abedul.

[Comparación de ramas P1](../docs/evidence/pino-pintado/distribucion-01/informe.md).
Cada alternativa reserva 84 triángulos de follaje por primaria. Con las
48 primarias, las tres cruzadas apicales y la madera de 2.3.0 se proyectan
hasta 6350 triángulos y dos materiales. Es una estimación para el adulto.

Tras la elección artística de la rama, revisar la inclinación por altura,
la separación de los pisos, el ápice y las uniones en una receta aparte.
Volver a calcular el presupuesto con la madera nueva y verificar el adulto
en Godot antes de añadir viento en GPU. Se conserva 2.3.0 en el catálogo.

## P2 · Pino estratificado adulto y viento · 2026-12-30

El usuario [eligió la rama C](../docs/evidence/pino-pintado/distribucion-01/user-acceptance.json)
y autorizó continuar. Integrar sobre las 48 primarias de las cuatro semillas
del pino pintado, graduar la postura y el alcance por piso, ajustar la
transición a la guía, reforzar los cuellos y ensanchar discretamente el pie.
Conservar la pintura y la referencia 2.3.0 en el catálogo. Añadir flexión
del tronco, ramas, ramillas y acículas en GPU, con controles de viento.

[Resultados de P2](../docs/evidence/pino-pintado/estratificada-01/informe.md).
La nueva madera lleva el presupuesto a 6750 triángulos, con dos materiales.
El ensayo inicial perdió cobertura arriba. La receta 0.1.1 reajusta el
alcance de los pisos. Se comprobaron comparaciones con geometría histórica,
sombras, anclajes y movimiento en Godot. Pendiente de valoración del adulto.
