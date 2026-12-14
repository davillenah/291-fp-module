# Introducción

La presente memoria arma la matriz causa-efecto y la lista de interfaces del sistema de detección de incendios: qué dispara cada alarma, pulsador manual y falla, por qué interfaz y con qué lógica de confirmación. Las zonas provienen de la distribución de detectores y la estrategia de evacuación de las bases de diseño; las interfaces y sus responsables provienen de la estrategia de incendio del proyecto.

# Datos de diseño

Estrategia de evacuación: @@STRATEGY@@.

# Metodología general de cálculo

Las causas son la alarma de cada zona de detección, los pulsadores manuales, las fallas y las entradas de estado de otros sistemas. Los efectos son las interfaces de salida que lista el proyecto y la indicación en el panel. Una interfaz actúa sobre una causa según su disparo: cualquier alarma, las zonas listadas, los pulsadores manuales o las fallas. Cada interfaz tiene un tipo de señal, un responsable, una lógica de confirmación y, cuando la lógica necesita un tiempo, la demora que da la estrategia de incendio: no se supone ninguna demora. Las interfaces de extinción son solo señales. Una evacuación por fases o por etapas necesita la secuencia de zonas de la estrategia de incendio: cuando una interfaz de notificación no lista zonas, se informa y no se deriva.

# Desarrollo del cálculo

La matriz tiene @@CAUSES@@ causa(s), @@EFFECTS@@ efecto(s) y @@CELLS@@ celda(s).

@@MATRIX_TABLE@@

# Resultados

Lista de interfaces, con un registro de ensayo vacío por línea:

@@INTERFACE_TABLE@@

Asuntos abiertos de la secuencia de evacuación: @@ISSUES@@.

# Conclusiones

La matriz debe acordarse con el ingeniero de incendio, los responsables de las interfaces y la autoridad. Una secuencia de evacuación no definida impide emitir los documentos. Cada interfaz se ensaya en la puesta en marcha.

# Referencias

- Estrategia de incendio y lista de interfaces suministradas por el proyecto.

# Anexos

## Anexo A - Datos de entrada

Las interfaces son las de las entradas del proyecto.
