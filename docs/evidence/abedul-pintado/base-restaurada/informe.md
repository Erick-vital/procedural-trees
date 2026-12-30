# Abedul A4 · Raíces originales y uniones de las ramas

30 de diciembre de 2026 · [Plan](../../../../plans/consolidacion.md)
· [Mediciones y huellas](verification.json)

El usuario descartó el ensanchamiento continuo de [A3](../uniones-01/informe.md).
Se recuperan el tronco y las cuatro raíces de [A2](../racimos-01/informe.md).
Las raíces vuelven a ser piezas separadas que entran en el tronco. En suelo
plano sus extremos quedan unos 8 mm por encima del suelo, como en A2.

![Raíces restauradas en Godot, semilla 6100](6100-a4-pie.png)

La geometría de las ramas coincide con A3. Se conservan los 18 cuellos
principales y el suavizado de los nacimientos. Las ramas siguen solapadas.

![Segunda rama del abedul 6102 en Godot](6102-a4-rama2.png)

## Comprobaciones

- Semillas 6100–6103. Dos exportaciones idénticas de cada GLB y reimportación
  en Blender. 4268 triángulos de madera y 2610 de follaje, dos materiales.
- Las 308 caras del tronco y las raíces coinciden con A2 en posición y UV.
  Se conservaron los pesos de viento de esas piezas y de las hojas.
- Godot 4.7.2 generó 121 capturas. Las cinco vistas del pie por semilla
  coinciden con A2 por SHA-256 del PNG. Se revisaron visualmente primeros
  planos de la base, ramas y árboles completos. Pendiente de valoración artística.

## Uso y reproducción

Con el [Toshiba montado](../../../almacenamiento.md), ejecutar
`./scripts/ver-abedul.sh --uniones`. El visor abre A4 en la base del árbol.
Las teclas 1, 2 y 3 muestran A2, A4 o ambos. Usar el selector para ver
las ramas o el árbol completo. El viento inicia en cero.
Los modelos están en `artifacts/produccion/abedul-a4-01/<semilla>/models/a4/`.
Para repetir en una carpeta nueva con Blender y Godot con pantalla, ejecutar

```sh
PYTHONPATH=src:tests python3 -m unittest test_birch_joints test_birch_clusters test_birch_distribution test_birch test_birch_sample test_blueprints test_blueprint_controls test_oak_wind test_willow_dome test_willow_cascade
python3 scripts/birch_joints.py artifacts/produccion/abedul-a4-repeticion
python3 scripts/birch_joint_evidence.py artifacts/produccion/abedul-a4-repeticion artifacts/produccion/abedul-a4-repeticion/informe
```
