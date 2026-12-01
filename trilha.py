# -*- coding: utf-8 -*-
"""
Trilha de perguntas (múltipla escolha) com 4 temas visuais:
  montanha (Escalada das Palavras), historia (Detetive da História),
  mundo (Volta ao Mundo) e foguete (Missão Foguete).
Cada resposta certa avança uma etapa; errar custa uma vida.
"""
import math
import random

from jogos.base import *  # noqa: F401,F403

PASSOS = [8, 9, 10]
PONTOS = [15, 20, 25]

CIDADES = [
    ["São Paulo", "Buenos Aires", "Lima", "Cidade do México", "Nova York", "Londres", "Paris",
     "Cairo", "Dubai"],
    ["Lisboa", "Madri", "Roma", "Berlim", "Moscou", "Istambul", "Nova Délhi", "Pequim", "Seul", "Tóquio"],
    ["Rio de Janeiro", "Luanda", "Cidade do Cabo", "Nairóbi", "Cairo", "Mumbai", "Singapura", "Sydney",
     "Wellington", "Antártida", "Ushuaia"],
]

TEMAS = {
    "montanha": dict(titulo="Suba mais um degrau!", ajuda="Cada resposta certa sobe um degrau da montanha. "
                     "Chegue ao pico! Errar custa uma vida."),
    "historia": dict(titulo="Nova pista!", ajuda="Cada resposta certa revela a próxima pista do mapa. "
                     "Chegue ao tesouro! Errar custa uma vida."),
    "mundo": dict(titulo="Próximo destino!", ajuda="Cada resposta certa leva o avião à próxima cidade. "
                  "Complete a volta ao mundo! Errar custa uma vida."),
    "foguete": dict(titulo="Abasteça o foguete!", ajuda="Cada resposta certa leva o foguete mais alto. "
                    "Chegue à Lua! Errar custa uma vida."),
}


