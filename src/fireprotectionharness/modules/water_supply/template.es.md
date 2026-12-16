# Introducción

La presente memoria determina la reserva de agua contra incendio, la capacidad neta del tanque que la guarda según NFPA 22, el tiempo de llenado de la fuente y la pérdida de carga de la red exterior privada según NFPA 24, a partir de las demandas de los sistemas de rociadores y de columnas húmedas.

# Datos de diseño

@@DECLARED@@ (@@TANK_SOURCE@@). Reposición automática durante el incendio: @@AUTOMATIC@@ L/min; caudal de la fuente de llenado: @@FILL@@ L/min (@@REFILL_SOURCE@@).

# Metodología general de cálculo

La reserva guarda el mayor volumen entre la demanda de los rociadores con sus mangueras, durante la duración que fija NFPA 13 para su riesgo, y la demanda de las columnas húmedas durante @@STANDPIPE_DURATION@@ min (NFPA 14).

La capacidad neta del tanque, más la reposición automática durante esa duración, cubre la reserva. La capacidad neta de un tanque de aspiración es el volumen entre la entrada del rebalse y la placa antivórtice. La fuente de llenado repone el volumen necesario en no más de @@MAX_HOURS@@ h.

La red exterior se calcula con la fórmula de Hazen-Williams en unidades SI al mayor caudal de las demandas, sumando el desnivel. Si alimenta hidrantes, su diámetro nominal no es menor que @@MIN_HYDRANT@@ mm.

# Desarrollo del cálculo

@@RESERVE_TABLE@@

Gobierna la demanda de @@GOVERNING@@: @@REQUIRED@@ m³ durante @@DURATION@@ min. Capacidad neta necesaria descontando la reposición automática: @@NET@@ m³. Menor tamaño normalizado de tanque de acero que alcanza: @@STANDARD@@ m³.

# Resultados

@@TANK@@

@@FILL_TEXT@@

@@MAIN@@

# Conclusiones

El tanque se compra con una capacidad neta no menor que la de esta memoria, medida entre la entrada del rebalse y la placa antivórtice, y la fuente de llenado debe dar el caudal declarado. La pérdida de la red exterior se suma a la presión que necesitan los sistemas. Los valores de la norma están pendientes de revisión hasta que un profesional matriculado los apruebe.

# Referencias

@@SOURCES@@

# Anexos

## Anexo A - Datos de entrada

Las demandas vienen de las memorias de rociadores y de columnas húmedas; el tanque, la reposición, la fuente de llenado y el recorrido de la red exterior son datos de entrada del proyecto.
