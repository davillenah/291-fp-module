# Introducción

La presente memoria selecciona la bomba centrífuga de incendio que abastece al sistema de rociadores según la norma NFPA 20: su capacidad normalizada y su presión neta nominal mínima, a partir de la demanda del cálculo hidráulico de rociadores, y verifica que el sistema soporte la presión de la bomba a caudal nulo.

# Datos de diseño

Demanda de la bomba: @@PUMP_FLOW@@ L/min. @@HOSE_CLAUSE@@ Presión que necesitan los rociadores en la base del sistema: @@SPRINKLER_PRESSURE@@ bar; pérdidas en la sala de bombas hasta la base: @@LOSSES@@ bar. Presión de aspiración: mínima @@MIN_SUCTION@@ bar y máxima @@MAX_SUCTION@@ bar (@@SUCTION_SOURCE@@).

# Metodología general de cálculo

Presión neta requerida: P_neta = P_rociadores + pérdidas − P_aspiración mínima. La mayor demanda no supera el @@MAX_RATIO@@ % de la capacidad nominal, que se elige de la tabla de capacidades normalizadas; la presión neta nominal no es menor que @@MIN_NET@@ bar.

Una bomba listada entrega al menos el @@HEAD_OVERLOAD@@ % de su presión nominal al @@OVERLOAD@@ % de su caudal nominal. Entre el caudal nominal y ese punto se toma una recta, y la presión nominal mínima es la requerida dividida por la fracción garantizada a la demanda. A caudal nulo la presión no supera el @@SHUTOFF_RATIO@@ % de la nominal, más la aspiración máxima.

Los diámetros mínimos de aspiración, descarga, válvula de alivio y medidor de caudal se toman de la tabla resumen de bombas centrífugas para la capacidad adoptada. La bomba jockey repone la fuga normal del sistema: su caudal no es menor que esa fuga ni que @@JOCKEY_MIN@@ L/min y, en un sistema solo aéreo, es menor que el caudal de un rociador. La jockey para a la presión a caudal nulo más la aspiración estática mínima, arranca @@JOCKEY_STEP@@ bar por debajo, y la bomba principal arranca @@PUMP_STEP@@ bar por debajo del arranque de la jockey.

# Desarrollo del cálculo

Presión en la descarga de la bomba: @@DISCHARGE@@ bar. Presión neta requerida: @@REQUIRED_NET@@ bar.

@@SELECTION@@

# Resultados

@@SHUTOFF@@

Accionamiento: @@DRIVER@@. @@ASSEMBLY@@

@@JOCKEY@@ (@@LEAKAGE_SOURCE@@)

# Conclusiones

La bomba se compra con una capacidad nominal y una presión neta nominal no menores que las de esta memoria, con su curva certificada por el fabricante. Los valores de la norma están pendientes de revisión hasta que un profesional matriculado los apruebe.

# Referencias

@@SOURCES@@

# Anexos

## Anexo A - Datos de entrada

La demanda proviene del cálculo hidráulico de rociadores; la aspiración, las pérdidas en la sala de bombas y la presión nominal de los componentes son datos de entrada del proyecto.
