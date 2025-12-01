
from baralho import Baralho
from estado import EstadoJogo
from mcts import executar_mcts
from utils import limpar_console, mao_para_string, valor_mao
from constants import VALORES_CARTAS

def jogo_principal():
    num_baralhos = 4
    baralho_jogo = Baralho(num_baralhos=num_baralhos)
    simulacoes_mcts = 1000

    while True:
        limpar_console()
        print("--- ♠️ ♥️ Bem-vindo ao Blackjack com MCTS ♣️ ♦️ ---")
        if len(baralho_jogo.cards) < (num_baralhos * 52 * 0.25):
            print("\n--- Baralho com poucas cartas. Embaralhando ---")
            baralho_jogo = Baralho(num_baralhos=num_baralhos)

        mao_jogador = [baralho_jogo.distribuir(), baralho_jogo.distribuir()]
        carta_aberta_dealer = baralho_jogo.distribuir()
        carta_oculta_dealer = baralho_jogo.distribuir()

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

            estado_atual = EstadoJogo(mao_jogador, [carta_aberta_dealer], baralho_simulacao, vez_jogador=True)
            print(f"\nCalculando {simulacoes_mcts} simulações de MCTS...")
            raiz_mcts = executar_mcts(estado_atual, iteracoes=simulacoes_mcts)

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
                    sinais_vit = filho.vitorias - filho.derrotas
                    taxa_vit_emp = ((filho.visitas + sinais_vit) / 2) / filho.visitas
                    print(f"  Ação: {acao}")
                    print(f"Vitória: {taxa_vit * 100:.2f}% | Empate: {taxa_emp * 100:.2f}% | Derrota: {taxa_der * 100:.2f}%")
                    print(f"    Vitória+Empate: {taxa_vit_emp * 100:.2f}%  (Simulações: {filho.visitas})")
                    print("------------------------")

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
                nova_carta = baralho_jogo.distribuir()
                if nova_carta in baralho_simulacao:
                    baralho_simulacao.remove(nova_carta)
                mao_jogador.append(nova_carta)

        valor_jogador = valor_mao(mao_jogador)
        print("\n--- Vez do Dealer ---")
        mao_dealer = [carta_aberta_dealer, carta_oculta_dealer]
        valor_dealer = valor_mao(mao_dealer)
        print(f"Dealer revela: {mao_para_string(mao_dealer)} (Valor: {valor_dealer})")

        if valor_jogador > 21:
            print(f"Você estourou. Dealer vence.")
        else:
            while valor_dealer < 17:
                print("Dealer pede carta...")
                carta = baralho_jogo.distribuir()
                if carta in baralho_simulacao:
                    baralho_simulacao.remove(carta)
                mao_dealer.append(carta)
                valor_dealer = valor_mao(mao_dealer)
                print(f"Dealer tem: {mao_para_string(mao_dealer)} (Valor: {valor_dealer})")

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