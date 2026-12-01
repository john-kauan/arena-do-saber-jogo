# -*- coding: utf-8 -*-
"""
niveis.py — Configuração das 7 fases (dificuldade gradual).

Cada fase define:
  - patente:  título que o aluno recebe ao concluir a fase
  - tamanho:  o campo minado é uma grade tamanho x tamanho
  - tempo:    segundos por pergunta (None = sem cronômetro)
  - pontos:   pontos base por bomba desarmada
"""

NIVEIS = [
    dict(numero=1, patente="Recruta", descricao="Equação do 1º grau direta",
         exemplo="x + 7 = 12", tamanho=4, tempo=None, pontos=10),
    dict(numero=2, patente="Soldado", descricao="1º grau com coeficiente",
         exemplo="3x - 4 = 11", tamanho=4, tempo=None, pontos=15),
    dict(numero=3, patente="Cabo", descricao="1º grau com números negativos",
         exemplo="-2x + 5 = 13", tamanho=5, tempo=None, pontos=20),
    dict(numero=4, patente="Sargento", descricao="1º grau com x nos dois lados",
         exemplo="5x - 3 = 2x + 9", tamanho=5, tempo=None, pontos=25),
    dict(numero=5, patente="Tenente", descricao="2º grau incompleta",
         exemplo="x² = 49   ou   x² - 5x = 0", tamanho=5, tempo=None, pontos=30),
    dict(numero=6, patente="Capitão", descricao="2º grau completa (Bhaskara)",
         exemplo="x² - 5x + 6 = 0", tamanho=6, tempo=None, pontos=40),
    dict(numero=7, patente="Comandante", descricao="Desafio misto com cronômetro",
         exemplo="todas as anteriores, 45 s por bomba", tamanho=6, tempo=45, pontos=50),
]

PATENTE_INICIAL = "Novato"


def nivel_info(numero):
    """Retorna o dicionário de configuração da fase (1 a 7)."""
    return NIVEIS[numero - 1]
