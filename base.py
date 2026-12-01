# -*- coding: utf-8 -*-
"""
jogos/base.py — Base comum de todos os jogos.

Cuida de tudo o que se repete: vidas, pontos, combo, escudo, dica,
painel lateral, efeitos (explosão/confete), janela de pergunta de múltipla
escolha e janela de explicação (feedback).
"""
import math
import random

import pygame

import catalogo
from conteudo.equacoes import Questao
from motor import progresso
from motor.ui import *  # noqa: F401,F403 (cores, texto, Botao...)

AREA = pygame.Rect(30, 100, 560, 560)       # área de jogo (esquerda)
PAINEL_R = pygame.Rect(630, 100, 340, 495)  # painel lateral (direita)
MODAL = pygame.Rect(120, 80, 760, 520)      # janelas de pergunta/feedback


def questao_texto(item):
    """Converte ('pergunta', [correta, e1, e2, e3], 'explicação') numa Questao embaralhada."""
    pergunta, alternativas, explicacao = item
    opcoes = list(alternativas)
    correta = opcoes[0]
    random.shuffle(opcoes)
    return Questao(pergunta, opcoes, opcoes.index(correta), [explicacao], None, "texto", ())


class Baralho:
    """Sorteia itens sem repetir até acabar; depois embaralha de novo."""

    def __init__(self, itens):
        self.itens = list(itens)
        self.pilha = []

    def tirar(self):
        if not self.pilha:
            self.pilha = self.itens[:]
            random.shuffle(self.pilha)
        return self.pilha.pop()