class JogoTrilha(CenaJogo):
    def __init__(self, app, jogo, nivel):
        super().__init__(app, jogo, nivel)
        self.tema = jogo["tema"]
        self.texto_ajuda = TEMAS[self.tema]["ajuda"]
        self.n_passos = PASSOS[nivel - 1]
        self.baralho = Baralho(jogo["dados"](nivel))
        self.posicao = 0
        self.visual = 0.0
        self.espera = 0.9
        self.final = None
        self.nos = self._calcular_nos()
        rnd = random.Random(7)
        self.estrelas_ceu = [(rnd.randint(AREA.x, AREA.right), rnd.randint(AREA.y, AREA.bottom),
                              rnd.randint(1, 2)) for _ in range(70)]

    def pontos_base(self):
        return PONTOS[self.nivel - 1]

    def linhas_painel(self):
        return [("Etapa", f"{self.posicao} / {self.n_passos}", AMARELO)]

    # ----- caminho -----
    def _calcular_nos(self):
        n = self.n_passos
        nos = []
        for i in range(n + 1):
            t = i / n
            if self.tema == "montanha":
                y = AREA.bottom - 55 - t * (AREA.h - 130)
                x = AREA.centerx + math.sin(i * 1.4) * (200 * (1 - t) + 20)
            elif self.tema == "foguete":
                y = AREA.bottom - 70 - t * (AREA.h - 150)
                x = AREA.centerx + math.sin(i * 1.1) * 150 * (1 - t * 0.6)
            elif self.tema == "mundo":
                x = AREA.x + 55 + t * (AREA.w - 110)
                y = AREA.centery + math.sin(t * math.pi * 2.2) * 165
            else:  # historia: caminho em serpentina
                linhas = 3
                por_linha = math.ceil((n + 1) / linhas)
                linha, col = divmod(i, por_linha)
                if linha % 2 == 1:
                    col = por_linha - 1 - col
                x = AREA.x + 60 + col * (AREA.w - 120) / max(1, por_linha - 1)
                y = AREA.bottom - 90 - linha * (AREA.h - 180) / (linhas - 1)
            nos.append((int(x), int(y)))
        return nos

    def ponto_visual(self):
        i = int(self.visual)
        f = self.visual - i
        if i >= len(self.nos) - 1:
            return self.nos[-1]
        (x1, y1), (x2, y2) = self.nos[i], self.nos[i + 1]
        return int(x1 + (x2 - x1) * f), int(y1 + (y2 - y1) * f)

    # ----- regras -----
    def atualizar(self, dt):
        super().atualizar(dt)
        if self.visual < self.posicao:
            self.visual = min(self.posicao, self.visual + dt * 1.6)
        elif self.final is not None:
            self.final -= dt
            if self.final <= 0:
                self.final = None
                self.finalizar(True)
        elif self.modo == "jogo" and not self.terminou:
            self.espera -= dt
            if self.espera <= 0:
                self.abrir_pergunta(questao_texto(self.baralho.tirar()), titulo=TEMAS[self.tema]["titulo"])

    def resultado_pergunta(self, certo, indice):
        pos = self.nos[self.posicao]
        if certo:
            ganho, extra = self.acerto(self.pontos_base(), pos)
            self.posicao += 1
            return f"Correto!   +{ganho} pontos", extra
        extra = self.erro(pos, explodir=False)
        return "Não foi dessa vez...", extra

    def apos_pergunta(self):
        if self.vidas <= 0:
            self.finalizar(False)
        elif self.posicao >= self.n_passos:
            self.espera = 99
            self.final = 1.4
        else:
            self.espera = 0.9

    def evento_jogo(self, e):
        if enter_pressionado(e) and self.modo == "jogo" and self.visual >= self.posicao:
            self.espera = 0

    # ----- desenho -----
    def desenhar_area(self, tela):
        tela.set_clip(AREA)
        getattr(self, "_fundo_" + self.tema)(tela)
        tela.set_clip(None)
        pygame.draw.rect(tela, PAINEL_CLARO, AREA, 3, border_radius=12)
        # caminho
        for i in range(len(self.nos) - 1):
            cor = VERDE if i < self.posicao else (210, 210, 220)
            self._tracejado(tela, self.nos[i], self.nos[i + 1], cor)
        for i, (x, y) in enumerate(self.nos):
            if i == len(self.nos) - 1:
                continue
            cor = VERDE if i < self.posicao else (AMARELO if i == self.posicao else CINZA_ESC)
            pygame.draw.circle(tela, escurecer(cor, 50), (x, y + 3), 13)
            pygame.draw.circle(tela, cor, (x, y), 13)
            texto(tela, str(i + 1) if i > 0 else "", 14, BRANCO, True, center=(x, y))
            if self.tema == "mundo":
                nome = CIDADES[self.nivel - 1][i % len(CIDADES[self.nivel - 1])]
                texto(tela, nome, 14, BRANCO, True, midtop=(x, y + 16))
        self._chegada(tela, *self.nos[-1])
        self._avatar(tela, *self.ponto_visual())

    def _tracejado(self, tela, a, b, cor):
        dist = math.hypot(b[0] - a[0], b[1] - a[1])
        passos = max(1, int(dist // 14))
        for k in range(0, passos, 2):
            p1 = (a[0] + (b[0] - a[0]) * k / passos, a[1] + (b[1] - a[1]) * k / passos)
            p2 = (a[0] + (b[0] - a[0]) * (k + 1) / passos, a[1] + (b[1] - a[1]) * (k + 1) / passos)
            pygame.draw.line(tela, cor, p1, p2, 4)

    def _fundo_montanha(self, tela):
        for i in range(0, AREA.h, 8):
            pygame.draw.rect(tela, misturar((120, 180, 235), (230, 240, 250), i / AREA.h),
                             (AREA.x, AREA.y + i, AREA.w, 8))
        pygame.draw.polygon(tela, (110, 120, 135), [(AREA.x - 20, AREA.bottom), (AREA.centerx, AREA.y + 40),
                                                    (AREA.right + 20, AREA.bottom)])
        pygame.draw.polygon(tela, (240, 244, 250), [(AREA.centerx - 70, AREA.y + 120), (AREA.centerx, AREA.y + 40),
                                                    (AREA.centerx + 70, AREA.y + 120), (AREA.centerx + 20, AREA.y + 105),
                                                    (AREA.centerx - 25, AREA.y + 125)])
        pygame.draw.rect(tela, (90, 150, 80), (AREA.x, AREA.bottom - 30, AREA.w, 30))

    def _fundo_historia(self, tela):
        pygame.draw.rect(tela, (225, 200, 150), AREA)
        rnd = random.Random(3)
        for _ in range(40):
            pygame.draw.circle(tela, (210, 182, 130), (rnd.randint(AREA.x, AREA.right),
                                                       rnd.randint(AREA.y, AREA.bottom)), rnd.randint(4, 18))
        pygame.draw.rect(tela, (150, 110, 60), AREA, 10)
        texto(tela, "MAPA DO TESOURO", 22, (120, 80, 40), True, midtop=(AREA.centerx, AREA.y + 14))

    def _fundo_mundo(self, tela):
        pygame.draw.rect(tela, (40, 105, 170), AREA)
        rnd = random.Random(11)
        for cx, cy, n in ((140, 220, 7), (190, 470, 6), (330, 210, 8), (360, 430, 7), (480, 280, 8), (520, 560, 4)):
            for _ in range(n):
                pygame.draw.circle(tela, (90, 160, 90), (AREA.x + cx + rnd.randint(-45, 45) - 30,
                                                         AREA.y + cy + rnd.randint(-40, 40) - 60), rnd.randint(22, 42))

    def _fundo_foguete(self, tela):
        pygame.draw.rect(tela, (10, 12, 35), AREA)
        for x, y, r in self.estrelas_ceu:
            brilho = 160 + int(90 * abs(math.sin(self.t * 1.5 + x)))
            pygame.draw.circle(tela, (brilho, brilho, brilho), (x, y), r)
        pygame.draw.circle(tela, (60, 130, 200), (AREA.centerx, AREA.bottom + 260), 300)
        pygame.draw.circle(tela, (80, 170, 100), (AREA.centerx - 90, AREA.bottom + 10), 60)

    def _chegada(self, tela, x, y):
        if self.tema == "montanha":
            desenhar_bandeira(tela, x, y + 10, 46)
        elif self.tema == "historia":
            pygame.draw.rect(tela, (140, 90, 40), (x - 24, y - 14, 48, 32), border_radius=4)
            pygame.draw.rect(tela, AMARELO, (x - 24, y - 4, 48, 6))
            texto(tela, "X", 22, VERMELHO, True, center=(x, y - 32))
        elif self.tema == "mundo":
            pygame.draw.circle(tela, AMARELO, (x, y), 18)
            texto(tela, "FIM", 13, PAINEL, True, center=(x, y))
            nome = CIDADES[self.nivel - 1][self.n_passos % len(CIDADES[self.nivel - 1])]
            texto(tela, nome, 14, BRANCO, True, midtop=(x, y + 20))
        else:
            pygame.draw.circle(tela, (220, 220, 210), (x, y - 10), 34)
            pygame.draw.circle(tela, (190, 190, 180), (x - 10, y - 18), 7)
            pygame.draw.circle(tela, (190, 190, 180), (x + 12, y - 2), 5)
            texto(tela, "LUA", 14, PAINEL, True, center=(x, y - 10))

    def _avatar(self, tela, x, y):
        bob = int(3 * math.sin(self.t * 4))
        if self.tema == "mundo":
            i = min(int(self.visual), len(self.nos) - 2)
            (x1, y1), (x2, y2) = self.nos[i], self.nos[i + 1]
            desenhar_aviao(tela, x, y - 22 + bob, 22, math.atan2(y2 - y1, x2 - x1))
        elif self.tema == "foguete":
            desenhar_foguete(tela, x, y - 26 + bob, 34, self.t, chama=True)
        elif self.tema == "historia":
            desenhar_jogador(tela, x, y - 24 + bob, 16, capacete=(140, 95, 50))
        else:
            desenhar_jogador(tela, x, y - 24 + bob, 16, capacete=(200, 60, 60))
