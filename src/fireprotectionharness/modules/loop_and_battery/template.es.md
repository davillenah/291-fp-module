# Introducción

La presente memoria dimensiona la batería del sistema de alarma de incendios, verifica la caída de tensión de los circuitos de notificación y supervisa los lazos direccionables contra los límites del fabricante. Las duraciones, el factor de envejecimiento y las tensiones provienen de las bases de diseño; las cargas, los circuitos y los lazos provienen del proyecto.

# Datos de diseño

Tensión de salida del panel: @@PANEL_VOLTAGE@@ V. Caída admisible en circuitos de notificación: @@ALLOWABLE_DROP@@ V (@@ALLOWABLE_PCT@@ % de la tensión del panel). Factor de envejecimiento y temperatura de la batería: @@AGEING_FACTOR@@.

# Metodología general de cálculo

Batería: C = (I_reposo · T_reposo + I_alarma · T_alarma) · k, donde k es el factor de envejecimiento y temperatura, no menor que 1.

Caída de tensión de un circuito: ΔU = I · ρ · 2 · L / S para los conductores de ida y vuelta, con L la longitud de ida, ρ la resistividad del cobre y S la sección. La caída admisible es la diferencia entre la tensión del panel y la tensión mínima del artefacto. La longitud máxima es aquella en la que la caída alcanza esa admisible.

Lazos: la cantidad de dispositivos, la longitud de cable y la resistencia del lazo se comparan con los límites del fabricante, que da el proyecto.

# Desarrollo del cálculo

Circuitos de notificación:

@@CIRCUIT_TABLE@@

Lazos direccionables:

@@LOOP_TABLE@@

# Resultados

Reposo: @@STANDBY_AH@@ Ah. Alarma: @@ALARM_AH@@ Ah. Capacidad de la batería con el factor: **@@CAPACITY_AH@@ Ah**.

# Conclusiones

Un circuito o un lazo que no cumple impide emitir los documentos hasta adoptar una sección mayor, un recorrido más corto u otro límite del fabricante. Las duraciones y el factor están pendientes de revisión hasta que una persona los apruebe.

# Referencias

- Bases de diseño del proyecto.
- Límites del fabricante de los lazos, dados por el proyecto.

# Anexos

## Anexo A - Datos de entrada

Las cargas, los circuitos y los lazos son los de las entradas del proyecto.
