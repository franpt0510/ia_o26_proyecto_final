# Bot para niveles lineales de Geometry Dash

## Objetivo
El objetivo de este proyecto es desarrollar un bot capaz de completar niveles lineales en Geometry Dash, combinando análisis matemático y técnicas de aprendizaje. Dado que el juego es de naturaleza determinista (donde el mismo input en el mismo frame produce siempre el mismo resultado), modelaremos el entorno como un sistema dinámico discreto.

## Enfoque Metodológico (Tres Fases)

1. **Análisis en una Simulación Limpia:**
   Se calcularán de forma matemática qué estados permiten la supervivencia del agente y qué comandos o secuencias de inputs lo mantienen a salvo.

2. **Imitación:**
   Se entrenará una red neuronal para aprender e imitar la política resultante obtenida en la fase de análisis matemático.

3. **Refinamiento con Aprendizaje por Refuerzo:**
   Se corregirán las discrepancias donde la simulación ideal no coincida exactamente con el comportamiento y físicas reales del juego (como hitboxes y aceleración precisa), utilizando aprendizaje por refuerzo.
