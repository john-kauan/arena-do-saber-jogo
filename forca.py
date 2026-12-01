# -*- coding: utf-8 -*-
"""Palavra Secreta: descubra a palavra letra por letra antes que o pavio acabe."""
import random
import unicodedata

from jogos.base import *  # noqa: F401,F403

PALAVRAS = [3, 4, 5]
PONTOS = [15, 20, 25]
MAX_ERROS = 6
TECLADO = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]


def normalizar(letra):
    """'Ã' -> 'A', 'Ç' -> 'C' (acentos não precisam ser digitados)."""
    return unicodedata.normalize("NFD", letra.upper())[0]


class JogoForca(CenaJogo):
    texto_ajuda = ("Leia a dica e descubra a palavra clicando nas letras (ou digitando). "
                   "Acentos aparecem sozinhos. Cada letra errada queima o pavio: 6 erros e BOOM!")

    def __init__(self, app, jogo, nivel):
        super().__init__(app, jogo, nivel)
        self.baralho = Baralho(jogo["dados"](nivel))
        self.total = PALAVRAS[nivel - 1]
        self.feitas = 0
        self.teclas = {}
        y = AREA.bottom - 3 * 56
        for i, linha in enumerate(TECLADO):
            x0 = AREA.centerx - (len(linha) * 54 - 6) // 2
            for j, letra in enumerate(linha):
                self.teclas[letra] = pygame.Rect(x0 + j * 54, y + i * 56, 48, 48)
        self.bt_letra = Botao((AREA.centerx - 150, AREA.bottom - 3 * 56 - 62, 300, 44),
                              "Revelar uma letra  (-5 pontos)", LARANJA, 19)
        self.nova_palavra()

    def pontos_base(self):
        return PONTOS[self.nivel - 1]

    def linhas_painel(self):
        return [("Palavras", f"{self.feitas} / {self.total}", AMARELO)]

    def nova_palavra(self):
        self.palavra, self.dica_txt = self.baralho.tirar()
        self.alvo = {normalizar(c) for c in self.palavra if c.isalpha()}
        self.chutes = set()
        self.erros_palavra = 0
        self.bt_letra.ativo = True

    def chutar(self, letra):
        if letra in self.chutes or self.modo != "jogo" or self.terminou:
            return
        self.chutes.add(letra)
        if letra in self.alvo:
            self.app.sons.tocar("clique")
            if self.alvo <= self.chutes:
                self.palavra_completa()
        else:
            self.erros_palavra += 1
            self.tremor = 0.15
            self.app.sons.tocar("erro_leve")
            if self.erros_palavra >= MAX_ERROS:
                self.palavra_perdida()

    def revelar(self):
        faltam = sorted(self.alvo - self.chutes)
        if faltam:
            self.gastar_dica()
            self.bt_letra.ativo = False
            self.chutar(random.choice(faltam))

    def palavra_completa(self):
        ganho, extra = self.acerto(self.pontos_base(), (AREA.centerx, AREA.y + 230))
        self.feitas += 1
        self.mostrar_feedback(True, f"Palavra descoberta!   +{ganho} pontos",
                              [(self.palavra, 36, VERDE, True)], [self.dica_txt], extra, self.proxima)

    def palavra_perdida(self):
        extra = self.erro((AREA.centerx, AREA.y + 70))
        self.mostrar_feedback(False, "BOOM! O pavio acabou.",
                              [("A palavra era:", 20, CINZA, False), (self.palavra, 36, BRANCO, True)],
                              [self.dica_txt], extra, self.proxima)

    def proxima(self):
        if self.vidas <= 0:
            self.finalizar(False)
        elif self.feitas >= self.total:
            self.finalizar(True)
        else:
            self.nova_palavra()

    def evento_jogo(self, e):
        if self.bt_letra.clicou(e):
            self.revelar()
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for letra, r in self.teclas.items():
                if r.collidepoint(e.pos):
                    self.chutar(letra)
                    return
        elif e.type == pygame.KEYDOWN and getattr(e, "unicode", ""):
            letra = normalizar(e.unicode)
            if "A" <= letra <= "Z":
                self.chutar(letra)

    def desenhar_area(self, tela):
        pygame.draw.rect(tela, PAINEL, AREA, border_radius=14)
        dx, dy = self.deslocamento()
        # bomba com pavio
        restante = (MAX_ERROS - self.erros_palavra) / MAX_ERROS
        desenhar_bomba(tela, AREA.x + 70 + dx, AREA.y + 85 + dy, 34, self.t, pavio=restante)
        texto(tela, f"Pavio: {MAX_ERROS - self.erros_palavra} de {MAX_ERROS}", 18,
              VERMELHO if restante <= 0.34 else BRANCO, True, topleft=(AREA.x + 125, AREA.y + 30))
        caixa = pygame.Rect(AREA.x + 125, AREA.y + 58, AREA.w - 145, 78)
        pygame.draw.rect(tela, PAINEL_CLARO, caixa, border_radius=10)
        texto_caixa(tela, "Dica: " + self.dica_txt, caixa.inflate(-20, -12), 21, AMARELO, True)
        # palavra
        n = len(self.palavra)
        larg = min(42, (AREA.w - 40) // n)
        x0 = AREA.centerx - larg * n // 2
        y = AREA.y + 200
        for i, c in enumerate(self.palavra):
            x = x0 + i * larg
            if c == " ":
                continue
            mostrar = (not c.isalpha()) or normalizar(c) in self.chutes
            pygame.draw.line(tela, BRANCO, (x + 4, y + 44), (x + larg - 4, y + 44), 3)
            if mostrar:
                texto(tela, c, min(36, larg), BRANCO, True, midbottom=(x + larg // 2, y + 42))
        # teclado
        self.bt_letra.desenhar(tela)
        mouse = pygame.mouse.get_pos()
        for letra, r in self.teclas.items():
            if letra in self.chutes:
                cor = VERDE if letra in self.alvo else (95, 60, 64)
            else:
                cor = clarear(PAINEL_CLARO, 30) if r.collidepoint(mouse) else PAINEL_CLARO
            pygame.draw.rect(tela, escurecer(cor, 40), r.move(0, 3), border_radius=8)
            pygame.draw.rect(tela, cor, r, border_radius=8)
            texto(tela, letra, 24, BRANCO if letra not in self.chutes or letra in self.alvo else CINZA, True,
                  center=r.center)
