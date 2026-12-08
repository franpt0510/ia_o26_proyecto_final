"""Pruebas de gd_bridge y gd_env (incluye simulacion TCP del mod Geode)."""
from __future__ import annotations

import json
import socket
import threading
import unittest

from gd_bridge import GDBridgeClient, KIND_HAZARD, KIND_SOLID, OBS_DIM, encode_observation
from gd_env import GDRealEnv, GDSimEnv, extract_sim_state, generar_nivel_aleatorio
from gd_modos import Nivel, SUELO, simulador
from gd_niveles import nivel_nave


class PruebasEncoder(unittest.TestCase):
    def test_encode_observation_tiene_dimension_fija_y_campos_esperados(self):
        state = {
            "x": 120.0,
            "y": 60.0,
            "vy": 5.0,
            "on_ground": False,
            "upside_down": True,
            "mini": True,
            "speed": 9.0,
            "mode": "nave",
            "dual": False,
            "prev_hold": True,
            "objects": [
                [150.0, 30.0, 30.0, 30.0, KIND_HAZARD, 2],
                [300.0, -30.0, 60.0, 30.0, KIND_SOLID, 0],
            ],
        }
        obs = encode_observation(state)
        self.assertEqual(len(obs), OBS_DIM)
        self.assertAlmostEqual(obs[0], 60.0 / 300.0)
        self.assertAlmostEqual(obs[1], 5.0 / 20.0)
        self.assertEqual(obs[2], 0.0)  # on_ground
        self.assertEqual(obs[3], 1.0)  # upside_down
        self.assertEqual(obs[4], 1.0)  # mini
        self.assertEqual(obs[7], 1.0)  # prev_hold
        self.assertEqual(obs[8 + 1], 1.0)  # mode "nave" one-hot
        # Primer objeto es hazard (kind=2 -> slot index 1 en one-hot de 6)
        self.assertAlmostEqual(obs[16], 150.0 / 600.0)
        self.assertEqual(obs[16 + 4 + 1], 1.0)
        # Padding al final debe ser cero
        self.assertEqual(obs[-1], 0.0)


class PruebasSimEnv(unittest.TestCase):
    def test_sim_env_resuelve_nivel_nave_con_acciones_optimas(self):
        nivel = nivel_nave()
        acciones = simulador(nivel).resolver()
        self.assertIsNotNone(acciones)

        env = GDSimEnv(nivel=nivel, procedural=False)
        obs, info = env.reset()
        self.assertEqual(len(obs), OBS_DIM)
        self.assertEqual(info["x"], 0.0)

        done = False
        total_reward = 0.0
        for h in acciones:
            obs, rew, terminated, truncated, info = env.step(h)
            total_reward += rew
            self.assertEqual(len(obs), OBS_DIM)
            self.assertFalse(truncated)
            if terminated:
                done = True
                break

        self.assertTrue(done)
        self.assertTrue(info["won"])
        self.assertFalse(info["dead"])
        self.assertGreater(total_reward, 50.0)

    def test_sim_env_muere_si_no_salta_en_pico(self):
        nivel = Nivel(spikes=[(120, 30, 30, SUELO)], end_x=500)
        env = GDSimEnv(nivel=nivel, procedural=False)
        env.reset()
        terminated = False
        info = {}
        for _ in range(100):
            _, rew, terminated, _, info = env.step(0)
            if terminated:
                self.assertEqual(rew, -20.0)
                break
        self.assertTrue(terminated)
        self.assertTrue(info["dead"])

    def test_generador_procedural_produce_niveles_validos(self):
        for seed in range(5):
            n = generar_nivel_aleatorio(seed=seed, longitud=1500.0)
            sim = simulador(n)
            s = extract_sim_state(sim, 0, sim.estado_inicial, 0)
            self.assertEqual(len(encode_observation(s)), OBS_DIM)


class PruebasRealBridgeTCP(unittest.TestCase):
    def test_real_env_protocolo_tcp_muerte_reinicio_y_victoria(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.bind(("127.0.0.1", 0))
        server.listen(1)
        port = server.getsockname()[1]

        received_cmds: list[dict] = []
        errors: list[Exception] = []

        def fake_geode_mod() -> None:
            try:
                conn, _ = server.accept()
                conn.settimeout(2.0)
                f = conn.makefile("r", encoding="utf-8")

                def send_state(x: float, step: int, dead: bool = False, won: bool = False) -> None:
                    msg = {
                        "x": x,
                        "y": 0.0,
                        "vy": 0.0,
                        "on_ground": True,
                        "upside_down": False,
                        "mini": False,
                        "speed": 6.0,
                        "mode": "cubo",
                        "dual": False,
                        "prev_hold": False,
                        "percent": min(100.0, x / 10.0),
                        "level_length": 1000.0,
                        "dead": dead,
                        "won": won,
                        "step": step,
                        "objects": [[150.0, 0.0, 30.0, 30.0, KIND_HAZARD, 2]],
                    }
                    conn.sendall((json.dumps(msg) + "\n").encode("utf-8"))

                # Episodio 1: frame 0 -> cmd -> frame 1 (muere y auto-reinicia sin esperar cmd)
                send_state(0.0, 0)
                cmd0 = json.loads(f.readline())
                received_cmds.append(cmd0)
                send_state(10.0, 1, dead=True)

                # Episodio 2: frame 0 -> cmd -> frame 1 (gana)
                send_state(0.0, 0)
                cmd1 = json.loads(f.readline())
                received_cmds.append(cmd1)
                send_state(1000.0, 1, won=True)

                conn.close()
            except Exception as exc:  # pragma: no cover
                errors.append(exc)
            finally:
                server.close()

        th = threading.Thread(target=fake_geode_mod, daemon=True)
        th.start()

        env = GDRealEnv(host="127.0.0.1", port=port, timeout=2.0)
        try:
            obs, info = env.reset()
            self.assertEqual(len(obs), OBS_DIM)
            self.assertEqual(info["x"], 0.0)

            obs, rew, terminated, truncated, info = env.step(1)
            self.assertTrue(terminated)
            self.assertFalse(truncated)
            self.assertTrue(info["dead"])
            self.assertEqual(rew, -20.0)

            obs2, info2 = env.reset()
            self.assertEqual(len(obs2), OBS_DIM)
            self.assertEqual(info2["x"], 0.0)

            obs2, rew2, terminated2, _, info2 = env.step(0)
            self.assertTrue(terminated2)
            self.assertTrue(info2["won"])
            self.assertGreater(rew2, 50.0)
        finally:
            env.close()

        th.join(timeout=2.0)
        self.assertEqual(errors, [])
        self.assertEqual(received_cmds, [{"hold": 1, "reset": 0}, {"hold": 0, "reset": 0}])


if __name__ == "__main__":
    unittest.main()
