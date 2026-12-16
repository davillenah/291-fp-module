# Introducción

La presente memoria calcula el caudal y la presión que necesita en su alimentación el sistema de columnas húmedas de clase I, según la norma NFPA 14, recorriendo el camino crítico desde la boca de 65 mm hidráulicamente más alejada.

# Datos de diseño

@@SPRINKLERED@@ Superficie de la planta mayor: @@FLOOR_AREA@@ m². Pérdida en la válvula de la boca: @@VALVE_LOSS@@ bar (@@VALVE_SOURCE@@).

# Metodología general de cálculo

La columna más alejada entrega @@OUTLET_FLOW@@ L/min por cada una de sus dos bocas de 65 mm hidráulicamente más alejadas, con al menos @@OUTLET_PRESSURE@@ bar residuales en la salida de la boca más alejada. Cada columna adicional suma @@ADDITIONAL@@ L/min; en un edificio sin rociadores con plantas mayores que @@LARGE_AREA@@ m², la segunda columna suma @@SECOND_LARGE@@ L/min. El caudal total no supera los @@CAP@@ L/min.

Las pérdidas por fricción se calculan con la fórmula de Hazen-Williams en unidades SI, p_m = 6,05 · 10⁵ · Q^1,85 / (C^1,85 · d^4,87) bar/m, sobre la longitud del tramo más la equivalente de sus accesorios. Se suma el desnivel de 0,0981 bar por metro.

# Desarrollo del cálculo

@@TABLE@@

# Resultados

Demanda del sistema de columnas en la alimentación: **@@FLOW@@ L/min a @@PRESSURE@@ bar**, con @@STANDPIPES@@ columnas en el cálculo. En un edificio con rociadores, la fuente se dimensiona por la mayor entre esta demanda y la de los rociadores con sus mangueras.

# Conclusiones

La fuente de agua y, si hace falta, la bomba deben dar este caudal a esta presión. Los valores de la norma están pendientes de revisión hasta que un profesional matriculado los apruebe.

# Referencias

@@SOURCES@@

# Anexos

## Anexo A - Datos de entrada

El recorrido crítico con sus diámetros interiores, longitudes equivalentes de accesorios y desniveles, la pérdida de la válvula de la boca y la superficie de la planta son datos de entrada del proyecto.
