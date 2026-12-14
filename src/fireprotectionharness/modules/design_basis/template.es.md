# Introducción

La presente memoria fija las bases de diseño del sistema de detección y alarma de incendios: la norma, la estrategia de evacuación y los criterios que deben cumplir los estudios siguientes. No calcula nada: valida los datos declarados por el proyecto y los pone a disposición de todas las memorias. La estrategia de incendio, la evaluación de riesgo y los requisitos de la autoridad son datos del proyecto.

# Datos de diseño

## Proyecto

| Ítem | Valor |
|---|---|
| Cliente | @@CLIENT@@ |
| Sitio | @@SITE@@ |
| Localidad | @@LOCALITY@@ |

## Norma y estrategia

| Parámetro | Valor |
|---|---|
| Norma de cobertura de detectores | @@STANDARD@@ |
| Estrategia de evacuación | @@EVACUATION_STRATEGY@@ |
| Área máxima de una zona de detección | @@ZONE_MAX_AREA@@ m² |

## Criterios de alimentación

| Parámetro | Valor |
|---|---|
| Duración en reposo | @@STANDBY_H@@ h |
| Duración en alarma | @@ALARM_H@@ h |
| Factor de envejecimiento y temperatura de la batería | @@AGEING_FACTOR@@ |
| Tensión de salida del panel | @@PANEL_VOLTAGE@@ V |
| Tensión mínima en el artefacto | @@APPLIANCE_MIN_VOLTAGE@@ V |
| Caída admisible en circuitos de notificación | @@ALLOWABLE_DROP@@ V |

## Criterios de audibilidad

| Parámetro | Valor |
|---|---|
| Margen sobre el nivel ambiente | @@AUDIBLE_MARGIN@@ dB |
| Nivel mínimo | @@AUDIBLE_MINIMUM@@ dB |

# Metodología general de cálculo

Esta memoria no aplica ningún método de cálculo. Cada dato se valida contra su tipo y su rango físico y se publica sin cambios; los estudios de espacios, detectores, energía, audibilidad y causa-efecto lo leen desde aquí y no lo repiten.

# Desarrollo del cálculo

No hay cálculo: la única verificación es que la tensión mínima en el artefacto sea menor que la tensión del panel.

# Resultados

La norma, la estrategia de evacuación y los criterios de diseño se publican como bases comunes del proyecto. Son datos del proyecto, no resultados: cada estudio posterior los toma de aquí y no los redefine.

# Conclusiones

Un cambio en estos datos exige recalcular las memorias que los leen, en el orden de sus dependencias. Los valores hallados por investigación para la norma están pendientes de revisión hasta que una persona los apruebe.

# Referencias

- Datos suministrados por el proyecto.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son los de la sección de datos de diseño.
