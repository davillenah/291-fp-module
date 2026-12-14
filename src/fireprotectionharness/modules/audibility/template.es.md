# Introducción

La presente memoria verifica que los avisadores acústicos de alarma alcancen el nivel sonoro exigido en el oyente más lejano de cada área. El margen sobre el nivel ambiente y el nivel mínimo provienen de las bases de diseño; los avisadores, las distancias y los niveles ambiente provienen del proyecto.

# Datos de diseño

Margen sobre el nivel ambiente: @@MARGIN@@ dB. Nivel mínimo: @@MINIMUM@@ dB.

# Metodología general de cálculo

El nivel de un avisador cae con la distancia por propagación esférica en campo libre: L(d) = L(1 m) − 20 · log10(d), es decir 6 dB por cada duplicación de la distancia, más una atenuación adicional dada por el proyecto para puertas y paredes. El nivel exigido es el nivel ambiente más el margen, y no menor que el nivel mínimo cuando lo hay. La distancia para el nivel exigido es d = 10^((L(1 m) − exigido − adicional) / 20). No se modelan paredes, puertas ni la acústica del local: la distancia es una cota superior para el mismo nivel en un edificio real.

# Desarrollo del cálculo

@@AREA_TABLE@@

# Resultados

El menor margen del proyecto es @@WORST@@ dB. Áreas que no cumplen: @@FAILING@@.

# Conclusiones

Un área que no cumple impide emitir los documentos hasta que un avisador más potente, otra posición o una medición en obra muestren el nivel exigido. Los niveles exigidos están pendientes de revisión hasta que una persona los apruebe.

# Referencias

- Bases de diseño del proyecto.
- Datos de los avisadores suministrados por el proyecto.

# Anexos

## Anexo A - Datos de entrada

Los avisadores y los oyentes son los de las entradas del proyecto.
