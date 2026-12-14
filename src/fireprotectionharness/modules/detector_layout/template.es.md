# Introducción

La presente memoria selecciona el tipo de detector de cada espacio, halla la grilla regular de detectores más pequeña que lo cubre, verifica la superficie de cada zona de detección y lista los dispositivos y las cantidades. La norma, el límite de zona y los espacios provienen de las bases de diseño y de la memoria de espacios.

# Datos de diseño

Norma de cobertura: @@STANDARD@@. Superficie máxima de una zona de detección: @@ZONE_LIMIT@@ m². Los valores de cobertura provienen de: @@NORM_TABLE@@.

# Metodología general de cálculo

Selección: detectores de humo por defecto; detectores de calor donde el ambiente daría falsas alarmas a los de humo (cocción, vapor, polvo, escape de vehículos, alta temperatura); prevalece el detector indicado por el proyectista. Los espacios con cielorraso inclinado, con vigas o casetonado, áreas peligrosas, fuerte flujo de aire o ambientes corrosivos no se distribuyen: no se obtuvieron sus reglas de cobertura y necesitan un proyectista.

Distribución: una grilla de nx por ny detectores ubica un detector en el centro de cada celda de dx = L / nx por dy = W / ny. El punto de la celda más lejano de su detector es la semidiagonal √((dx/2)² + (dy/2)²), que no debe superar el radio de cobertura, y la superficie de la celda dx · dy no debe superar la superficie de cobertura cuando la norma la da. Entre las grillas que cumplen ambas se toma la de menos detectores. Cada local se supone plano y rectangular, sin obstrucciones, vigas ni tabiques.

# Desarrollo del cálculo

@@ROOM_TABLE@@

# Resultados

Detectores en total: @@TOTALS@@.

Zonas de detección:

@@ZONE_TABLE@@

Espacios sin proyectar: @@NOT_DESIGNED@@.

Planilla de detectores:

@@DEVICE_TABLE@@

Cómputo de materiales:

@@BOQ_TABLE@@

# Conclusiones

Los espacios sin proyectar, los locales sobre el límite de altura de cielorraso de su detector y las zonas sobre el límite impiden emitir los documentos. Los valores de cobertura y la regla de selección están pendientes de revisión: una persona debe verificarlos contra la norma antes de cualquier uso.

# Referencias

- Bases de diseño y espacios del proyecto.
- Datos normativos de `knowledge/standards`: @@NORM_TABLE@@.

# Anexos

## Anexo A - Datos de entrada

Esta memoria no tiene datos de entrada propios.
