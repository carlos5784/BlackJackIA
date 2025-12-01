import random
import math
from .estado import EstadoJogo
from .utils import valor_mao

class NoMCTS:
    def __init__(self, estado, pai=None, acao=None):
        self.estado = estado
        self.pai = pai
        self.acao = acao
        self.filhos = []
        self.vitorias = 0
        self.empates = 0
        self.derrotas = 0
        self.visitas = 0
        self.acoes_nao_tentadas = self.estado.acoes_possiveis()

    def selecionar_filho_ucb(self):
        C = math.sqrt(2)
        melhor_filho = None
        melhor_score = -float('inf')
        for filho in self.filhos:
            if filho.visitas == 0:
                return filho
            taxa_vitorias = (filho.vitorias - filho.derrotas) / filho.visitas
            taxa_ucb = (taxa_vitorias + 1) / 2
            termo_exploracao = C * math.sqrt(math.log(self.visitas) / filho.visitas)
            score = taxa_ucb + termo_exploracao
            if score > melhor_score:
                melhor_score = score
                melhor_filho = filho
        return melhor_filho

    def expandir(self):
        acao = self.acoes_nao_tentadas.pop()
        novo_estado = self.estado.mover(acao)
        filho = NoMCTS(novo_estado, pai=self, acao=acao)
        self.filhos.append(filho)
        return filho

    def retropropagar(self, resultado):
        nodo = self
        while nodo is not None:
            nodo.visitas += 1
            if resultado == 1:
                nodo.vitorias += 1
            elif resultado == 0:
                nodo.empates += 1
            else:
                nodo.derrotas += 1
            nodo = nodo.pai

def executar_simulacao(estado):
    sim_estado = estado
    while sim_estado.vez_jogador:
        val = valor_mao(sim_estado.mao_jogador)
        if val > 21:
            break
        acao = 'parar' if val >= 17 else 'pedir'
        sim_estado = sim_estado.mover(acao)
    return sim_estado.obter_resultado()

def executar_mcts(estado_raiz, iteracoes=1000):
    raiz = NoMCTS(estado_raiz)
    for _ in range(iteracoes):
        nodo = raiz
        sim_baralho = list(estado_raiz.baralho)
        random.shuffle(sim_baralho)
        sim_mao_jogador = list(raiz.estado.mao_jogador)
        sim_mao_dealer = list(raiz.estado.mao_dealer)
        vez_jogador = raiz.estado.vez_jogador

        while nodo.acoes_nao_tentadas == [] and nodo.filhos != []:
            filho = nodo.selecionar_filho_ucb()
            ac = filho.acao
            if ac == 'pedir':
                if sim_baralho:
                    sim_mao_jogador.append(sim_baralho.pop())
                vez_jogador = valor_mao(sim_mao_jogador) <= 21
            else:
                vez_jogador = False
            nodo = filho

        if nodo.acoes_nao_tentadas != []:
            acao = nodo.acoes_nao_tentadas.pop()
            if acao == 'pedir':
                if sim_baralho:
                    sim_mao_jogador.append(sim_baralho.pop())
                vez_jogador = valor_mao(sim_mao_jogador) <= 21
            else:
                vez_jogador = False
            novo_estado = EstadoJogo(list(sim_mao_jogador), list(sim_mao_dealer), list(sim_baralho), vez_jogador)
            filho = NoMCTS(novo_estado, pai=nodo, acao=acao)
            nodo.filhos.append(filho)
            nodo = filho

        sim_mao_dealer_copy = list(sim_mao_dealer)
        sim_baralho_copy = list(sim_baralho)
        if len(sim_mao_dealer_copy) == 1 and sim_baralho_copy:
            sim_mao_dealer_copy.append(sim_baralho_copy.pop())
        estado_final_sim = EstadoJogo(list(sim_mao_jogador), sim_mao_dealer_copy, sim_baralho_copy, vez_jogador)
        resultado = executar_simulacao(estado_final_sim)
        nodo.retropropagar(resultado)
    return raiz