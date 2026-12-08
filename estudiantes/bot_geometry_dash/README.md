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

## Cómo correrlo

Requiere Python 3.9 o superior y no usa librerías externas.

```bash
cd estudiantes/bot_geometry_dash
python3 main.py              # resuelve los niveles de prueba y muestra los inputs
python3 -m unittest -v       # corre las pruebas
```

## Qué incluye

- `gd_cubo.py`: cubo con picos, bloques, pads, orbes y portales de velocidad.
- `gd_modos.py`: todos los modos (cubo, nave, bola, ovni, onda, robot, araña), gravedad invertida
  (orbes y pads azules y verdes), orbes especiales (dash, negro, araña), objetos (sierras, rampas,
  bloques y picos móviles en vertical y horizontal), altura variable del túnel, modo dual y
  portales de modo, gravedad, tamaño, velocidad, espejo y teletransporte.
- `gd_niveles.py`: un nivel de prueba por mecánica; cada uno solo se pasa usando esa mecánica.
- Método: recursión hacia atrás sobre (frame, estado) con memoización; la política sale de
  elegir en cada estado una acción que lo mantenga dentro del conjunto seguro.

Los parámetros de física (v0, g, tamaño del cubo, hitboxes, impulsos) son valores de ejemplo
y deben medirse del juego real.
