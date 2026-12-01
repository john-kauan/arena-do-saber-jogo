# -*- coding: utf-8 -*-
"""Jogo da Memória: encontre os pares (ex.: país ↔ capital)."""
import random

from jogos.base import *  # noqa: F401,F403

PARES = [6, 8, 10]
COLUNAS = [4, 4, 4]
PONTOS = [10, 15, 20]
COR_A = (60, 110, 200)
COR_B = (200, 110, 50)
COR_OCULTA = (62, 74, 118)
COR_ACHADA = (46, 140, 84)


def escolher_pares(itens, quantidade):
    """Escolhe pares sem textos repetidos (e sem valores repetidos, se informados)."""
    itens = list(itens)
    random.shuffle(itens)
    usados_a, usados_b, valores, escolhidos = set(), set(), set(), []
    for item in itens:
        a, b = item[0], item[1]
        valor = item[2] if len(item) > 2 else None
        if a in usados_a or b in usados_b or a in usados_b or b in usados_a:
            continue
        if valor is not None and valor in valores:
            continue
        usados_a.add(a)
        usados_b.add(b)
        if valor is not None:
            valores.add(valor)
        escolhidos.append((a, b))
        if len(escolhidos) == quantidade:
            break
    return escolhidos


class JogoMemoria(CenaJogo):
    usa_vidas = False
    texto_ajuda = ("Vire duas cartas por vez. As AZUIS combinam com as LARANJAS. Encontre todos os pares "
                   "com o menor número de erros para ganhar 3 estrelas!")

    def __init__(self, app, jogo, nivel):
        super().__init__(app, jogo, nivel)
        self.n_pares = PARES[nivel - 1]
        pares = escolher_pares(jogo["dados"](nivel), self.n_pares)
        self.n_pares = len(pares)
        self.cartas = []
        for i, (a, b) in enumerate(pares):
            self.cartas.append(dict(texto=a, par=i, lado=0, estado="oculta", giro=0.0))
            self.cartas.append(dict(texto=b, par=i, lado=1, estado="oculta", giro=0.0))
        random.shuffle(self.cartas)
        cols = COLUNAS[nivel - 1]
        linhas = (len(self.cartas) + cols - 1) // cols
        gap = 10
        w = (AREA.w - (cols - 1) * gap) // cols
        h = min(130, (AREA.h - (linhas - 1) * gap) // linhas)
        y0 = AREA.y + (AREA.h - (linhas * h + (linhas - 1) * gap)) // 2
        for k, c in enumerate(self.cartas):
            lin, col = divmod(k, cols)
            c["rect"] = pygame.Rect(AREA.x + col * (w + gap), y0 + lin * (h + gap), w, h)
        self.abertas = []
        self.espera = 0.0
        self.achados = 0
        self.fim = None

    def pontos_base(self):
        return PONTOS[self.nivel - 1]

    def linhas_painel(self):
        return [("Pares", f"{self.achados} / {self.n_pares}", AMARELO)]

    def estrelas(self):
        if self.erros <= self.n_pares // 2:
            return 3
        if self.erros <= self.n_pares:
            return 2
        return 1

    def evento_jogo(self, e):
        if e.type != pygame.MOUSEBUTTONDOWN or e.button != 1 or self.espera > 0 or self.fim is not None:
            return
        for c in self.cartas:
            if c["estado"] == "oculta" and c["rect"].collidepoint(e.pos):
                c["estado"] = "aberta"
                c["giro"] = 0.18
                self.abertas.append(c)
                self.app.sons.tocar("virar")
                if len(self.abertas) == 2:
                    self.conferir()
                return

    def conferir(self):
        a, b = self.abertas
        centro = ((a["rect"].centerx + b["rect"].centerx) // 2, (a["rect"].centery + b["rect"].centery) // 2)
        if a["par"] == b["par"]:
            a["estado"] = b["estado"] = "achada"
            self.abertas = []
            self.achados += 1
            self.acerto(self.pontos_base(), centro)
            if self.achados == self.n_pares:
                self.fim = 1.2
        else:
            self.erro(centro, explodir=False)
            self.espera = 1.1

    def atualizar(self, dt):
        super().atualizar(dt)
        for c in self.cartas:
            c["giro"] = max(0.0, c["giro"] - dt)
        if self.espera > 0:
            self.espera -= dt
            if self.espera <= 0:
                for c in self.abertas:
                    c["estado"] = "oculta"
                    c["giro"] = 0.18
                self.abertas = []
        if self.fim is not None:
            self.fim -= dt
            if self.fim <= 0:
                self.fim = None
                self.finalizar(True, self.estrelas())

    def desenhar_area(self, tela):
        mouse = pygame.mouse.get_pos()
        for c in self.cartas:
            r = c["rect"]
            if c["giro"] > 0:  # efeito de virar: a carta "afina" e volta
                escala = abs(c["giro"] / 0.18 - 0.5) * 2
                r = r.inflate(-int(r.w * (1 - escala)), 0)
            if c["estado"] == "oculta":
                cor = clarear(COR_OCULTA, 22) if c["rect"].collidepoint(mouse) else COR_OCULTA
                pygame.draw.rect(tela, escurecer(cor, 30), r.move(0, 4), border_radius=10)
                pygame.draw.rect(tela, cor, r, border_radius=10)
                pygame.draw.rect(tela, self.cor, r.inflate(-12, -12), 3, border_radius=8)
                if c["giro"] <= 0:
                    texto(tela, "?", 34, self.cor, True, center=r.center)
            else:
                cor = COR_ACHADA if c["estado"] == "achada" else (COR_A if c["lado"] == 0 else COR_B)
                pygame.draw.rect(tela, escurecer(cor, 50), r.move(0, 4), border_radius=10)
                pygame.draw.rect(tela, cor, r, border_radius=10)
                if c["giro"] <= 0:
                    texto_caixa(tela, c["texto"], r.inflate(-12, -12), 22, BRANCO, True)
