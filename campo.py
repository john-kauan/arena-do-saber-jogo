# -*- coding: utf-8 -*-
"""Campo Minado das Equações: atravesse o campo resolvendo equações."""
import math

from conteudo.equacoes import gerar_questao
from conteudo.niveis_campo import nivel_info
from jogos.base import *  # noqa: F401,F403


class JogoCampo(CenaJogo):
    texto_ajuda = ("Clique em um quadrado vizinho (borda amarela) para desarmar a bomba e avançar. "
                   "Chegue até a bandeira!")

    def __init__(self, app, jogo, nivel):
        super().__init__(app, jogo, nivel)
        self.cfg = nivel_info(nivel)
        self.n = self.cfg["tamanho"]
        self.estado = {(l, c): "oculta" for l in range(self.n) for c in range(self.n)}
        self.inicio, self.chegada = (self.n - 1, 0), (0, self.n - 1)
        self.estado[self.inicio] = "segura"
        self.pos = self.inicio
        self.alvo = None
        self.cel = AREA.w // self.n
        self.ox = AREA.x + (AREA.w - self.cel * self.n) // 2
        self.oy = AREA.y + (AREA.h - self.cel * self.n) // 2

    def pontos_base(self):
        return self.cfg["pontos"]

    def linhas_painel(self):
        if self.cfg["tempo"]:
            return [("Cronômetro", f"{self.cfg['tempo']} s/bomba", VERMELHO)]
        return []

    def rect_celula(self, l, c):
        return pygame.Rect(self.ox + c * self.cel, self.oy + l * self.cel, self.cel, self.cel)

    def vizinhos(self, pos):
        l, c = pos
        for dl, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nl, nc = l + dl, c + dc
            if 0 <= nl < self.n and 0 <= nc < self.n:
                yield (nl, nc)

    def evento_jogo(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for v in self.vizinhos(self.pos):
                if self.rect_celula(*v).collidepoint(e.pos):
                    if self.estado[v] == "segura":
                        self.pos = v
                    else:
                        self.alvo = v
                        self.abrir_pergunta(gerar_questao(self.nivel), self.cfg["tempo"], "Desarme a bomba!")
                    return

    def resultado_pergunta(self, certo, indice):
        centro = self.rect_celula(*self.alvo).center
        if certo:
            ganho, extra = self.acerto(self.cfg["pontos"], centro)
            self.estado[self.alvo] = "segura"
            self.pos = self.alvo
            return f"Bomba desarmada!   +{ganho} pontos", extra
        extra = self.erro(centro)
        self.estado[self.alvo] = "cratera"
        return ("O tempo acabou!  BOOM!" if indice < 0 else "BOOM!"), extra

    def apos_pergunta(self):
        if self.vidas <= 0:
            self.finalizar(False)
        elif self.pos == self.chegada:
            self.finalizar(True)

    def desenhar_area(self, tela):
        dx, dy = self.deslocamento()
        mouse = pygame.mouse.get_pos()
        selecionaveis = set(self.vizinhos(self.pos)) if self.modo == "jogo" else set()
        pulso = (math.sin(self.t * 6) + 1) / 2
        for (l, c), estado in self.estado.items():
            r = self.rect_celula(l, c).move(dx, dy)
            interno = r.inflate(-6, -6)
            cor = {"segura": VERDE, "cratera": CRATERA}.get(estado, TERRA)
            if (l, c) in selecionaveis and r.collidepoint(mouse):
                cor = clarear(cor, 30)
            pygame.draw.rect(tela, escurecer(cor, 40), interno.move(0, 4), border_radius=8)
            pygame.draw.rect(tela, cor, interno, border_radius=8)
            if estado == "oculta":
                texto(tela, "?", max(16, self.cel // 3), TERRA_ESC, True, center=interno.center)
            elif estado == "cratera":
                pygame.draw.circle(tela, (40, 38, 36), interno.center, self.cel // 4)
                texto(tela, "?", max(14, self.cel // 4), (110, 105, 100), True, center=interno.center)
            if (l, c) in selecionaveis:
                pygame.draw.rect(tela, misturar(AMARELO, BRANCO, pulso), interno, 4, border_radius=8)
            if (l, c) == self.inicio:
                texto(tela, "INÍCIO", max(12, self.cel // 7), BRANCO, True,
                      midbottom=(interno.centerx, interno.bottom - 4))
        rc = self.rect_celula(*self.chegada).move(dx, dy)
        desenhar_bandeira(tela, rc.centerx - self.cel // 6, rc.bottom - 12, int(self.cel * 0.6))
        rj = self.rect_celula(*self.pos).move(dx, dy)
        desenhar_jogador(tela, rj.centerx, rj.centery - 4 + int(3 * math.sin(self.t * 4)), max(12, self.cel // 4))
