# -*- coding: utf-8 -*-
"""
motor/ui.py — Peças visuais compartilhadas por todos os jogos:
cores, textos, botões, desenhos (feitos só com formas geométricas) e sons.
"""
import math
import random
from array import array

import pygame

LARGURA, ALTURA = 1000, 680
FPS = 60

# ---------------------------------------------------------------------------
# Paleta de cores
# ---------------------------------------------------------------------------
FUNDO = (22, 30, 54)
PAINEL = (34, 46, 80)
PAINEL_CLARO = (50, 66, 110)
BRANCO = (245, 246, 250)
CINZA = (150, 160, 185)
CINZA_ESC = (75, 82, 105)
AMARELO = (255, 205, 60)
VERDE = (72, 190, 110)
VERMELHO = (230, 80, 70)
LARANJA = (245, 140, 50)
AZUL = (70, 140, 235)
ROXO = (140, 100, 220)
ROSA = (225, 95, 150)
CIANO = (40, 180, 190)
TERRA = (150, 115, 75)
TERRA_ESC = (112, 84, 55)
CRATERA = (68, 64, 62)


def clarear(cor, v):
    return tuple(min(255, c + v) for c in cor)


def escurecer(cor, v):
    return tuple(max(0, c - v) for c in cor)


def misturar(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


# ---------------------------------------------------------------------------
# Texto
# ---------------------------------------------------------------------------
_fontes = {}
# Segoe UI (Windows) tem todos os símbolos usados: √ ² ³ ⁻ ₂ Δ ± →
NOMES_FONTE = "segoeui,arial,dejavusans,liberationsans,freesans"


def fonte(tam, negrito=False):
    chave = (tam, negrito)
    if chave not in _fontes:
        _fontes[chave] = pygame.font.SysFont(NOMES_FONTE, tam, bold=negrito)
    return _fontes[chave]


def texto(surf, msg, tam, cor, negrito=False, **posicao):
    """Ex.: texto(tela, 'Oi', 30, BRANCO, center=(500, 100))."""
    img = fonte(tam, negrito).render(str(msg), True, cor)
    r = img.get_rect(**posicao)
    surf.blit(img, r)
    return r


def quebrar_linhas(msg, tam, largura, negrito=False):
    """Divide um texto em linhas que cabem na largura (respeita '\\n')."""
    f = fonte(tam, negrito)
    linhas = []
    for paragrafo in str(msg).split("\n"):
        atual = ""
        for palavra in paragrafo.split():
            teste = (atual + " " + palavra).strip()
            if f.size(teste)[0] <= largura:
                atual = teste
            else:
                if atual:
                    linhas.append(atual)
                atual = palavra
        linhas.append(atual)
    return linhas


_cache_ajuste = {}


def ajustar(msg, largura, altura, tam, negrito=False, minimo=13):
    """Escolhe o maior tamanho de fonte (até 'tam') em que o texto cabe na caixa."""
    chave = (msg, largura, altura, tam, negrito, minimo)
    if chave not in _cache_ajuste:
        if len(_cache_ajuste) > 3000:
            _cache_ajuste.clear()
        _cache_ajuste[chave] = _ajustar(msg, largura, altura, tam, negrito, minimo)
    return _cache_ajuste[chave]


def _ajustar(msg, largura, altura, tam, negrito, minimo):
    while True:
        linhas = quebrar_linhas(msg, tam, largura, negrito)
        f = fonte(tam, negrito)
        alto = len(linhas) * f.get_linesize()
        largo = max((f.size(linha)[0] for linha in linhas), default=0)
        if (alto <= altura and largo <= largura) or tam <= minimo:
            return tam, linhas
        tam -= 1


def texto_caixa(surf, msg, rect, tam, cor, negrito=False, centralizar=True):
    """Escreve um texto (com quebra de linha automática) dentro de um retângulo."""
    rect = pygame.Rect(rect)
    tam, linhas = ajustar(str(msg), rect.w, rect.h, tam, negrito)
    alt_linha = fonte(tam, negrito).get_linesize()
    y = rect.centery - len(linhas) * alt_linha // 2 if centralizar else rect.y
    for linha in linhas:
        if centralizar:
            texto(surf, linha, tam, cor, negrito, midtop=(rect.centerx, y))
        else:
            texto(surf, linha, tam, cor, negrito, topleft=(rect.x, y))
        y += alt_linha
    return y


# ---------------------------------------------------------------------------
# Desenhos
# ---------------------------------------------------------------------------
def desenhar_coracao(surf, cx, cy, tam, cheio=True):
    cor = VERMELHO if cheio else CINZA_ESC
    r = tam // 4
    pygame.draw.circle(surf, cor, (cx - r, cy - r // 2), r)
    pygame.draw.circle(surf, cor, (cx + r, cy - r // 2), r)
    pygame.draw.polygon(surf, cor, [(cx - 2 * r, cy - r // 4), (cx + 2 * r, cy - r // 4),
                                    (cx, cy + int(1.7 * r))])


def desenhar_estrela(surf, cx, cy, r, cheia=True):
    pontos = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pontos.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    if cheia:
        pygame.draw.polygon(surf, AMARELO, pontos)
        pygame.draw.polygon(surf, (200, 150, 20), pontos, 2)
    else:
        pygame.draw.polygon(surf, (62, 70, 98), pontos)
        pygame.draw.polygon(surf, (105, 114, 142), pontos, 2)


def desenhar_bomba(surf, cx, cy, r, t=0.0, pavio=1.0):
    """pavio = fração do pavio que ainda resta (1.0 = inteiro)."""
    pygame.draw.circle(surf, (28, 28, 34), (cx, cy), r)
    pygame.draw.circle(surf, (95, 95, 108), (cx - r // 3, cy - r // 3), max(2, r // 4))
    pygame.draw.rect(surf, (60, 60, 72), (cx - r // 4, cy - r - r // 4, r // 2, r // 3 + 2))
    x0, y0 = cx, cy - r - r // 5
    comp = r * 1.4 * max(0.08, pavio)
    fx, fy = int(x0 + comp * 0.55), int(y0 - comp * 0.8)
    pygame.draw.line(surf, (190, 150, 95), (x0, y0), (fx, fy), 3)
    faisca = max(3, r // 4 + int(3 * math.sin(t * 18)))
    pygame.draw.circle(surf, LARANJA, (fx, fy), faisca)
    pygame.draw.circle(surf, AMARELO, (fx, fy), max(1, faisca // 2))


def desenhar_bandeira(surf, x, y, h, cor=VERMELHO):
    pygame.draw.line(surf, (235, 235, 235), (x, y), (x, y - h), 4)
    pygame.draw.polygon(surf, cor, [(x + 2, y - h), (x + h * 0.65, y - h * 0.8), (x + 2, y - h * 0.6)])


def desenhar_jogador(surf, cx, cy, r, capacete=(64, 120, 64)):
    pygame.draw.ellipse(surf, (25, 30, 40), (cx - r, cy + r - 6, 2 * r, r // 2 + 4))
    pygame.draw.circle(surf, (255, 214, 150), (cx, cy), r)
    pygame.draw.circle(surf, capacete, (cx, cy), r, draw_top_left=True, draw_top_right=True)
    pygame.draw.line(surf, escurecer(capacete, 25), (cx - r - 3, cy), (cx + r + 3, cy), 4)
    pygame.draw.circle(surf, (30, 30, 30), (cx - r // 3, cy + r // 3), max(2, r // 8))
    pygame.draw.circle(surf, (30, 30, 30), (cx + r // 3, cy + r // 3), max(2, r // 8))
    pygame.draw.arc(surf, (30, 30, 30), (cx - r // 3, cy + r // 4, 2 * r // 3, r // 2),
                    math.pi + 0.3, 2 * math.pi - 0.3, 2)


def _girar(pontos, cx, cy, ang):
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pontos]


def desenhar_aviao(surf, cx, cy, s, ang=0.0):
    """Avião visto de cima, apontando para a direita quando ang = 0."""
    corpo = [(s, 0), (s * 0.6, -s * 0.12), (-s * 0.8, -s * 0.12), (-s, 0),
             (-s * 0.8, s * 0.12), (s * 0.6, s * 0.12)]
    asa = [(s * 0.15, 0), (-s * 0.25, -s * 0.85), (-s * 0.45, -s * 0.85), (-s * 0.25, 0),
           (-s * 0.45, s * 0.85), (-s * 0.25, s * 0.85)]
    cauda = [(-s * 0.7, 0), (-s * 0.95, -s * 0.35), (-s * 1.05, -s * 0.35), (-s * 0.9, 0),
             (-s * 1.05, s * 0.35), (-s * 0.95, s * 0.35)]
    for forma, cor in ((asa, (200, 205, 215)), (cauda, (200, 205, 215)), (corpo, BRANCO)):
        pygame.draw.polygon(surf, cor, _girar(forma, cx, cy, ang))
    pygame.draw.polygon(surf, (90, 100, 120), _girar(corpo, cx, cy, ang), 1)


def desenhar_foguete(surf, cx, cy, s, t=0.0, chama=True):
    """Foguete apontando para cima; (cx, cy) é o centro."""
    corpo = pygame.Rect(cx - s // 3, cy - s // 2, 2 * s // 3, s)
    if chama:
        tam = s * (0.5 + 0.2 * math.sin(t * 25))
        pygame.draw.polygon(surf, LARANJA, [(cx - s // 4, corpo.bottom), (cx + s // 4, corpo.bottom),
                                            (cx, corpo.bottom + tam)])
        pygame.draw.polygon(surf, AMARELO, [(cx - s // 8, corpo.bottom), (cx + s // 8, corpo.bottom),
                                            (cx, corpo.bottom + tam * 0.6)])
    pygame.draw.polygon(surf, VERMELHO, [(corpo.x, corpo.bottom - s // 4), (corpo.x - s // 4, corpo.bottom + 4),
                                         (corpo.x, corpo.bottom)])
    pygame.draw.polygon(surf, VERMELHO, [(corpo.right, corpo.bottom - s // 4), (corpo.right + s // 4, corpo.bottom + 4),
                                         (corpo.right, corpo.bottom)])
    pygame.draw.rect(surf, (230, 232, 240), corpo, border_radius=4)
    pygame.draw.polygon(surf, VERMELHO, [(corpo.x, corpo.y + 2), (corpo.right, corpo.y + 2), (cx, corpo.y - s // 2)])
    pygame.draw.circle(surf, AZUL, (cx, cy - s // 8), max(3, s // 6))
    pygame.draw.circle(surf, BRANCO, (cx, cy - s // 8), max(3, s // 6), 2)


def desenhar_escudo(surf, cx, cy, tam, ativo):
    cor = AZUL if ativo else CINZA_ESC
    m = tam // 2
    pontos = [(cx - m, cy - m), (cx + m, cy - m), (cx + m, cy), (cx, cy + m + 4), (cx - m, cy)]
    pygame.draw.polygon(surf, cor, pontos)
    pygame.draw.polygon(surf, BRANCO if ativo else (95, 102, 125), pontos, 2)


def desenhar_cadeado(surf, cx, cy, s):
    pygame.draw.arc(surf, CINZA, (cx - s // 3, cy - s // 2, 2 * s // 3, 2 * s // 3), 0, math.pi, 4)
    pygame.draw.rect(surf, CINZA, (cx - s // 2, cy - s // 6, s, s * 2 // 3), border_radius=4)
    pygame.draw.circle(surf, CINZA_ESC, (cx, cy + s // 8), max(2, s // 10))


def desenhar_medalha(surf, cx, cy, r, ativa):
    fita = (200, 70, 70) if ativa else (80, 85, 100)
    pygame.draw.polygon(surf, fita, [(cx - r, cy - 2 * r), (cx - r // 3, cy - 2 * r), (cx, cy - r // 2)])
    pygame.draw.polygon(surf, fita, [(cx + r, cy - 2 * r), (cx + r // 3, cy - 2 * r), (cx, cy - r // 2)])
    pygame.draw.circle(surf, AMARELO if ativa else CINZA_ESC, (cx, cy), r)
    desenhar_estrela(surf, cx, cy, r * 0.6, ativa)


def desenhar_icone(surf, materia_id, cx, cy, r, cor=BRANCO):
    """Ícone de cada matéria, desenhado com formas simples."""
    if materia_id == "mat":
        texto(surf, "x²", int(r * 1.3), cor, True, center=(cx, cy))
    elif materia_id == "port":
        texto(surf, "Aa", int(r * 1.25), cor, True, center=(cx, cy))
    elif materia_id == "hist":  # ampulheta
        w, h = int(r * 0.75), int(r * 0.95)
        pygame.draw.polygon(surf, cor, [(cx - w, cy - h), (cx + w, cy - h), (cx, cy)], 4)
        pygame.draw.polygon(surf, cor, [(cx - w, cy + h), (cx + w, cy + h), (cx, cy)])
        pygame.draw.line(surf, cor, (cx - w - 6, cy - h), (cx + w + 6, cy - h), 5)
        pygame.draw.line(surf, cor, (cx - w - 6, cy + h), (cx + w + 6, cy + h), 5)
    elif materia_id == "geo":  # globo
        pygame.draw.circle(surf, cor, (cx, cy), r, 4)
        pygame.draw.ellipse(surf, cor, (cx - r // 2, cy - r, r, 2 * r), 3)
        pygame.draw.line(surf, cor, (cx - r, cy), (cx + r, cy), 3)
        pygame.draw.line(surf, cor, (cx - int(r * 0.85), cy - r // 2), (cx + int(r * 0.85), cy - r // 2), 2)
        pygame.draw.line(surf, cor, (cx - int(r * 0.85), cy + r // 2), (cx + int(r * 0.85), cy + r // 2), 2)
    elif materia_id == "cien":  # átomo
        for ang in (0, math.pi / 3, -math.pi / 3):
            pontos = [(r * math.cos(a), r * 0.38 * math.sin(a))
                      for a in [i * 2 * math.pi / 36 for i in range(36)]]
            pygame.draw.polygon(surf, cor, _girar(pontos, cx, cy, ang), 3)
        pygame.draw.circle(surf, cor, (cx, cy), max(4, r // 6))


def criar_fundo():
    s = pygame.Surface((LARGURA, ALTURA))
    s.fill(FUNDO)
    for x in range(0, LARGURA, 40):
        for y in range(0, ALTURA, 40):
            pygame.draw.circle(s, (32, 42, 72), (x + 20, y + 20), 2)
    return s


# ---------------------------------------------------------------------------
# Sons (gerados por código; se o computador não tiver áudio, o jogo segue)
# ---------------------------------------------------------------------------
class Sons:
    def __init__(self):
        self.sons = {}
        try:
            info = pygame.mixer.get_init()
            if not info or info[1] != -16:
                return
            self.freq, self.canais = info[0], info[2]
            self.sons["acerto"] = self._notas([660, 990], 0.09)
            self.sons["erro"] = self._explosao(0.55)
            self.sons["erro_leve"] = self._notas([220, 180], 0.1, volume=0.45)
            self.sons["clique"] = self._notas([520], 0.04, volume=0.25)
            self.sons["virar"] = self._notas([800], 0.03, volume=0.2)
            self.sons["vitoria"] = self._notas([523, 659, 784, 1047], 0.13)
            self.sons["derrota"] = self._notas([392, 330, 262], 0.2)
        except Exception:
            self.sons = {}

    def _som(self, amostras):
        dados = array("h")
        for s in amostras:
            v = int(max(-1.0, min(1.0, s)) * 32767 * 0.45)
            for _ in range(self.canais):
                dados.append(v)
        return pygame.mixer.Sound(buffer=dados.tobytes())

    def _notas(self, freqs, dur, volume=0.6):
        amostras = []
        n = int(self.freq * dur)
        for f in freqs:
            for i in range(n):
                env = min(1.0, i / 150) * (1 - i / n)
                onda = math.sin(2 * math.pi * f * i / self.freq)
                amostras.append(volume * env * (0.7 * onda + 0.3 * (1 if onda > 0 else -1)))
        return self._som(amostras)

    def _explosao(self, dur):
        amostras, y = [], 0.0
        n = int(self.freq * dur)
        for i in range(n):
            y = y * 0.9 + random.uniform(-1, 1) * 0.1
            amostras.append(3.5 * y * (1 - i / n) ** 2)
        return self._som(amostras)

    def tocar(self, nome):
        som = self.sons.get(nome)
        if som:
            som.play()


# ---------------------------------------------------------------------------
# Botão e cena base
# ---------------------------------------------------------------------------
class Botao:
    def __init__(self, rect, rotulo, cor=AZUL, tam=24, ativo=True):
        self.rect = pygame.Rect(rect)
        self.rotulo = rotulo
        self.cor = cor
        self.tam = tam
        self.ativo = ativo

    def desenhar(self, surf):
        cor = self.cor if self.ativo else (88, 94, 112)
        if self.ativo and self.rect.collidepoint(pygame.mouse.get_pos()):
            cor = clarear(cor, 28)
        pygame.draw.rect(surf, escurecer(cor, 55), self.rect.move(0, 4), border_radius=12)
        pygame.draw.rect(surf, cor, self.rect, border_radius=12)
        texto_caixa(surf, self.rotulo, self.rect.inflate(-18, -8), self.tam,
                    BRANCO if self.ativo else (165, 170, 185), True)

    def clicou(self, e):
        return (self.ativo and e.type == pygame.MOUSEBUTTONDOWN and e.button == 1
                and self.rect.collidepoint(e.pos))


def enter_pressionado(e):
    return e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)


def esc_pressionado(e):
    return e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE


class Cena:
    def __init__(self, app):
        self.app = app
        self.t = 0.0

    def evento(self, e):
        pass

    def atualizar(self, dt):
        self.t += dt

    def desenhar(self, tela):
        pass
