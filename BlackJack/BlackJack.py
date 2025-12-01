import random
import math
import os

# Valores e nomes das cartas. 1 para Ás (padrão de valor tratado em codigo).
VALORES_CARTAS = {
    1: 11,  # Ás inicialmente como 11 (ajustado depois se necessário)
    2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 7, 8: 8, 9: 9,
    10: 10, 11: 10, 12: 10, 13: 10  # 10, J, Q, K têm valor 10
}
NOMES_CARTAS = {
    1: 'A', 2: '2', 3: '3', 4: '4', 5: '5', 6: '6', 7: '7',
    8: '8', 9: '9', 10: '10', 11: 'J', 12: 'Q', 13: 'K'
}
NAIPES = ['♠', '♥', '♦', '♣']


def limpar_console():
    """
    Limpa o console.
    """
    comando = 'cls' if os.name == 'nt' else 'clear'
    os.system(comando)


class Baralho:
    """
    Representa um conjunto de baralhos combinados.
    Cada carta é representada como tupla (valor:int, naipe:str).
    O baralho é inicializado embaralhado.
    """
    def __init__(self, num_baralhos=4):
        # Cria todas as cartas para a quantidade de baralhos indicada.
        self.num_baralhos = num_baralhos
        self.cards = []
        for _ in range(num_baralhos):
            for naipe in NAIPES:
                for valor in range(1, 14):
                    self.cards.append((valor, naipe))
        self.embaralhar()

    def embaralhar(self):
        """Embaralha as cartas de forma aleatória."""
        random.shuffle(self.cards)

    def distribuir(self):
        """
        Remove e retorna a última carta do baralho.
        Se o baralho acabar, reinicializa com o número padrão de baralhos.
        """
        if not self.cards:
            # Recria o baralho automaticamente se vazio.
            self.__init__(num_baralhos=self.num_baralhos)
        return self.cards.pop()


def valor_mao(mao):
    """
    Calcula o valor total de uma mão.
    Retorna inteiro com o melhor valor <= 21 quando possível.
    """
    valor = 0
    cont_ases = 0
    for valor_carta, _naipe in mao:  # assume sempre (valor, naipe)
        if valor_carta == 1:
            cont_ases += 1
            valor += 11
        else:
            valor += VALORES_CARTAS[valor_carta]
    while valor > 21 and cont_ases > 0:
        valor -= 10
        cont_ases -= 1
    return valor


def mao_para_string(mao):
    """
    Converte uma mão em string legível.
    """
    partes = []
    for valor_carta, naipe in mao:  # assume sempre (valor, naipe)
        partes.append(f"{NOMES_CARTAS[valor_carta]}{naipe}")
    return ", ".join(partes)


