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
- `geode_bridge/`: mod en C++ (Geode SDK para Windows GD 2.2074) que expone un servidor TCP local (`127.0.0.1:5555`) con estado del jugador, objetos cercanos (`m_objects`) e inyección de inputs (`handleButton`) con reinicio automático.
- `gd_bridge.py` y `gd_env.py`: cliente TCP y entornos Gymnasium unificados (`GDSimEnv` y `GDRealEnv`) con el mismo vector de observación (280 features).
- `bridge_check.py` y `train_rl.py`: prueba de conexión en vivo / registro de trayectorias reales (`datos/`) y entrenamiento BC + PPO con PyTorch (`modelos/`).
- Método: recursión hacia atrás sobre (frame, estado) con memoización; la política sale de
  elegir en cada estado una acción que lo mantenga dentro del conjunto seguro.

Los parámetros de física (v0, g, tamaño del cubo, hitboxes, impulsos) son valores de ejemplo
y deben medirse del juego real.

## Puente con Geometry Dash real (Windows, cuenta offline)

Para la guía completa de compilación del mod en Geode, protocolo TCP, calibración de físicas con `gd_modos.py`, integración en código propio y entrenamiento, consulta [geode_bridge/README.md](geode_bridge/README.md).

Resumen rápido:

1. Instala **Geometry Dash 2.2074** (Steam en modo offline o cuenta offline) y **Geode** (https://geode-sdk.org/).
2. Instala **Geode CLI** + **Geode SDK** + Visual Studio (C++ Desktop / CMake) en Windows y define la variable de entorno `GEODE_SDK`.
3. Compila e instala el mod desde `estudiantes/bot_geometry_dash/geode_bridge`:
   ```powershell
   cd estudiantes\bot_geometry_dash\geode_bridge
   geode build
   ```
   (o con CMake directamente hacia tu carpeta `geode/mods` de Geometry Dash).
4. En Windows, instala las dependencias de RL en un entorno virtual (`.venv`, no se sube a git):
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements-rl.txt
   ```
5. Abre Geometry Dash, entra a cualquier nivel y verifica el puente desde Python:
   ```powershell
   python bridge_check.py --steps 300 --pattern pulse --log datos\trace.jsonl
   ```
6. Entrena con pre-entrenamiento por imitación en simulador y fine-tuning en el juego real:
   ```powershell
   python train_rl.py --env sim --bc-epochs 10 --updates 50 --save modelos\ppo_gd.pt
   python train_rl.py --env real --bc-epochs 0 --load modelos\ppo_gd.pt --updates 200 --save modelos\ppo_gd_real.pt
   ```
