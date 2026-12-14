# Introducción

La presente memoria describe los espacios del edificio que cubre el diseño de detección de incendios: su tamaño, cielorraso, ambiente y zona de detección. No calcula nada: valida el modelo declarado por el proyecto y lo publica para la distribución de detectores y el estudio de causa-efecto.

# Datos de diseño

El edificio tiene @@SPACE_COUNT@@ espacio(s) en @@FLOOR_COUNT@@ piso(s), con una superficie rectangular total de @@TOTAL_AREA@@ m².

@@SPACE_TABLE@@

# Metodología general de cálculo

Cada espacio es un rectángulo con un registro plano: piso, identificador, dimensiones, altura y tipo de cielorraso, etiquetas de ambiente y zona. Las etiquetas de ambiente y el tipo de cielorraso deciden la tecnología de detector y si este harness puede distribuir el espacio. No se modelan locales poligonales, espacios sobre y bajo el cielorraso ni las vías de escape.

# Desarrollo del cálculo

La superficie de cada espacio es su largo por su ancho; el total es la suma de los espacios.

# Resultados

@@FLOOR_TABLE@@

# Conclusiones

Los espacios son la base común de la distribución de detectores y de las zonas que usa el estudio de causa-efecto. Un cambio aquí exige recalcular ambos.

# Referencias

- Descripción del edificio suministrada por el proyecto.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son los de la sección de datos de diseño.
