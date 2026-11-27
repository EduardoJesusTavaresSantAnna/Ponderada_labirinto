from collections import deque

DIRECOES = {
    'up': (-1, 0),
    'down': (1, 0),
    'left': (0, -1),
    'right': (0, 1),
}


def bfs(livre, inicio, alvo):
    fila = deque([inicio])
    pai = {inicio: None}
    while fila:
        atual = fila.popleft()
        if atual == alvo:
            break
        for d, (dl, dc) in DIRECOES.items():
            viz = (atual[0] + dl, atual[1] + dc)
            if viz not in pai and livre(viz):
                pai[viz] = (atual, d)
                fila.append(viz)
    if alvo not in pai:
        return None
    rota = []
    pos = alvo
    while pai[pos] is not None:
        pos, d = pai[pos]
        rota.append(d)
    rota.reverse()
    return rota
