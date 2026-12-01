# -*- coding: utf-8 -*-
"""
ARENA DO SABER — Plataforma de jogos educativos para o 9º ano.
Python + Pygame (pygame-ce).

Como rodar:   py -m pip install pygame-ce      e depois      py main.py
(ou dê dois cliques em 1_INSTALAR.bat e depois em 2_JOGAR.bat)

Organização:
  main.py        -> menu, escolha de matéria/jogo/nível, resultado, medalhas, ranking
  catalogo.py    -> lista das 5 matérias e dos 15 jogos
  motor/         -> peças visuais (ui.py) e salvamento do progresso (progresso.py)
  jogos/         -> as 6 mecânicas de jogo (campo, trilha, relâmpago, memória, palavra secreta, linha do tempo)
  conteudo/      -> bancos de questões de cada matéria (o professor pode editar)
"""
import math
import sys

import pygame

import catalogo
from motor import progresso
from motor.ui import *  # noqa: F401,F403
from jogos.campo import JogoCampo
from jogos.forca import JogoForca
from jogos.linha import JogoLinha
from jogos.memoria import JogoMemoria
from jogos.relampago import JogoRelampago
from jogos.trilha import JogoTrilha

MECANICAS = {"campo": JogoCampo, "trilha": JogoTrilha, "relampago": JogoRelampago,
             "memoria": JogoMemoria, "forca": JogoForca, "linha": JogoLinha}
NOME_MECANICA = {"campo": "Campo minado", "trilha": "Trilha de perguntas", "relampago": "Verdadeiro ou falso",
                 "memoria": "Jogo da memória", "forca": "Palavra secreta", "linha": "Linha do tempo"}
TITULO = "ARENA DO SABER"


def botao_voltar(rotulo="Voltar"):
    return Botao((30, ALTURA - 72, 160, 50), rotulo, CINZA_ESC, 22)


def cabecalho_jogador(tela, app):
    p = progresso.perfil(app.dados, app.jogador)
    texto(tela, app.jogador, 26, BRANCO, True, topleft=(30, 18))
    texto(tela, f"Patente: {progresso.patente(p)}", 20, AMARELO, True, topleft=(30, 52))
    prox = progresso.proxima_patente(p)
    barra = pygame.Rect(LARGURA - 330, 26, 200, 16)
    pygame.draw.rect(tela, CINZA_ESC, barra, border_radius=8)
    if prox:
        nome, ini, fim = prox
        frac = (p["xp"] - ini) / (fim - ini)
        texto(tela, f"Próxima: {nome} ({fim} XP)", 15, CINZA, midtop=(barra.centerx, barra.bottom + 4))
    else:
        frac = 1
        texto(tela, "Patente máxima!", 15, AMARELO, midtop=(barra.centerx, barra.bottom + 4))
    pygame.draw.rect(tela, AZUL, (barra.x, barra.y, int(barra.w * frac), barra.h), border_radius=8)
    texto(tela, f"{p['xp']} XP", 18, BRANCO, True, midright=(barra.x - 10, barra.centery))
    desenhar_estrela(tela, LARGURA - 95, 36, 16)
    texto(tela, str(progresso.total_estrelas(p)), 24, AMARELO, True, midleft=(LARGURA - 72, 36))


