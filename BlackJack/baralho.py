import random
from constants import NAIPES

class Baralho:
    def __init__(self, num_baralhos=4):
        self.num_baralhos = num_baralhos
        self.cards = []
        for _ in range(num_baralhos):
            for naipe in NAIPES:
                for valor in range(1, 14):
                    self.cards.append((valor, naipe))
        self.embaralhar()

    def embaralhar(self):
        random.shuffle(self.cards)

    def distribuir(self):
        if not self.cards:
            self.__init__(num_baralhos=self.num_baralhos)
        return self.cards.pop()