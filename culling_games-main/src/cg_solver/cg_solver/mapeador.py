import sys
import time

import rclpy
from rclpy.qos import qos_profile_sensor_data
from cg_interfaces.msg import RobotSensors

from .busca import DIRECOES, bfs
from .navegador import Navegador, rota_com_mapa

OPOSTO = {'up': 'down', 'down': 'up', 'left': 'right', 'right': 'left'}


class Mapeador(Navegador):
    def __init__(self):
        super().__init__()
        self.sensores = None
        self.create_subscription(RobotSensors, '/culling_games/robot_sensors', self.receber, qos_profile_sensor_data)
        self.mapa = {(0, 0): 'f'}
        self.visitados = set()

    def receber(self, msg):
        self.sensores = msg

    def ler_sensores(self):
        self.sensores = None
        inicio = time.time()
        while self.sensores is None or time.time() - inicio < 0.05:
            rclpy.spin_once(self, timeout_sec=0.01)
        return self.sensores

    def dfs(self, pos):
        self.visitados.add(pos)
        s = self.ler_sensores()
        for d, (dl, dc) in DIRECOES.items():
            self.mapa[(pos[0] + dl, pos[1] + dc)] = getattr(s, d)
        for d, (dl, dc) in DIRECOES.items():
            viz = (pos[0] + dl, pos[1] + dc)
            if viz not in self.visitados and self.mapa[viz] == 'f':
                self.mover(d)
                self.dfs(viz)
                self.mover(OPOSTO[d])


def main():
    sys.setrecursionlimit(10000)
    rclpy.init()
    no = Mapeador()

    rota_parte1 = rota_com_mapa(no.pegar_mapa())

    no.dfs((0, 0))
    alvo = next(p for p, v in no.mapa.items() if v == 't')
    no.get_logger().info(f'Mapeamento concluido: {len(no.mapa)} celulas, alvo em {alvo}')

    rota_parte2 = bfs(lambda p: no.mapa.get(p, 'b') != 'b', (0, 0), alvo)
    no.get_logger().info(f'Rota com mapa do get_map: {len(rota_parte1)} passos')
    no.get_logger().info(f'Rota com mapa criado: {len(rota_parte2)} passos')
    no.get_logger().info(f'Rotas iguais: {rota_parte1 == rota_parte2}')

    for d in rota_parte2:
        resp = no.mover(d)
    no.get_logger().info(f'Alvo alcancado: {list(resp.robot_pos) == list(resp.target_pos)}')

    no.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