class EstadoJogo:
    """
    Estado do jogo usado pelo MCTS.
    Atributos:
    - mao_jogador: lista de cartas da mão do jogador.
    - mao_dealer: lista com as cartas do dealer que o MCTS conhece.
    - baralho: lista das cartas restantes disponíveis para sorteio.
    - vez_jogador: booleano indicando se é a vez do jogador.
    """
    def __init__(self, mao_jogador, mao_dealer, baralho, vez_jogador=True):
        self.mao_jogador = mao_jogador
        self.mao_dealer = mao_dealer
        self.baralho = baralho
        self.vez_jogador = vez_jogador

    def acoes_possiveis(self):
        """
        Retorna lista de ações possíveis a partir deste estado do ponto de vista do jogador.
        - Se não for a vez do jogador ou jogador já estourou, retorna [].
        - Se o jogador tiver 21, só 'parar' é válido.
        - Retorna ['pedir', 'parar'] caso contrário.
        """
        if not self.vez_jogador:
            return []

        valor = valor_mao(self.mao_jogador)
        if valor > 21:
            return []
        if valor == 21:
            return ['parar']
        return ['pedir', 'parar']

    def estado_terminal(self):
        """
        Indica se o jogo já está em estado terminal do ponto de vista do MCTS:
        - Quando não é a vez do jogador (dealer irá jogar/resolver) ou jogador estourou.
        """
        return not self.vez_jogador or valor_mao(self.mao_jogador) > 21

    def mover(self, acao):
        """
        Aplica a ação ('pedir' ou 'parar') e retorna um NOVO EstadoJogo.
        - Para 'pedir': remove a última carta do baralho e adiciona à mão do jogador;
                       atualiza vez_jogador para False se o jogador estourar.
        - Para 'parar': passa a vez para o dealer (vez_jogador=False).
        Observação: o método não modifica listas externas (copia baralho e mão).
        """
        if acao not in self.acoes_possiveis():
            raise ValueError(f"Ação ilegal: {acao}")

        novo_baralho = list(self.baralho)  # cópia rasa da lista de cartas (tuplas imutáveis)
        nova_mao_jogador = list(self.mao_jogador)

        if acao == 'pedir':
            # Se houver cartas, pega a última (pop). Caso contrário, não altera (situação rara).
            if novo_baralho:
                nova_carta = novo_baralho.pop()
                nova_mao_jogador.append(nova_carta)
            vez_jogador = valor_mao(nova_mao_jogador) <= 21
            return EstadoJogo(nova_mao_jogador, self.mao_dealer, novo_baralho, vez_jogador)

        # acao == 'parar'
        return EstadoJogo(nova_mao_jogador, self.mao_dealer, novo_baralho, vez_jogador=False)

    def obter_resultado(self):
        """
        Resolve o resultado final a partir deste estado assumindo que o jogador já terminou.
        Simula a rodada do dealer (dealer pede até ter valor >= 17).
        Retorna:
         - 1 se jogador vence
         - 0 se empate (push)
         - -1 se dealer vence
        Observações:
         - Se jogador já estourou, retorna -1 imediatamente.
         - Não altera o estado original porque usa cópias locais.
        """
        valor_jogador = valor_mao(self.mao_jogador)
        if valor_jogador > 21:
            return -1  # jogador estourou

        sim_baralho = list(self.baralho)
        sim_mao_dealer = list(self.mao_dealer)

        valor_dealer = valor_mao(sim_mao_dealer)
        # Regras padrão: dealer pede até ter pelo menos 17 (tratamento de soft/hard implementado em valor_mao)
        while valor_dealer < 17:
            if not sim_baralho:
                break  # sem cartas para pegar
            sim_mao_dealer.append(sim_baralho.pop())
            valor_dealer = valor_mao(sim_mao_dealer)

        # Determina vencedor com base nos valores finais
        if valor_dealer > 21:
            return 1
        if valor_jogador > valor_dealer:
            return 1
        if valor_jogador < valor_dealer:
            return -1
        return 0


class NoMCTS:
    """
    Nó na árvore do MCTS.
    Armazena:
     - estado: EstadoJogo correspondente a este nó.
     - pai: referência ao nó pai (None para raiz).
     - acao: ação que levou a este nó a partir do pai.
     - filhos: lista de nós-filho.
     - vitorias/empates/derrotas: contadores para análise de resultado.
     - visitas: número de vezes que o nó foi visitado nas simulações.
     - acoes_nao_tentadas: lista de ações ainda não expandidas neste nó.
    """
    def __init__(self, estado, pai=None, acao=None):
        self.estado = estado
        self.pai = pai
        self.acao = acao
        self.filhos = []
        self.vitorias = 0
        self.empates = 0
        self.derrotas = 0
        self.visitas = 0
        # Copia das ações possíveis no estado atual; usada para expansão
        self.acoes_nao_tentadas = self.estado.acoes_possiveis()

    def selecionar_filho_ucb(self):
        """
        Seleciona o melhor filho segundo UCB1 adaptado:
         - Calcula uma taxa balanceando exploração e exploração da média de resultados.
         - Valor esperado do filho é aproximado por (vitorias - derrotas) / visitas -> intervalo [-1,1].
         - Normaliza esse valor para [0,1] para combinar com termo de exploração.
        Estratégia:
         - Se encontrar um filho com visitas==0, retorna imediatamente esse filho (exploração).
         - Caso contrário escolhe o filho com maior score = taxa_ucb + termo_exploracao.
        """
        C = math.sqrt(2)
        melhor_filho = None
        melhor_score = -float('inf')

        for filho in self.filhos:
            if filho.visitas == 0:
                # Filho não visitado tem prioridade imediata para garantir exploração
                return filho

            # taxa_vitorias no intervalo [-1,1]: vitórias - derrotas normalizado por visitas
            taxa_vitorias = (filho.vitorias - filho.derrotas) / filho.visitas
            # mapeia para [0,1] para compatibilizar com termo de exploração
            taxa_ucb = (taxa_vitorias + 1) / 2

            # termo de exploração clássico UCB1
            termo_exploracao = C * math.sqrt(math.log(self.visitas) / filho.visitas)
            score = taxa_ucb + termo_exploracao

            if score > melhor_score:
                melhor_score = score
                melhor_filho = filho

        return melhor_filho

    def expandir(self):
        """
        Expande o nó aplicando uma ação não testada:
        - Remove uma ação de acoes_nao_tentadas.
        - Cria novo EstadoJogo usando estado.mover(acao) e cria um novo NoMCTS filho.
        - Adiciona o filho à lista de filhos e retorna o novo filho.
        """
        acao = self.acoes_nao_tentadas.pop()
        novo_estado = self.estado.mover(acao)
        filho = NoMCTS(novo_estado, pai=self, acao=acao)
        self.filhos.append(filho)
        return filho

    def retropropagar(self, resultado):
        """
        Atualiza estatísticas ao mostrar o resultado.
        - resultado: 1 (vitória do jogador), 0 (empate), -1 (derrota do jogador).
        - Para cada nó no caminho até a raiz, incrementa visitas e o contador apropriado.
        """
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
    """
    Faz uma simulação rápida a partir do estado fornecido.
    Política usada para o jogador no rollout:
     - Se valor < 17 -> 'pedir'
     - Se valor >= 17 -> 'parar'
    Essa política é simples e serve apenas para estimar resultado final rapidamente.
    Depois da política de jogador terminar, chama estado.obter_resultado() para
    simular a rodada do dealer e obter o resultado final.
    """
    sim_estado = estado

    # Executa ações do jogador até que não seja mais a vez do jogador
    while sim_estado.vez_jogador:
        val = valor_mao(sim_estado.mao_jogador)
        if val > 21:
            break  # jogador estourou, simulação termina aqui
        acao = 'parar' if val >= 17 else 'pedir'
        sim_estado = sim_estado.mover(acao)

    # obter_resultado resolve a vez do dealer e retorna 1/0/-1
    return sim_estado.obter_resultado()


