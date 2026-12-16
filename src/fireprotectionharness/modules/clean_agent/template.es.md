# Introducción

La presente memoria calcula la cantidad de agente limpio halocarbonado que necesita cada recinto protegido por inundación total, según la norma NFPA 2001, y la concentración que alcanza a la temperatura máxima del recinto.

# Datos de diseño

Agente: @@AGENT@@ (@@SOURCE@@). Volumen específico del vapor: s = @@K1@@ + @@K2@@ · t m³/kg, con t en °C. Concentración de extinción de clase A: @@EC_A@@ %; concentración mínima de extinción para heptano: @@HEPTANE@@ %; concentración de extinción de clase B: @@EC_B@@ %. NOAEL: @@NOAEL@@ %.

# Metodología general de cálculo

Concentración mínima de diseño: para clase A, la mayor entre la concentración de extinción por @@SF_AUTO@@ (actuación automática) o por @@SF_MANUAL@@ (solo manual) y la del heptano; para clase B, la de extinción por @@SF_B@@.

Cantidad de agente: W = V / s · C / (100 − C), con V el volumen neto, C la concentración de diseño y s el volumen específico a la temperatura mínima del recinto. Si una misma reserva protege varios recintos, se aumenta por el factor de tes de la cañería. Si la presión ambiente difiere más del 11 % de la del nivel del mar, se corrige por altitud. La concentración a la temperatura máxima es C = 100 · W · s / (V + W · s).

Se mantiene al menos el @@RETENTION@@ % de la concentración de diseño en la altura máxima del contenido protegido durante @@RETENTION_MIN@@ minutos, verificado con el ensayo de estanqueidad del recinto.

# Desarrollo del cálculo

@@TABLE@@

# Resultados

Cantidad total de agente: **@@TOTAL@@ kg**. Si una sola reserva protege todos los recintos de a uno, alcanza con la del recinto mayor: **@@LARGEST@@ kg**.

# Conclusiones

En un área normalmente ocupada, una concentración a la temperatura máxima mayor que el NOAEL impide emitir los documentos. Los valores de la norma están pendientes de revisión hasta que un profesional matriculado los apruebe, y la cantidad definitiva la fija el cálculo de flujo del sistema listado.

# Referencias

@@SOURCES@@

# Anexos

## Anexo A - Datos de entrada

Las constantes y concentraciones del agente salen del listado del agente y del sistema. Los volúmenes netos, las temperaturas, la altitud, la actuación y el conteo de tes son datos de entrada del proyecto.
