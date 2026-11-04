# Limpieza de resultados locales — 2026-11-04

Autorizada por el usuario para retirar pruebas obsoletas y cachés, conservando
entregas validadas, referencias útiles y fuentes de reproducción.

## Resultado

- Antes: 46 160 322 560 bytes en disco (42,99 GiB).
- Después de la eliminación y de guardar el inventario: aproximadamente 27,82 GiB.
- Recuperado: aproximadamente **15,17 GiB** (16,29 GB decimales).
- Eliminadas 136 carpetas de ensayos sin referencias detectadas.
- Eliminadas 443 carpetas regenerables: `.godot`, `xdg/cache`, `__pycache__`
  y `.pytest_cache`. Las importaciones y los shaders se reconstruirán al abrir
  sus proyectos; la primera apertura puede tardar más.

Se conservan 206 carpetas de resultados referenciados, incluidos los visores,
comparaciones y entregas vigentes de roble maduro, joven y centenario, pino,
sauce, abedul y transiciones. Algunas versiones antiguas permanecen porque los
scripts y protocolos históricos todavía las usan. No se eliminaron archivos
Blender individuales de los resultados retenidos ni recursos originales.

## Selección y verificación

Se revisaron código, scripts Blender/Godot, pruebas, configuraciones, presets,
recursos, documentación, planes, README y ESTADO. Se protegieron nombres de
ensayo citados, rutas explícitas y dependencias cruzadas de manifiestos y galerías
retenidos. Esta selección es conservadora: no pretende identificar todas las
referencias construidas dinámicamente ni garantizar cualquier ensayo histórico.

Antes y después se comprobaron por SHA-256 **2357 archivos fuera de los resultados
y cachés**: sin cambios durante la limpieza. También se verificó que las 206
carpetas protegidas siguen presentes y que las carpetas seleccionadas para borrar
ya no existen. Los cambios previos de trabajo se conservaron. No se regeneraron
árboles ni se repitieron pruebas geométricas: esta operación solo retiró salidas
locales y cachés. La nota de ESTADO y este informe se añadieron después de esa
verificación de integridad.

## Registro y reproducción

- [Selección, tamaños y motivos de conservación](inventario.json).
- [Resumen y huella del registro local](registro-local.json).
- El detalle por archivo y las copias de entradas/manifiestos se conservan en
  `artifacts/mantenimiento/limpieza-20261104/{archivos-eliminados.json,entradas/}`
  y `indice.json`, excluidos de Git. No son fuentes de generación ni una copia
  de seguridad completa. Se trasladaron sin borrarlos para evitar diffs masivos.

Las recetas, semillas, presets, contratos, fuentes y comandos de los informes
originales se conservan. Para volver a producir un resultado, usar el comando de
su informe con una carpeta de salida nueva. Los bytes eliminados no se trasladaron
a otra carpeta ni a la papelera.