def executar_mcts(estado_raiz, iteracoes=1000):
    """
    Executa o algoritmo MCTS a partir de um estado raiz.
    Fluxo por iteração:
     1) Gera uma permutação do baralho (`sim_baralho`) para garantir consistência
        entre seleção/expansão e simulação (cada simulação usa sua própria ordem).
     2) Seleção: desce pela árvore escolhendo filhos por UCB até um nó com ações não tentadas.
     3) Expansão: cria um novo filho aplicando uma ação não tentada.
     4) Simulação (rollout): completa o jogo a partir do estado expandido usando política rápida.
     5) Retropropagação: atualiza estatísticas (v/ e/d e visitas) no caminho até a raiz.
    Retorna a raiz do tree (NoMCTS) com as estatísticas acumuladas.
    """
    raiz = NoMCTS(estado_raiz)

    for _ in range(iteracoes):
        nodo = raiz

        # Cada simulação usa uma cópia embaralhada do baralho visível ao jogador para introduzir
        # aleatoriedade nas cartas futuras enquanto mantém consistência interna da simulação.
        sim_baralho = list(estado_raiz.baralho)
        random.shuffle(sim_baralho)

        # Mantém cópias das mãos e da vez para simular a descida na árvore aplicando ações
        sim_mao_jogador = list(raiz.estado.mao_jogador)
        sim_mao_dealer = list(raiz.estado.mao_dealer)
        vez_jogador = raiz.estado.vez_jogador

        # 1) SELEÇÃO: desce até encontrar nó com ações não tentadas ou folha
        while nodo.acoes_nao_tentadas == [] and nodo.filhos != []:
            filho = nodo.selecionar_filho_ucb()

            # Aplica a ação do filho no estado simulado, consumindo cartas de sim_baralho quando necessário.
            ac = filho.acao
            if ac == 'pedir':
                # Se houver cartas na simulação, usa uma carta (pop)
                if sim_baralho:
                    sim_mao_jogador.append(sim_baralho.pop())
                # Atualiza se ainda é a vez do jogador (se estourou vira False)
                vez_jogador = valor_mao(sim_mao_jogador) <= 21
            else:  # 'parar'
                vez_jogador = False

            nodo = filho  # desce para o filho escolhido

        # 2) EXPANSÃO: se o nó atual tem ações não testadas, expande uma delas
        if nodo.acoes_nao_tentadas != []:
            acao = nodo.acoes_nao_tentadas.pop()
            # Ao expandir, aplica a mesma lógica de consumo de cartas na simulação para manter coerência
            if acao == 'pedir':
                if sim_baralho:
                    sim_mao_jogador.append(sim_baralho.pop())
                vez_jogador = valor_mao(sim_mao_jogador) <= 21
            else:
                vez_jogador = False

            novo_estado = EstadoJogo(list(sim_mao_jogador), list(sim_mao_dealer), list(sim_baralho), vez_jogador)
            filho = NoMCTS(novo_estado, pai=nodo, acao=acao)
            nodo.filhos.append(filho)
            nodo = filho  # novo nó será a raiz da simulação (rollout)

        # 3) SIMULAÇÃO: prepara estado final para rollout
        # O dealer geralmente tem uma carta oculta não conhecida pela árvore; se houver apenas
        # uma carta conhecida do dealer, adicionamos uma carta aleatória do sim_baralho para a simulação.
        sim_mao_dealer_copy = list(sim_mao_dealer)
        sim_baralho_copy = list(sim_baralho)
        if len(sim_mao_dealer_copy) == 1 and sim_baralho_copy:
            # Revele uma carta oculta fictícia para o dealer na simulação
            sim_mao_dealer_copy.append(sim_baralho_copy.pop())

        estado_final_sim = EstadoJogo(
            list(sim_mao_jogador),
            sim_mao_dealer_copy,
            sim_baralho_copy,
            vez_jogador
        )

        # Executa rollout com política simples e obtém resultado (1,0,-1)
        resultado = executar_simulacao(estado_final_sim)

        # 4) RETROPROPAGAÇÃO: atualiza estatísticas do nó até a raiz
        nodo.retropropagar(resultado)

    return raiz


