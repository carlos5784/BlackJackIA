import os
from .constants import VALORES_CARTAS, NOMES_CARTAS

def limpar_console():
    comando = 'cls' if os.name == 'nt' else 'clear'
    os.system(comando)

def valor_mao(mao):
    valor = 0
    cont_ases = 0
    for carta in mao:
        v = carta[0] if isinstance(carta, tuple) else carta
        if v == 1:
            cont_ases += 1
            valor += 11
        else:
            valor += VALORES_CARTAS[v]
    while valor > 21 and cont_ases > 0:
        valor -= 10
        cont_ases -= 1
    return valor

def mao_para_string(mao):
    partes = []
    for carta in mao:
        v = carta[0] if isinstance(carta, tuple) else carta
        naipe = carta[1] if isinstance(carta, tuple) else ''
        partes.append(f"{NOMES_CARTAS[v]}{naipe}")
    return ", ".join(partes)