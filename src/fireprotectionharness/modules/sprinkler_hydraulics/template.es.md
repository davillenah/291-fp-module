# Introducción

La presente memoria determina el caudal y la presión que necesita el sistema de rociadores automáticos en su alimentación, por el método de densidad y área de la norma NFPA 13, la reserva de agua con la duración exigida y si la fuente de agua los provee. El cálculo recorre el camino crítico desde el rociador más alejado hasta la alimentación, tramo por tramo.

# Datos de diseño

Clasificación del riesgo: @@HAZARD@@. Densidad de diseño: @@DENSITY@@ mm/min sobre un área de @@AREA@@ m². Rociador: factor K = @@K_FACTOR@@ L/min/bar^0,5, área de cobertura @@COVERAGE@@ m² (@@SPRINKLER_SOURCE@@). Chorro de mangueras interiores: @@INSIDE_HOSE@@ L/min.

# Metodología general de cálculo

Rociadores del área de diseño: n = A / A_s, redondeado hacia arriba. Caudal del rociador más alejado: q = máx(D · A_s; K · √p_mín), con la presión mínima de operación de la norma o la mayor del listado del rociador, y su presión p = (q / K)².

Pérdida por fricción de cada tramo, con la fórmula de Hazen-Williams en unidades SI: p_m = 6,05 · 10⁵ · Q^1,85 / (C^1,85 · d^4,87) bar/m, sobre la longitud del tramo más la equivalente de sus accesorios. Se suma el desnivel de 0,0981 bar por metro. En cada nodo aguas arriba, los rociadores que operan descargan q = K · √p a la presión de ese nodo.

Fuente de agua: P = P_s − (P_s − P_r) · (Q / Q_r)^1,85, con la presión estática, la residual y el caudal del ensayo.

# Desarrollo del cálculo

Se requieren @@REQUIRED_SPRINKLERS@@ rociadores en el área de diseño. El rociador más alejado descarga @@REMOTE_FLOW@@ L/min a @@REMOTE_PRESSURE@@ bar (por densidad, @@BY_DENSITY@@ L/min).

@@PATH_TABLE@@

@@PATH_NOTE@@

# Resultados

Demanda de los rociadores en la alimentación: **@@SPRINKLER_FLOW@@ L/min a @@SPRINKLER_PRESSURE@@ bar**, con @@OPERATING@@ rociadores operando. Con el chorro de mangueras de @@HOSE@@ L/min, la demanda total es **@@DEMAND@@ L/min** durante @@DURATION@@ minutos: una reserva de **@@VOLUME@@ m³**. @@DURATION_CLAUSE@@

@@SUPPLY@@

# Conclusiones

Un recorrido crítico que no abarca todos los rociadores del área de diseño, o una fuente que no da la presión necesaria, impide emitir los documentos. Los valores de la norma están pendientes de revisión hasta que un profesional matriculado los apruebe.

# Referencias

@@SOURCES@@

# Anexos

## Anexo A - Datos de entrada

La clasificación del riesgo, el rociador, el recorrido crítico con sus diámetros interiores, longitudes equivalentes de accesorios y desniveles, y el ensayo de la fuente de agua son datos de entrada del proyecto.