class CenaJogo(Cena):
    usa_vidas = True
    texto_ajuda = ""

    def __init__(self, app, jogo, nivel):
        super().__init__(app)
        self.jogo = jogo
        self.nivel = nivel
        self.materia = catalogo.materia_de(jogo)
        self.cor = self.materia["cor"]
        self.info = jogo["niveis"][nivel - 1]
        self.vidas = 3
        self.pontos = 0
        self.combo = self.maior_combo = 0
        self.escudo = False
        self.acertos = self.erros = self.dicas = 0
        self.particulas = []
        self.avisos = []          # textos flutuantes "+20"
        self.tremor = 0.0
        self.modo = "jogo"        # "jogo" | "pergunta" | "feedback"
        self.questao = None
        self.tempo_q = None
        self.feedback = None
        self._ao_continuar = None
        self.bt_sair = Botao((630, 610, 340, 50), "Sair do jogo", VERMELHO, 22)
        self.bts_alt, self.bt_dica, self.bt_continuar = [], None, None
        self.terminou = False

    # ----- pontuação -----
    def pontos_base(self):
        return 10

    def acerto(self, base, pos):
        """Registra um acerto. Devolve (pontos ganhos, mensagens extras)."""
        self.acertos += 1
        self.combo += 1
        self.maior_combo = max(self.maior_combo, self.combo)
        mult = 2 if self.combo >= 3 else 1
        ganho = base * mult
        self.pontos += ganho
        extra = []
        if mult == 2:
            extra.append(f"COMBO x2!  ({self.combo} acertos seguidos)")
        if self.usa_vidas and self.combo % 5 == 0 and not self.escudo:
            self.escudo = True
            extra.append("Você ganhou um ESCUDO! Ele protege do próximo erro.")
        self.confete(*pos)
        self.aviso(f"+{ganho}", pos, VERDE)
        self.app.sons.tocar("acerto")
        return ganho, extra

    def erro(self, pos, explodir=True):
        """Registra um erro (o escudo protege). Devolve mensagens extras."""
        self.erros += 1
        self.combo = 0
        extra = []
        if self.usa_vidas:
            if self.escudo:
                self.escudo = False
                extra.append("Seu escudo absorveu o erro. Nenhuma vida perdida!")
            else:
                self.vidas -= 1
                extra.append(f"Você perdeu uma vida. Restam {self.vidas}.")
        if explodir:
            self.explosao(*pos)
            self.tremor = 0.45
            self.app.sons.tocar("erro")
        else:
            self.tremor = 0.2
            self.app.sons.tocar("erro_leve")
        return extra

    def gastar_dica(self, custo=5):
        self.dicas += 1
        self.pontos = max(0, self.pontos - custo)

    def finalizar(self, venceu, estrelas=None):
        if self.terminou:
            return
        self.terminou = True
        if estrelas is None:
            estrelas = max(1, self.vidas) if venceu else 0
        bonus = self.vidas * self.pontos_base() if (venceu and self.usa_vidas) else 0
        self.pontos += bonus
        stats = dict(acertos=self.acertos, erros=self.erros, maior_combo=self.maior_combo, dicas=self.dicas)
        novas, nova_patente = progresso.registrar_partida(
            self.app.dados, self.app.jogador, self.jogo, self.nivel, venceu, estrelas, self.pontos, stats)
        progresso.salvar(self.app.dados)
        self.app.abrir_resultado(self.jogo, self.nivel, venceu, estrelas, self.pontos, bonus,
                                 stats, novas, nova_patente)

    # ----- efeitos -----
    def explosao(self, x, y):
        for _ in range(60):
            ang = random.uniform(0, 2 * math.pi)
            vel = random.uniform(80, 380)
            cor = random.choice((LARANJA, AMARELO, VERMELHO, (90, 90, 90)))
            self.particulas.append([x, y, math.cos(ang) * vel, math.sin(ang) * vel - 120,
                                    random.uniform(0.5, 1.1), cor, random.randint(3, 8)])

    def confete(self, x, y):
        for _ in range(35):
            ang = random.uniform(0, 2 * math.pi)
            vel = random.uniform(60, 260)
            cor = random.choice((VERDE, AMARELO, AZUL, BRANCO))
            self.particulas.append([x, y, math.cos(ang) * vel, math.sin(ang) * vel - 150,
                                    random.uniform(0.5, 0.9), cor, random.randint(3, 6)])

    def aviso(self, msg, pos, cor):
        self.avisos.append([msg, float(pos[0]), float(pos[1]), 1.0, cor])

    # ----- janela de pergunta (múltipla escolha) -----
    def abrir_pergunta(self, q, tempo=None, titulo="Responda para avançar!"):
        self.questao = q
        self.tempo_q = self.tempo_total = tempo
        self.titulo_q = titulo
        self.dica_on = False
        self.modo = "pergunta"
        m = MODAL
        self.bts_alt = []
        for i, alt in enumerate(q.alternativas):
            x = m.x + 40 + (i % 2) * 350
            y = m.y + 282 + (i // 2) * 82
            self.bts_alt.append(Botao((x, y, 330, 70), f"{i + 1})  {alt}", PAINEL_CLARO, 23))
        rotulo = "Dica  (-5 pontos)" if q.dica else "Eliminar 2 erradas  (-5)"
        self.bt_dica = Botao((m.x + 40, m.bottom - 62, 270, 44), rotulo, LARANJA, 19)

    def usar_dica(self):
        self.gastar_dica()
        self.bt_dica.ativo = False
        q = self.questao
        if q.dica:
            self.dica_on = True
        else:
            erradas = [i for i in range(len(q.alternativas)) if i != q.indice_correto]
            for i in random.sample(erradas, 2):
                self.bts_alt[i].ativo = False

    def responder(self, indice):
        q = self.questao
        certo = indice == q.indice_correto
        titulo, extras = self.resultado_pergunta(certo, indice)
        topo = []
        if indice >= 0 and not certo:
            topo.append((f"Você marcou:  {q.alternativas[indice]}", 20, CINZA, False))
        topo.append((f"Resposta correta:  {q.alternativas[q.indice_correto]}", 24, BRANCO, True))
        self.mostrar_feedback(certo, titulo, topo, q.passos, extras, self.apos_pergunta)

    def resultado_pergunta(self, certo, indice):
        """Cada jogo diz o que acontece; devolve (título, mensagens extras)."""
        raise NotImplementedError

    def apos_pergunta(self):
        pass

    # ----- janela de feedback -----
    def mostrar_feedback(self, ok, titulo, topo, explicacao, extras, ao_continuar):
        self.feedback = dict(ok=ok, titulo=titulo, topo=topo, explicacao=explicacao, extras=extras)
        self._ao_continuar = ao_continuar
        self.bt_continuar = Botao((MODAL.centerx - 120, MODAL.bottom - 66, 240, 50), "Continuar", AZUL, 24)
        self.modo = "feedback"

    def continuar(self):
        self.modo = "jogo"
        acao, self._ao_continuar = self._ao_continuar, None
        if acao:
            acao()

    # ----- eventos -----
    def evento(self, e):
        if self.modo == "pergunta":
            for i, b in enumerate(self.bts_alt):
                if b.clicou(e):
                    self.responder(i)
                    return
            if self.bt_dica.clicou(e):
                self.usar_dica()
            elif e.type == pygame.KEYDOWN:
                teclas = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2, pygame.K_4: 3,
                          pygame.K_KP1: 0, pygame.K_KP2: 1, pygame.K_KP3: 2, pygame.K_KP4: 3}
                i = teclas.get(e.key)
                if i is not None and self.bts_alt[i].ativo:
                    self.responder(i)
            return
        if self.modo == "feedback":
            if self.bt_continuar.clicou(e) or enter_pressionado(e):
                self.continuar()
            return
        if self.bt_sair.clicou(e) or esc_pressionado(e):
            self.app.abrir_niveis(self.jogo)
            return
        self.evento_jogo(e)

    def evento_jogo(self, e):
        pass

    # ----- atualização -----
    def atualizar(self, dt):
        super().atualizar(dt)
        self.tremor = max(0.0, self.tremor - dt)
        for p in self.particulas:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[3] += 500 * dt
            p[4] -= dt
        self.particulas = [p for p in self.particulas if p[4] > 0]
        for a in self.avisos:
            a[2] -= 50 * dt
            a[3] -= dt
        self.avisos = [a for a in self.avisos if a[3] > 0]
        if self.modo == "pergunta" and self.tempo_q is not None:
            self.tempo_q -= dt
            if self.tempo_q <= 0:
                self.responder(-1)

    def deslocamento(self):
        if self.tremor <= 0:
            return 0, 0
        f = int(self.tremor * 24)
        return random.randint(-f, f), random.randint(-f, f)

    # ----- desenho -----
    def desenhar(self, tela):
        tela.blit(self.app.fundo, (0, 0))
        pygame.draw.rect(tela, self.cor, (0, 0, LARGURA, 6))
        texto(tela, self.jogo["titulo"], 30, AMARELO, True, topleft=(30, 16))
        texto_caixa(tela, f"{self.materia['nome']}  ·  Nível {self.nivel}: {self.info['nome']}  —  {self.info['descricao']}",
                    (30, 54, 940, 26), 18, CINZA, centralizar=False)
        self.desenhar_area(tela)
        self.desenhar_painel(tela)
        for p in self.particulas:
            pygame.draw.circle(tela, p[5], (int(p[0]), int(p[1])), p[6])
        for msg, x, y, vida, cor in self.avisos:
            texto(tela, msg, 30, cor, True, center=(int(x), int(y)))
        if self.modo == "pergunta":
            self.desenhar_pergunta(tela)
        elif self.modo == "feedback":
            self.desenhar_feedback(tela)

    def desenhar_area(self, tela):
        pass

    def linhas_painel(self):
        """Linhas extras do painel: lista de (rótulo, valor, cor)."""
        return []

    def desenhar_painel(self, tela):
        painel = PAINEL_R
        pygame.draw.rect(tela, PAINEL, painel, border_radius=14)
        x, y = painel.x + 22, painel.y + 16
        if self.usa_vidas:
            texto(tela, "Vidas", 20, CINZA, True, topleft=(x, y))
            for i in range(3):
                desenhar_coracao(tela, x + 120 + i * 44, y + 12, 34, i < self.vidas)
            y += 48
        texto(tela, "Pontos", 20, CINZA, True, topleft=(x, y))
        texto(tela, str(self.pontos), 32, AMARELO, True, topleft=(x + 120, y - 6))
        y += 46
        texto(tela, "Combo", 20, CINZA, True, topleft=(x, y))
        msg = f"{self.combo}" + ("   x2 ATIVO!" if self.combo >= 3 else "")
        texto(tela, msg, 24, LARANJA if self.combo >= 3 else BRANCO, True, topleft=(x + 120, y - 2))
        y += 44
        if self.usa_vidas:
            texto(tela, "Escudo", 20, CINZA, True, topleft=(x, y))
            desenhar_escudo(tela, x + 135, y + 12, 26, self.escudo)
            if self.escudo:
                texto(tela, "Ativo!", 22, AZUL, True, topleft=(x + 165, y))
            else:
                barra = pygame.Rect(x + 165, y + 6, 120, 14)
                pygame.draw.rect(tela, CINZA_ESC, barra, border_radius=7)
                pygame.draw.rect(tela, AZUL, (barra.x, barra.y, int(barra.w * (self.combo % 5) / 5), barra.h),
                                 border_radius=7)
            texto(tela, "5 acertos seguidos = 1 escudo", 15, CINZA, topleft=(x, y + 28))
            y += 56
        for rotulo, valor, cor in self.linhas_painel():
            texto(tela, rotulo, 20, CINZA, True, topleft=(x, y))
            texto(tela, str(valor), 22, cor, True, topright=(painel.right - 22, y))
            y += 34
        texto(tela, f"Acertos: {self.acertos}     Erros: {self.erros}", 19, BRANCO, topleft=(x, y))
        y += 34
        pygame.draw.line(tela, PAINEL_CLARO, (x, y), (painel.right - 22, y), 2)
        y += 12
        texto_caixa(tela, self.texto_ajuda, pygame.Rect(x, y, painel.w - 44, painel.bottom - y - 12),
                    18, BRANCO, centralizar=False)
        self.bt_sair.desenhar(tela)

    def _sombra(self, tela, cor_borda):
        sombra = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        sombra.fill((0, 0, 0, 165))
        tela.blit(sombra, (0, 0))
        pygame.draw.rect(tela, PAINEL, MODAL, border_radius=18)
        pygame.draw.rect(tela, cor_borda, MODAL, 4, border_radius=18)

    def desenhar_pergunta(self, tela):
        m, q = MODAL, self.questao
        self._sombra(tela, self.cor)
        texto(tela, self.titulo_q, 28, AMARELO, True, midleft=(m.x + 40, m.y + 38))
        if self.tempo_q is not None:
            frac = max(0.0, self.tempo_q / self.tempo_total)
            barra = pygame.Rect(m.x + 40, m.y + 66, m.w - 160, 12)
            pygame.draw.rect(tela, CINZA_ESC, barra, border_radius=6)
            pygame.draw.rect(tela, misturar(VERMELHO, VERDE, frac), (barra.x, barra.y, int(barra.w * frac), barra.h),
                             border_radius=6)
            texto(tela, f"{math.ceil(self.tempo_q)} s", 20, BRANCO, True, midleft=(barra.right + 14, barra.centery))
        if q.tipo == "texto":
            texto_caixa(tela, q.enunciado, (m.x + 40, m.y + 88, m.w - 80, 150), 30, BRANCO, True)
        else:
            texto(tela, q.enunciado, 50, BRANCO, True, center=(m.centerx, m.y + 140))
            pergunta = "Qual é o valor de x?" if q.tipo == "linear" else "Quais são as raízes (valores de x)?"
            texto(tela, pergunta, 22, CINZA, center=(m.centerx, m.y + 195))
        if self.dica_on:
            texto_caixa(tela, "Dica: " + q.dica, (m.x + 40, m.y + 236, m.w - 80, 42), 19, AMARELO, True)
        for b in self.bts_alt:
            b.desenhar(tela)
        self.bt_dica.desenhar(tela)
        texto(tela, "Clique na resposta ou use as teclas 1 a 4", 16, CINZA, midright=(m.right - 40, m.bottom - 40))

    def desenhar_feedback(self, tela):
        m, f = MODAL, self.feedback
        cor = VERDE if f["ok"] else VERMELHO
        self._sombra(tela, cor)
        texto(tela, f["titulo"], 34, cor, True, center=(m.centerx, m.y + 42))
        y = m.y + 80
        largura = m.w - 80
        for msg, tam, c, negrito in f["topo"]:
            y = texto_caixa(tela, msg, (m.x + 40, y, largura, tam * 2 + 6), tam, c, negrito) + 4
        rodape = m.bottom - 80 - 26 * len(f["extras"])
        if f["explicacao"]:
            caixa = pygame.Rect(m.x + 40, y + 6, largura, max(60, rodape - y - 12))
            pygame.draw.rect(tela, PAINEL_CLARO, caixa, border_radius=10)
            texto(tela, "Entenda:", 18, AMARELO, True, topleft=(caixa.x + 16, caixa.y + 8))
            corpo = "\n".join(f["explicacao"])
            texto_caixa(tela, corpo, caixa.inflate(-40, -44).move(0, 12), 21, BRANCO, centralizar=False)
        y = rodape
        for msg in f["extras"]:
            texto(tela, msg, 19, AMARELO, True, center=(m.centerx, y + 10))
            y += 26
        self.bt_continuar.desenhar(tela)
        texto(tela, "(ou Enter)", 15, CINZA, midleft=(self.bt_continuar.rect.right + 12, self.bt_continuar.rect.centery))
