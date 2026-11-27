import rclpy
from rclpy.node import Node
from cg_interfaces.srv import GetMap, MoveCmd

from .busca import bfs


class Navegador(Node):
    def __init__(self):
        super().__init__('navegador')
        self.map_cli = self.create_client(GetMap, '/get_map')
        self.move_cli = self.create_client(MoveCmd, '/move_command')
        while not self.map_cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Esperando o simulador (ros2 run cg maze)...')
        self.move_cli.wait_for_service()

    def chamar(self, cliente, req):
        futuro = cliente.call_async(req)
        rclpy.spin_until_future_complete(self, futuro)
        return futuro.result()

    def pegar_mapa(self):
        resp = self.chamar(self.map_cli, GetMap.Request())
        linhas, colunas = resp.occupancy_grid_shape
        dados = resp.occupancy_grid_flattened
        return [dados[i * colunas:(i + 1) * colunas] for i in range(linhas)]

    def mover(self, direcao):
        req = MoveCmd.Request()
        req.direction = direcao
        return self.chamar(self.move_cli, req)


def achar(grid, valor):
    for i, linha in enumerate(grid):
        for j, celula in enumerate(linha):
            if celula == valor:
                return (i, j)


def rota_com_mapa(grid):
    inicio = achar(grid, 'r')
    alvo = achar(grid, 't')

    def livre(p):
        return 0 <= p[0] < len(grid) and 0 <= p[1] < len(grid[0]) and grid[p[0]][p[1]] != 'b'

    return bfs(livre, inicio, alvo)


def main():
    rclpy.init()
    no = Navegador()
    rota = rota_com_mapa(no.pegar_mapa())
    no.get_logger().info(f'Rota otima com {len(rota)} passos: {rota}')
    for d in rota:
        no.mover(d)
    no.get_logger().info('Alvo alcancado')
    no.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
