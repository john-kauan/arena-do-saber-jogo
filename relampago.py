# -*- coding: utf-8 -*-
"""Relâmpago: verdadeiro ou falso contra o relógio."""
import math

from jogos.base import *  # noqa: F401,F403

TEMPO = [100, 85, 75]
META = [8, 10, 12]
PONTOS = [10, 15, 20]


class JogoRelampago(CenaJogo):
    texto_ajuda = ("Leia a afirmação e responda VERDADEIRO ou FALSO. Atinja a meta de acertos antes do "
                   "tempo acabar! Teclas: V ou ← = verdadeiro, F ou → = falso.")

    def __init__(self, app, jogo, nivel):
        super().__init__(app, jogo, nivel)
        self.baralho = Baralho(jogo["dados"](nivel))
        self.tempo = self.tempo_total_jogo = TEMPO[nivel - 1]
        self.meta = META[nivel - 1]
        self.contagem = 3.0
        self.atual = self.baralho.tirar()
        self.flash = 0.0
        self.cor_flash = VERDE
        self.cartao = pygame.Rect(AREA.x + 20, AREA.y + 120, AREA.w - 40, 230)
        y = self.cartao.bottom + 40
        self.bt_v = Botao((AREA.x + 20, y, 250, 90), "VERDADEIRO", VERDE, 28)
        self.bt_f = Botao((AREA.right - 270, y, 250, 90), "FALSO", VERMELHO, 28)

    def pontos_base(self):
        return PONTOS[self.nivel - 1]

    def linhas_painel(self):
        return [("Meta", f"{self.acertos} / {self.meta} acertos", AMARELO)]

    def evento_jogo(self, e):
        if self.contagem > 0 or self.terminou:
            return
        if self.bt_v.clicou(e):
            self.responder_vf(True)
        elif self.bt_f.clicou(e):
            self.responder_vf(False)
        elif e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_v, pygame.K_LEFT):
                self.responder_vf(True)
            elif e.key in (pygame.K_f, pygame.K_RIGHT):
                self.responder_vf(False)

    def responder_vf(self, resposta):
        frase, valor, explicacao = self.atual
        centro = self.cartao.center
        if resposta == valor:
            self.acerto(self.pontos_base(), centro)
            self.flash, self.cor_flash = 0.35, VERDE
            if self.acertos >= self.meta:
                self.finalizar(True)
            else:
                self.atual = self.baralho.tirar()
        else:
            extra = self.erro(centro, explodir=False)
            self.flash, self.cor_flash = 0.35, VERMELHO
            topo = [(f"“{frase}”", 22, BRANCO, True),
                    (f"Essa afirmação é {'VERDADEIRA' if valor else 'FALSA'}.", 24,
                     VERDE if valor else VERMELHO, True)]
            self.mostrar_feedback(False, "Errou!", topo, [explicacao], extra + ["(o relógio fica parado aqui)"],
                                  self.apos_erro)

    def apos_erro(self):
        if self.vidas <= 0:
            self.finalizar(False)
        else:
            self.atual = self.baralho.tirar()

    def atualizar(self, dt):
        super().atualizar(dt)
        self.flash = max(0.0, self.flash - dt)
        if self.modo != "jogo" or self.terminou:
            return
        if self.contagem > 0:
            self.contagem -= dt
            return
        self.tempo -= dt
        if self.tempo <= 0:
            self.tempo = 0
            self.finalizar(False)

    def desenhar_area(self, tela):
        pygame.draw.rect(tela, PAINEL, AREA, border_radius=14)
        # relógio
        frac = max(0.0, self.tempo / self.tempo_total_jogo)
        barra = pygame.Rect(AREA.x + 20, AREA.y + 24, AREA.w - 130, 22)
        pygame.draw.rect(tela, CINZA_ESC, barra, border_radius=11)
        pygame.draw.rect(tela, misturar(VERMELHO, VERDE, frac), (barra.x, barra.y, int(barra.w * frac), barra.h),
                         border_radius=11)
        texto(tela, f"{math.ceil(self.tempo)} s", 26, BRANCO, True, midleft=(barra.right + 14, barra.centery))
        # progresso da meta
        for i in range(self.meta):
            x = AREA.x + 20 + i * ((AREA.w - 40) / self.meta)
            r = pygame.Rect(int(x) + 2, AREA.y + 62, int((AREA.w - 40) / self.meta) - 4, 14)
            pygame.draw.rect(tela, AMARELO if i < self.acertos else CINZA_ESC, r, border_radius=6)
        texto(tela, "Meta de acertos", 16, CINZA, midtop=(AREA.centerx, AREA.y + 82))
        # cartão
        dx, dy = self.deslocamento()
        cartao = self.cartao.move(dx, dy)
        cor = misturar(PAINEL_CLARO, self.cor_flash, self.flash / 0.35) if self.flash else PAINEL_CLARO
        pygame.draw.rect(tela, escurecer(cor, 40), cartao.move(0, 5), border_radius=16)
        pygame.draw.rect(tela, cor, cartao, border_radius=16)
        if self.contagem > 0:
            texto(tela, "Prepare-se!", 30, AMARELO, True, center=(cartao.centerx, cartao.centery - 40))
            texto(tela, str(math.ceil(self.contagem)), 80, BRANCO, True, center=(cartao.centerx, cartao.centery + 30))
        else:
            texto(tela, "Verdadeiro ou falso?", 18, AMARELO, True, midtop=(cartao.centerx, cartao.y + 14))
            texto_caixa(tela, self.atual[0], cartao.inflate(-50, -70).move(0, 12), 32, BRANCO, True)
        self.bt_v.ativo = self.bt_f.ativo = self.contagem <= 0
        self.bt_v.desenhar(tela)
        self.bt_f.desenhar(tela)
        texto(tela, "V  ou  ←", 16, CINZA, midtop=(self.bt_v.rect.centerx, self.bt_v.rect.bottom + 10))
        texto(tela, "F  ou  →", 16, CINZA, midtop=(self.bt_f.rect.centerx, self.bt_f.rect.bottom + 10))