# ---------------------------------------------------------------------------
# Menu inicial e nome
# ---------------------------------------------------------------------------
class CenaMenu(Cena):
    def __init__(self, app):
        super().__init__(app)
        x = LARGURA // 2 - 160
        self.botoes = {
            "jogar": Botao((x, 300, 320, 56), "Jogar", VERDE, 28),
            "ajuda": Botao((x, 370, 320, 56), "Como jogar", AZUL),
            "conquistas": Botao((x, 440, 320, 56), "Medalhas", ROXO),
            "ranking": Botao((x, 510, 320, 56), "Ranking", LARANJA),
            "sair": Botao((x, 580, 320, 56), "Sair", CINZA_ESC),
        }

    def evento(self, e):
        b = self.botoes
        if b["jogar"].clicou(e) or enter_pressionado(e):
            self.app.sons.tocar("clique")
            self.app.trocar(CenaNome(self.app))
        elif b["ajuda"].clicou(e):
            self.app.trocar(CenaAjuda(self.app))
        elif b["conquistas"].clicou(e):
            self.app.trocar(CenaConquistas(self.app))
        elif b["ranking"].clicou(e):
            self.app.trocar(CenaRanking(self.app))
        elif b["sair"].clicou(e):
            self.app.sair()

    def desenhar(self, tela):
        tela.blit(self.app.fundo, (0, 0))
        posicoes = ((110, 330), (890, 330), (140, 500), (860, 500), (110, 640))
        for i, (m, (x, y)) in enumerate(zip(catalogo.MATERIAS, posicoes)):
            yy = y + int(10 * math.sin(self.t * 1.8 + i))
            pygame.draw.circle(tela, m["cor"], (x, yy), 48)
            desenhar_icone(tela, m["id"], x, yy, 28)
        texto(tela, TITULO, 74, AMARELO, True, center=(LARGURA // 2, 125))
        texto(tela, "Jogos educativos · 9º ano", 32, BRANCO, True, center=(LARGURA // 2, 190))
        texto(tela, "Matemática · Português · História · Geografia · Ciências", 20, CINZA,
              center=(LARGURA // 2, 238))
        for b in self.botoes.values():
            b.desenhar(tela)
        texto(tela, "F11: tela cheia", 14, CINZA_ESC, bottomright=(LARGURA - 12, ALTURA - 8))


class CenaNome(Cena):
    def __init__(self, app):
        super().__init__(app)
        self.nome = app.dados.get("ultimo", "")
        self.bt_ok = Botao((LARGURA // 2 - 150, 400, 300, 56), "Entrar", VERDE, 26)
        self.bt_voltar = botao_voltar()
        pygame.key.start_text_input()

    def confirmar(self):
        nome = self.nome.strip()
        if not nome:
            return
        self.app.jogador = nome
        self.app.dados["ultimo"] = nome
        progresso.perfil(self.app.dados, nome)
        progresso.salvar(self.app.dados)
        self.app.sons.tocar("clique")
        self.app.abrir_materias()

    def evento(self, e):
        if e.type == pygame.TEXTINPUT:
            if len(self.nome) < 18:
                self.nome += e.text
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_BACKSPACE:
                self.nome = self.nome[:-1]
            elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.confirmar()
            elif e.key == pygame.K_ESCAPE:
                self.app.trocar(CenaMenu(self.app))
        if self.bt_ok.clicou(e):
            self.confirmar()
        elif self.bt_voltar.clicou(e):
            self.app.trocar(CenaMenu(self.app))

    def desenhar(self, tela):
        tela.blit(self.app.fundo, (0, 0))
        texto(tela, "Qual é o seu nome?", 42, BRANCO, True, center=(LARGURA // 2, 200))
        caixa = pygame.Rect(LARGURA // 2 - 250, 270, 500, 70)
        pygame.draw.rect(tela, PAINEL, caixa, border_radius=12)
        pygame.draw.rect(tela, AMARELO, caixa, 3, border_radius=12)
        cursor = "|" if int(self.t * 2) % 2 == 0 else " "
        texto(tela, self.nome + cursor, 34, BRANCO, center=caixa.center)
        texto(tela, "Use sempre o mesmo nome: é com ele que seu progresso fica salvo.", 19, CINZA,
              center=(LARGURA // 2, 365))
        self.bt_ok.ativo = bool(self.nome.strip())
        self.bt_ok.desenhar(tela)
        self.bt_voltar.desenhar(tela)


# ---------------------------------------------------------------------------
# Escolha de matéria, jogo e nível
# ---------------------------------------------------------------------------
class CenaMaterias(Cena):
    def __init__(self, app):
        super().__init__(app)
        self.cartoes = []
        for i, m in enumerate(catalogo.MATERIAS):
            if i < 3:
                r = pygame.Rect(60 + i * 300, 130, 280, 210)
            else:
                r = pygame.Rect(210 + (i - 3) * 300, 365, 280, 210)
            self.cartoes.append((m, r))
        self.bt_voltar = botao_voltar("Sair")
        self.bt_conq = Botao((LARGURA - 390, ALTURA - 72, 170, 50), "Medalhas", ROXO, 22)
        self.bt_rank = Botao((LARGURA - 200, ALTURA - 72, 170, 50), "Ranking", LARANJA, 22)

    def evento(self, e):
        if self.bt_voltar.clicou(e) or esc_pressionado(e):
            self.app.jogador = None
            self.app.trocar(CenaMenu(self.app))
        elif self.bt_conq.clicou(e):
            self.app.trocar(CenaConquistas(self.app))
        elif self.bt_rank.clicou(e):
            self.app.trocar(CenaRanking(self.app))
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for m, r in self.cartoes:
                if r.collidepoint(e.pos):
                    self.app.sons.tocar("clique")
                    self.app.abrir_jogos(m)

    def desenhar(self, tela):
        tela.blit(self.app.fundo, (0, 0))
        cabecalho_jogador(tela, self.app)
        texto(tela, "Escolha uma matéria", 28, BRANCO, True, center=(LARGURA // 2, 100))
        p = progresso.perfil(self.app.dados, self.app.jogador)
        mouse = pygame.mouse.get_pos()
        for m, r in self.cartoes:
            cor = clarear(m["cor"], 25) if r.collidepoint(mouse) else m["cor"]
            pygame.draw.rect(tela, escurecer(cor, 60), r.move(0, 6), border_radius=18)
            pygame.draw.rect(tela, cor, r, border_radius=18)
            desenhar_icone(tela, m["id"], r.centerx, r.y + 62, 36)
            texto(tela, m["nome"], 30, BRANCO, True, center=(r.centerx, r.y + 128))
            feitas, maximo = progresso.estrelas_materia(p, m)
            barra = pygame.Rect(r.x + 30, r.y + 158, r.w - 60, 12)
            pygame.draw.rect(tela, escurecer(cor, 70), barra, border_radius=6)
            pygame.draw.rect(tela, AMARELO, (barra.x, barra.y, int(barra.w * feitas / maximo), barra.h),
                             border_radius=6)
            rt = texto(tela, f"{feitas} / {maximo}   ·   3 jogos", 17, BRANCO, True, center=(r.centerx + 12, r.y + 188))
            desenhar_estrela(tela, rt.x - 14, r.y + 188, 10)
        self.bt_voltar.desenhar(tela)
        self.bt_conq.desenhar(tela)
        self.bt_rank.desenhar(tela)


class CenaJogos(Cena):
    def __init__(self, app, materia):
        super().__init__(app)
        self.materia = materia
        self.cartoes = [(j, pygame.Rect(40 + i * 312, 140, 296, 420)) for i, j in enumerate(materia["jogos"])]
        self.bt_voltar = botao_voltar()

    def evento(self, e):
        if self.bt_voltar.clicou(e) or esc_pressionado(e):
            self.app.abrir_materias()
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for j, r in self.cartoes:
                if r.collidepoint(e.pos):
                    self.app.sons.tocar("clique")
                    self.app.abrir_niveis(j)

    def desenhar(self, tela):
        tela.blit(self.app.fundo, (0, 0))
        cabecalho_jogador(tela, self.app)
        m = self.materia
        pygame.draw.circle(tela, m["cor"], (LARGURA // 2 - 150, 104), 24)
        desenhar_icone(tela, m["id"], LARGURA // 2 - 150, 104, 14)
        texto(tela, m["nome"], 34, BRANCO, True, midleft=(LARGURA // 2 - 115, 104))
        p = progresso.perfil(self.app.dados, self.app.jogador)
        mouse = pygame.mouse.get_pos()
        for j, r in self.cartoes:
            hover = r.collidepoint(mouse)
            pygame.draw.rect(tela, escurecer(m["cor"], 60), r.move(0, 6), border_radius=18)
            pygame.draw.rect(tela, clarear(PAINEL, 18) if hover else PAINEL, r, border_radius=18)
            pygame.draw.rect(tela, m["cor"], r, 4, border_radius=18)
            faixa = pygame.Rect(r.x, r.y, r.w, 46)
            pygame.draw.rect(tela, m["cor"], faixa, border_top_left_radius=18, border_top_right_radius=18)
            texto(tela, NOME_MECANICA[j["mecanica"]].upper(), 17, BRANCO, True, center=faixa.center)
            texto_caixa(tela, j["titulo"], (r.x + 20, r.y + 62, r.w - 40, 76), 28, AMARELO, True)
            texto_caixa(tela, j["descricao"], (r.x + 22, r.y + 148, r.w - 44, 110), 19, BRANCO)
            feitas, maximo = progresso.estrelas_jogo(p, j)
            texto(tela, f"{len(j['niveis'])} níveis", 18, CINZA, True, center=(r.centerx, r.y + 290))
            desenhar_estrela(tela, r.centerx - 36, r.y + 325, 14)
            texto(tela, f"{feitas} / {maximo}", 22, AMARELO, True, midleft=(r.centerx - 16, r.y + 325))
            botao = pygame.Rect(r.x + 40, r.bottom - 74, r.w - 80, 50)
            cor = clarear(VERDE, 25) if hover else VERDE
            pygame.draw.rect(tela, escurecer(cor, 55), botao.move(0, 4), border_radius=12)
            pygame.draw.rect(tela, cor, botao, border_radius=12)
            texto(tela, "Jogar", 24, BRANCO, True, center=botao.center)
        self.bt_voltar.desenhar(tela)


class CenaNiveis(Cena):
    def __init__(self, app, jogo):
        super().__init__(app)
        self.jogo = jogo
        self.materia = catalogo.materia_de(jogo)
        n = len(jogo["niveis"])
        if n <= 3:
            self.raio = 62
            self.posicoes = [(LARGURA // 2 + (i - (n - 1) / 2) * 300, 300) for i in range(n)]
        else:
            self.raio = 46
            self.posicoes = [(100 + i * 133, 270 if i % 2 == 0 else 400) for i in range(n)]
        self.posicoes = [(int(x), int(y)) for x, y in self.posicoes]
        self.bt_voltar = botao_voltar()

    def nivel_sob_mouse(self, pos):
        for i, (x, y) in enumerate(self.posicoes):
            if math.hypot(pos[0] - x, pos[1] - y) <= self.raio:
                return i + 1
        return None

    def evento(self, e):
        if self.bt_voltar.clicou(e) or esc_pressionado(e):
            self.app.abrir_jogos(self.materia)
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            n = self.nivel_sob_mouse(e.pos)
            p = progresso.perfil(self.app.dados, self.app.jogador)
            if n and progresso.nivel_liberado(p, self.jogo["id"], n):
                self.app.sons.tocar("clique")
                self.app.abrir_jogo(self.jogo, n)

    def desenhar(self, tela):
        tela.blit(self.app.fundo, (0, 0))
        cabecalho_jogador(tela, self.app)
        texto(tela, self.jogo["titulo"], 34, AMARELO, True, center=(LARGURA // 2, 110))
        texto(tela, "Escolha um nível  ·  conclua um nível para liberar o próximo", 19, CINZA,
              center=(LARGURA // 2, 150))
        p = progresso.perfil(self.app.dados, self.app.jogador)
        for i in range(len(self.posicoes) - 1):
            pygame.draw.line(tela, (60, 74, 120), self.posicoes[i], self.posicoes[i + 1], 10)
        hover = self.nivel_sob_mouse(pygame.mouse.get_pos())
        poucos = len(self.posicoes) <= 3
        for i, (x, y) in enumerate(self.posicoes):
            n = i + 1
            info = self.jogo["niveis"][i]
            liberado = progresso.nivel_liberado(p, self.jogo["id"], n)
            est = progresso.estrelas(p, self.jogo["id"], n)
            if not liberado:
                cor = (66, 72, 96)
            elif est:
                cor = VERDE
            else:
                cor = misturar(self.materia["cor"], clarear(self.materia["cor"], 50), (math.sin(self.t * 4) + 1) / 2)
            if hover == n and liberado:
                cor = clarear(cor, 25)
            pygame.draw.circle(tela, escurecer(cor, 50), (x, y + 5), self.raio)
            pygame.draw.circle(tela, cor, (x, y), self.raio)
            if liberado:
                texto(tela, str(n), 44 if poucos else 38, BRANCO, True, center=(x, y))
            else:
                desenhar_cadeado(tela, x, y + 4, 32)
            texto(tela, info["nome"], 21 if poucos else 18, BRANCO if liberado else CINZA, True,
                  center=(x, y + self.raio + 22))
            for s in range(3):
                desenhar_estrela(tela, x - 26 + s * 26, y + self.raio + 50, 11, s < est)
            if poucos:
                texto_caixa(tela, info["descricao"], (x - 130, y + self.raio + 70, 260, 60), 17, CINZA)
        if not poucos and hover:
            info = self.jogo["niveis"][hover - 1]
            caixa = pygame.Rect(170, 530, 660, 46)
            pygame.draw.rect(tela, PAINEL, caixa, border_radius=10)
            texto_caixa(tela, f"Nível {hover}: {info['descricao']}", caixa.inflate(-20, -6), 19, BRANCO)
        self.bt_voltar.desenhar(tela)


# ---------------------------------------------------------------------------
# Resultado
# ---------------------------------------------------------------------------
class CenaResultado(Cena):
    def __init__(self, app, jogo, nivel, venceu, estrelas, pontos, bonus, stats, novas, nova_patente):
        super().__init__(app)
        self.jogo, self.nivel, self.venceu, self.estrelas = jogo, nivel, venceu, estrelas
        self.pontos, self.bonus, self.stats = pontos, bonus, stats
        self.novas, self.nova_patente = novas, nova_patente
        botoes = []
        if venceu and nivel < len(jogo["niveis"]):
            botoes.append(("proximo", "Próximo nível", VERDE))
        botoes.append(("repetir", "Jogar de novo" if venceu else "Tentar de novo", AZUL if venceu else VERDE))
        botoes.append(("niveis", "Escolher nível", CINZA_ESC))
        larg, gap = 230, 24
        x0 = LARGURA // 2 - (len(botoes) * larg + (len(botoes) - 1) * gap) // 2
        self.botoes = {k: Botao((x0 + i * (larg + gap), ALTURA - 90, larg, 56), rot, cor, 24)
                       for i, (k, rot, cor) in enumerate(botoes)}
        app.sons.tocar("vitoria" if venceu else "derrota")

    def evento(self, e):
        b = self.botoes
        if "proximo" in b and (b["proximo"].clicou(e) or enter_pressionado(e)):
            self.app.abrir_jogo(self.jogo, self.nivel + 1)
        elif b["repetir"].clicou(e) or ("proximo" not in b and enter_pressionado(e)):
            self.app.abrir_jogo(self.jogo, self.nivel)
        elif b["niveis"].clicou(e) or esc_pressionado(e):
            self.app.abrir_niveis(self.jogo)

    def desenhar(self, tela):
        tela.blit(self.app.fundo, (0, 0))
        cx = LARGURA // 2
        texto(tela, f"{self.jogo['titulo']}  ·  Nível {self.nivel}", 20, CINZA, True, center=(cx, 28))
        if self.venceu:
            texto(tela, "NÍVEL CONCLUÍDO!", 54, VERDE, True, center=(cx, 80))
            for i in range(3):
                escala = min(1.0, max(0.0, (self.t - 0.3 * i) * 4))
                raio = int(42 * escala)
                if raio > 2:
                    desenhar_estrela(tela, cx - 110 + i * 110, 168, raio, i < self.estrelas)
        else:
            texto(tela, "Não foi dessa vez...", 48, VERMELHO, True, center=(cx, 85))
            texto(tela, "Cada erro mostrou a explicação. Revise e tente de novo!", 22, BRANCO, center=(cx, 145))
            desenhar_bomba(tela, cx, 198, 26, self.t)
        painel = pygame.Rect(cx - 300, 232, 600, 170)
        pygame.draw.rect(tela, PAINEL, painel, border_radius=14)
        s = self.stats
        linhas = [f"Pontos (XP): {self.pontos}" + (f"   (inclui bônus de vidas +{self.bonus})" if self.bonus else ""),
                  f"Acertos: {s['acertos']}      Erros: {s['erros']}",
                  f"Maior combo: {s['maior_combo']}      Dicas usadas: {s['dicas']}"]
        for i, linha in enumerate(linhas):
            texto(tela, linha, 24, BRANCO, i == 0, center=(cx, painel.y + 38 + i * 46))
        y = 430
        if self.nova_patente:
            texto(tela, f"PROMOÇÃO! Agora você é {self.nova_patente}!", 28, AMARELO, True, center=(cx, y))
            y += 42
        for titulo, descr in self.novas[:2 if self.nova_patente else 3]:
            desenhar_medalha(tela, cx - 200, y + 6, 13, True)
            texto(tela, f"Nova medalha: {titulo}", 22, BRANCO, True, midleft=(cx - 175, y))
            texto(tela, descr, 16, CINZA, midleft=(cx - 175, y + 20))
            y += 48
        for b in self.botoes.values():
            b.desenhar(tela)


# ---------------------------------------------------------------------------
# Medalhas, ranking e ajuda
# ---------------------------------------------------------------------------
class CenaConquistas(Cena):
    def __init__(self, app):
        super().__init__(app)
        self.bt_voltar = botao_voltar()

    def evento(self, e):
        if self.bt_voltar.clicou(e) or esc_pressionado(e):
            self.app.voltar()

    def desenhar(self, tela):
        tela.blit(self.app.fundo, (0, 0))
        nome = self.app.jogador or self.app.dados.get("ultimo")
        texto(tela, "Medalhas", 44, AMARELO, True, center=(LARGURA // 2, 40))
        if not nome or nome not in self.app.dados["jogadores"]:
            texto(tela, "Jogue uma partida para começar a ganhar medalhas!", 24, BRANCO, center=(LARGURA // 2, 300))
        else:
            obtidas = self.app.dados["jogadores"][nome]["conquistas"]
            texto(tela, f"Jogador: {nome}   —   {len(obtidas)} de {len(progresso.CONQUISTAS)}", 20, CINZA,
                  center=(LARGURA // 2, 80))
            for i, (chave, (titulo, descr)) in enumerate(progresso.CONQUISTAS.items()):
                col, lin = i % 2, i // 2
                r = pygame.Rect(50 + col * 460, 106 + lin * 70, 440, 62)
                ativa = chave in obtidas
                pygame.draw.rect(tela, PAINEL if ativa else (30, 38, 64), r, border_radius=12)
                desenhar_medalha(tela, r.x + 36, r.y + 38, 15, ativa)
                texto(tela, titulo, 21, BRANCO if ativa else CINZA, True, topleft=(r.x + 70, r.y + 8))
                texto(tela, descr, 16, CINZA, topleft=(r.x + 70, r.y + 36))
        self.bt_voltar.desenhar(tela)


class CenaRanking(Cena):
    def __init__(self, app):
        super().__init__(app)
        self.bt_voltar = botao_voltar()

    def evento(self, e):
        if self.bt_voltar.clicou(e) or esc_pressionado(e):
            self.app.voltar()

    def desenhar(self, tela):
        tela.blit(self.app.fundo, (0, 0))
        texto(tela, "Ranking da turma", 44, AMARELO, True, center=(LARGURA // 2, 50))
        lista = progresso.ranking(self.app.dados)
        if not lista:
            texto(tela, "Ninguém jogou ainda. Seja o primeiro!", 24, BRANCO, center=(LARGURA // 2, 300))
        else:
            for titulo, x in (("#", 130), ("Nome", 190), ("Patente", 470), ("XP", 670), ("Estrelas", 780)):
                texto(tela, titulo, 20, CINZA, True, topleft=(x, 100))
            for i, (nome, p) in enumerate(lista):
                y = 135 + i * 44
                pygame.draw.rect(tela, PAINEL if i % 2 == 0 else (30, 40, 70), (110, y - 6, 780, 40), border_radius=8)
                cor = (AMARELO, (200, 200, 210), (205, 127, 50))[i] if i < 3 else BRANCO
                texto(tela, f"{i + 1}º", 22, cor, True, topleft=(130, y))
                texto(tela, nome, 22, BRANCO, True, topleft=(190, y))
                texto(tela, progresso.patente(p), 22, BRANCO, topleft=(470, y))
                texto(tela, str(p["xp"]), 22, AMARELO, True, topleft=(670, y))
                texto(tela, str(progresso.total_estrelas(p)), 22, AMARELO, True, topleft=(780, y))
        self.bt_voltar.desenhar(tela)


class CenaAjuda(Cena):
    LINHAS = [
        ("Como funciona", "Escolha uma matéria, depois um jogo e um nível. Cada matéria tem 3 jogos, "
                          "e cada jogo tem 3 níveis (o Campo Minado tem 7). Conclua um nível para liberar o próximo."),
        ("Vidas", "Na maioria dos jogos você tem 3 vidas. Cada erro custa uma e mostra a explicação."),
        ("Combo e escudo", "3 acertos seguidos = pontos em dobro. 5 seguidos = 1 escudo, que protege do próximo erro."),
        ("Dicas", "Nas perguntas, você pode eliminar 2 alternativas erradas ou revelar uma letra (custa 5 pontos)."),
        ("Estrelas", "Termine com 3, 2 ou 1 vida para ganhar 3, 2 ou 1 estrela. No jogo da memória, "
                     "as estrelas dependem de quantos erros você cometeu."),
        ("XP e patentes", "Todos os pontos viram XP. Junte XP para subir de patente: Novato, Aprendiz, "
                          "Explorador, Estudioso, Especialista, Sábio, Mestre e Gênio."),
        ("Medalhas", f"Conquiste {len(progresso.CONQUISTAS)} medalhas especiais, como 'Explorador' e "
                     "'Mestre em cada matéria'."),
        ("Controles", "Mouse para jogar. Teclas 1 a 4 respondem, Enter continua, Esc volta, F11 deixa em tela cheia."),
    ]

    def __init__(self, app):
        super().__init__(app)
        self.bt_voltar = botao_voltar()

    def evento(self, e):
        if self.bt_voltar.clicou(e) or esc_pressionado(e):
            self.app.trocar(CenaMenu(self.app))

    def desenhar(self, tela):
        tela.blit(self.app.fundo, (0, 0))
        texto(tela, "Como jogar", 44, AMARELO, True, center=(LARGURA // 2, 44))
        y = 90
        for titulo, descr in self.LINHAS:
            texto(tela, titulo, 20, AMARELO, True, topleft=(50, y))
            for linha in quebrar_linhas(descr, 19, 680):
                texto(tela, linha, 19, BRANCO, topleft=(275, y + 1))
                y += 25
            y += 12
        self.bt_voltar.desenhar(tela)


# ---------------------------------------------------------------------------
# Aplicação
# ---------------------------------------------------------------------------
class App:
    def __init__(self):
        pygame.mixer.pre_init(44100, -16, 2, 512)
        pygame.init()
        self.tela = pygame.display.set_mode((LARGURA, ALTURA), pygame.SCALED)
        pygame.display.set_caption("Arena do Saber — 9º ano")
        icone = pygame.Surface((32, 32), pygame.SRCALPHA)
        desenhar_estrela(icone, 16, 16, 15)
        pygame.display.set_icon(icone)
        self.relogio = pygame.time.Clock()
        self.fundo = criar_fundo()
        self.sons = Sons()
        self.dados = progresso.carregar()
        self.jogador = None
        self.cena = CenaMenu(self)

    def trocar(self, cena):
        self.cena = cena

    def voltar(self):
        """Volta das telas de medalhas/ranking para onde faz sentido."""
        self.abrir_materias() if self.jogador else self.trocar(CenaMenu(self))

    def abrir_materias(self):
        self.trocar(CenaMaterias(self))

    def abrir_jogos(self, materia):
        self.trocar(CenaJogos(self, materia))

    def abrir_niveis(self, jogo):
        self.trocar(CenaNiveis(self, jogo))

    def abrir_jogo(self, jogo, nivel):
        self.trocar(MECANICAS[jogo["mecanica"]](self, jogo, nivel))

    def abrir_resultado(self, *args):
        self.trocar(CenaResultado(self, *args))

    def sair(self):
        progresso.salvar(self.dados)
        pygame.quit()
        sys.exit()

    def rodar(self):
        while True:
            dt = min(self.relogio.tick(FPS) / 1000, 0.05)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    self.sair()
                if e.type == pygame.KEYDOWN and e.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                    continue
                self.cena.evento(e)
            self.cena.atualizar(dt)
            self.cena.desenhar(self.tela)
            pygame.display.flip()


if __name__ == "__main__":
    App().rodar()