def jogo_principal():
    """
    Loop interativo do jogo.
    - Cria baralho(s), distribui cartas iniciais e, a cada decisão do jogador,
      calcula recomendações do MCTS com um número configurável de simulações.
    - Mantém uma estrutura `baralho_simulacao` que representa o conhecimento do MCTS
      (inclui a carta oculta do dealer para as simulações do MCTS).
    """
    num_baralhos = 4
    baralho_jogo = Baralho(num_baralhos=num_baralhos)
    simulacoes_mcts = 1000  # número de simulações por decisão do MCTS

    while True:
        limpar_console()
        print("--- ♠️ ♥️ Bem-vindo ao Blackjack com MCTS ♣️ ♦️ ---")
        print("O MCTS analisa as chances de 'Pedir' (Hit) vs. 'Parar' (Stand).")
        print("Resultados do MCTS são mostrados como porcentagens de Vitória/Empate/Derrota.\n")

        # Reembaralha se poucas cartas restarem para manter jogo consistente
        if len(baralho_jogo.cards) < (num_baralhos * 52 * 0.25):
            print("\n--- Baralho com poucas cartas. Embaralhando ---")
            baralho_jogo = Baralho(num_baralhos=num_baralhos)

        # Distribui duas cartas ao jogador e duas ao dealer (uma aberta, outra oculta)
        mao_jogador = [baralho_jogo.distribuir(), baralho_jogo.distribuir()]
        carta_aberta_dealer = baralho_jogo.distribuir()
        carta_oculta_dealer = baralho_jogo.distribuir()

        # MCTS não conhece a carta oculta; para simulações juntamos a carta oculta ao baralho
        # de simulação para que essas simulações possam revelar cartas consistentes.
        baralho_simulacao = list(baralho_jogo.cards)
        baralho_simulacao.append(carta_oculta_dealer)

        vez_jogador = True

        while vez_jogador:
            valor_jogador = valor_mao(mao_jogador)
            print("\n" + "=" * 30)
            print(f"Dealer mostra: [{mao_para_string([carta_aberta_dealer])}] "
                  f"(Valor: {VALORES_CARTAS[carta_aberta_dealer[0]]})")
            print("\n" + "-" * 30)
            print(f"Sua mão:       {mao_para_string(mao_jogador)} (Valor: {valor_jogador})")
            print("\n" + "=" * 30)

            if valor_jogador == 21:
                print("Blackjack!")
                vez_jogador = False
                break
            if valor_jogador > 21:
                print("Estourou!")
                vez_jogador = False
                break

            # Cria estado para o MCTS a partir da perspectiva do jogador (dealer aparece com 1 carta)
            estado_atual = EstadoJogo(
                mao_jogador,
                [carta_aberta_dealer],  # MCTS só vê a carta aberta do dealer
                baralho_simulacao,
                vez_jogador=True
            )

            print(f"\nCalculando {simulacoes_mcts} simulações de MCTS...")
            raiz_mcts = executar_mcts(estado_atual, iteracoes=simulacoes_mcts)

            # Exibe estatísticas por ação com porcentagens de vitória/empate/derrota
            print("--- 📊 Análise MCTS ---")
            if not raiz_mcts.filhos:
                print("Nenhuma ação possível.")
            else:
                for filho in raiz_mcts.filhos:
                    acao = filho.acao.upper()
                    if filho.visitas == 0:
                        print(f"  {acao}: 0.00% (0 simulações)")
                        continue

                    taxa_vit = filho.vitorias / filho.visitas
                    taxa_emp = filho.empates / filho.visitas
                    taxa_der = filho.derrotas / filho.visitas

                    # Heurística de recomendação: combina vitórias e empates contra derrotas
                    sinais_vit = filho.vitorias - filho.derrotas
                    taxa_vit_emp = ((filho.visitas + sinais_vit) / 2) / filho.visitas

                    print(f"  Ação: {acao}")
                    print(f"Vitória: {taxa_vit * 100:.2f}% | Empate: {taxa_emp * 100:.2f}% | Derrota: {taxa_der * 100:.2f}%")
                    print(f"    Vitória+Empate: {taxa_vit_emp * 100:.2f}%  (Simulações: {filho.visitas})")
                    print("------------------------")

            # Seleciona recomendação: máximo da heurística Vitória+Empate usada acima
            melhor = max(
                raiz_mcts.filhos,
                key=lambda c: ((c.vitorias - c.derrotas) + c.visitas) / (2 * c.visitas) if c.visitas > 0 else -1
            )
            print(f"Recomendação MCTS: {melhor.acao.upper()}")

            escolha = ""
            while escolha not in ['p', 's', 'pedir', 'parar']:
                escolha = input("O que você faz? (P)edir ou (S)parar: ").lower().strip()

            if escolha.startswith('s'):
                vez_jogador = False
            else:
                # Quando jogador pede, retiramos carta do baralho real e sincronizamos a simulação
                nova_carta = baralho_jogo.distribuir()
                # Se a nova carta estava presente no baralho de simulação, removemos para manter coerência
                if nova_carta in baralho_simulacao:
                    baralho_simulacao.remove(nova_carta)
                mao_jogador.append(nova_carta)

        # Vez do Dealer: revela carta oculta e joga seguindo as regras (pede até >=17)
        valor_jogador = valor_mao(mao_jogador)

        print("\n--- Vez do Dealer ---")
        mao_dealer = [carta_aberta_dealer, carta_oculta_dealer]
        valor_dealer = valor_mao(mao_dealer)
        print(f"Dealer revela: {mao_para_string(mao_dealer)} (Valor: {valor_dealer})")

        if valor_jogador > 21:
            print(f"Você estourou. Dealer vence.")
        else:
            # Dealer pede até atingir >= 17
            while valor_dealer < 17:
                print("Dealer pede carta...")
                carta = baralho_jogo.distribuir()
                if carta in baralho_simulacao:
                    baralho_simulacao.remove(carta)
                mao_dealer.append(carta)
                valor_dealer = valor_mao(mao_dealer)
                print(f"Dealer tem: {mao_para_string(mao_dealer)} (Valor: {valor_dealer})")

            # Resultado final
            print("\n--- Resultado da Rodada ---")
            print(f"Sua mão: {valor_jogador}")
            print(f"Mão do Dealer: {valor_dealer}")

            if valor_dealer > 21:
                print("Dealer estourou. Você vence!")
            elif valor_jogador > valor_dealer:
                print("Você vence!")
            elif valor_dealer > valor_jogador:
                print("Dealer vence.")
            else:
                print("Empate (Push).")

        print("=" * 30)
        # Pergunta ao jogador se deseja continuar
        while True:
            jogar_novamente = input("Jogar outra rodada? (s/n): ").lower().strip()
            if jogar_novamente in ('s', 'n'):
                break
            print("Escolha inválida. Digite 's' para sim ou 'n' para não.")

        if jogar_novamente != 's':
            limpar_console()
            print("Obrigado por jogar!")
            break


if __name__ == "__main__":
    jogo_principal()