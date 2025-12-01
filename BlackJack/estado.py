from .utils import valor_mao

class EstadoJogo:
    def __init__(self, mao_jogador, mao_dealer, baralho, vez_jogador=True):
        self.mao_jogador = mao_jogador
        self.mao_dealer = mao_dealer
        self.baralho = baralho
        self.vez_jogador = vez_jogador

    def acoes_possiveis(self):
        if not self.vez_jogador:
            return []
        valor = valor_mao(self.mao_jogador)
        if valor > 21:
            return []
        if valor == 21:
            return ['parar']
        return ['pedir', 'parar']

    def estado_terminal(self):
        return not self.vez_jogador or valor_mao(self.mao_jogador) > 21

    def mover(self, acao):
        if acao not in self.acoes_possiveis():
            raise ValueError(f"Ação ilegal: {acao}")
        novo_baralho = list(self.baralho)
        nova_mao_jogador = list(self.mao_jogador)
        if acao == 'pedir':
            if novo_baralho:
                nova_carta = novo_baralho.pop()
                nova_mao_jogador.append(nova_carta)
            vez_jogador = valor_mao(nova_mao_jogador) <= 21
            return EstadoJogo(nova_mao_jogador, self.mao_dealer, novo_baralho, vez_jogador)
        return EstadoJogo(nova_mao_jogador, self.mao_dealer, novo_baralho, vez_jogador=False)

    def obter_resultado(self):
        valor_jogador = valor_mao(self.mao_jogador)
        if valor_jogador > 21:
            return -1
        sim_baralho = list(self.baralho)
        sim_mao_dealer = list(self.mao_dealer)
        valor_dealer = valor_mao(sim_mao_dealer)
        while valor_dealer < 17:
            if not sim_baralho:
                break
            sim_mao_dealer.append(sim_baralho.pop())
            valor_dealer = valor_mao(sim_mao_dealer)
        if valor_dealer > 21:
            return 1
        if valor_jogador > valor_dealer:
            return 1
        if valor_jogador < valor_dealer:
            return -1
        return 0    