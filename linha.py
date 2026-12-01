# -*- coding: utf-8 -*-
"""Máquina do Tempo: clique nos fatos do mais antigo ao mais recente."""
import random

from jogos.base import *  # noqa: F401,F403

EVENTOS = [4, 5, 6]
DISTANCIA = [15, 6, 2]   # anos mínimos entre os fatos sorteados
RODADAS = 3
PONTOS = [15, 20, 25]


def sortear_eventos(todos, quantidade, distancia):
    for _ in range(500):
        candidatos = list(todos)
        random.shuffle(candidatos)
        escolhidos = []
        for ev in candidatos:
            if all(abs(ev[1] - outro[1]) >= distancia for outro in escolhidos):
                escolhidos.append(ev)
                if len(escolhidos) == quantidade:
                    return escolhidos
    raise ValueError("Não há fatos suficientes para sortear a rodada.")


class JogoLinha(CenaJogo):
    texto_ajuda = ("Clique nos fatos na ordem em que aconteceram: primeiro o MAIS ANTIGO. "
                   "Eles vão para a linha do tempo, à esquerda. Errar a ordem custa uma vida.")

    def __init__(self, app, jogo, nivel):
        super().__init__(app, jogo, nivel)
        self.todos = jogo["dados"](nivel)
        self.qtd = EVENTOS[nivel - 1]
        self.rodada = 0
        self.nova_rodada()

    def pontos_base(self):
        return PONTOS[self.nivel - 1]

    def linhas_painel(self):
        return [("Rodada", f"{self.rodada + 1} / {RODADAS}", AMARELO)]

    def nova_rodada(self):
        self.eventos = sortear_eventos(self.todos, self.qtd, DISTANCIA[self.nivel - 1])
        self.restantes = self.eventos[:]
        random.shuffle(self.restantes)
        self.colocados = []

    def _alt(self):
        return min(78, (AREA.h - 70 - (self.qtd - 1) * 8) // self.qtd)

    def rect_slot(self, i):
        h = self._alt()
        return pygame.Rect(AREA.x, AREA.y + 50 + i * (h + 8), 270, h)

    def rect_carta(self, i):
        h = self._alt()
        return pygame.Rect(AREA.x + 290, AREA.y + 50 + i * (h + 8), 270, h)

    def evento_jogo(self, e):
        if e.type != pygame.MOUSEBUTTONDOWN or e.button != 1:
            return
        for i, ev in enumerate(self.restantes):
            if self.rect_carta(i).collidepoint(e.pos):
                self.escolher(ev, self.rect_carta(i).center)
                return

    def escolher(self, ev, pos):
        correto = min(self.restantes, key=lambda x: x[1])
        if ev is correto:
            self.acerto(self.pontos_base(), pos)
            self.colocar(correto)
        else:
            extra = self.erro(pos, explodir=False)
            topo = [(f"Você escolheu: {ev[0]} ({ev[1]})", 20, CINZA, False),
                    (f"O mais antigo era: {correto[0]} ({correto[1]})", 23, BRANCO, True)]
            self.mostrar_feedback(False, "Fora de ordem!", topo,
                                  ["Sempre escolha, entre os fatos que sobraram, o que aconteceu primeiro. "
                                   "O fato correto foi colocado na linha para você."],
                                  extra, lambda: self.apos_erro(correto))

    def apos_erro(self, correto):
        if self.vidas <= 0:
            self.finalizar(False)
        else:
            self.colocar(correto)

    def colocar(self, ev):
        self.restantes.remove(ev)
        self.colocados.append(ev)
        if not self.restantes:
            ordem = [f"{ano} — {nome}" for nome, ano in self.colocados]
            ultima = self.rodada + 1 >= RODADAS
            acao = (lambda: self.finalizar(True)) if ultima else self.proxima_rodada
            self.mostrar_feedback(True, "Linha do tempo completa!", [], ordem, [], acao)

    def proxima_rodada(self):
        self.rodada += 1
        self.nova_rodada()

    def desenhar_area(self, tela):
        dx, dy = self.deslocamento()
        texto(tela, "LINHA DO TEMPO", 18, AMARELO, True, topleft=(AREA.x, AREA.y + 14))
        texto(tela, "FATOS (clique no mais antigo)", 18, AMARELO, True, topleft=(AREA.x + 290, AREA.y + 14))
        s0, s1 = self.rect_slot(0), self.rect_slot(self.qtd - 1)
        pygame.draw.line(tela, CINZA, (s0.x - 12, s0.centery), (s1.x - 12, s1.centery), 4)
        texto(tela, "antigo", 13, CINZA, midbottom=(s0.x - 2, s0.y - 2))
        texto(tela, "recente", 13, CINZA, midtop=(s1.x - 2, s1.bottom + 2))
        for i in range(self.qtd):
            r = self.rect_slot(i)
            pygame.draw.circle(tela, CINZA, (r.x - 12, r.centery), 6)
            if i < len(self.colocados):
                nome, ano = self.colocados[i]
                pygame.draw.rect(tela, VERDE, r, border_radius=10)
                texto(tela, str(ano), 22, AMARELO, True, midleft=(r.x + 10, r.centery))
                texto_caixa(tela, nome, (r.x + 72, r.y + 4, r.w - 80, r.h - 8), 17, BRANCO, True)
            else:
                pygame.draw.rect(tela, (40, 52, 88), r, border_radius=10)
                pygame.draw.rect(tela, CINZA_ESC, r, 2, border_radius=10)
                texto(tela, f"{i + 1}º", 22, CINZA_ESC, True, center=r.center)
        mouse = pygame.mouse.get_pos()
        for i, (nome, ano) in enumerate(self.restantes):
            r = self.rect_carta(i).move(dx, dy)
            cor = clarear(self.cor, 25) if r.collidepoint(mouse) and self.modo == "jogo" else self.cor
            pygame.draw.rect(tela, escurecer(cor, 50), r.move(0, 4), border_radius=10)
            pygame.draw.rect(tela, cor, r, border_radius=10)
            texto_caixa(tela, nome, r.inflate(-16, -8), 19, BRANCO, True)
