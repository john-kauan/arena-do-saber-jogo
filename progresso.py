# -*- coding: utf-8 -*-
"""
motor/progresso.py — Salva o progresso de cada aluno (XP, estrelas, medalhas)
no arquivo progresso.json, ao lado do jogo. Também define patentes e conquistas.
"""
import json
import os
import sys

import catalogo

if getattr(sys, "frozen", False):  # rodando como .exe (PyInstaller)
    _PASTA = os.path.dirname(sys.executable)
else:
    _PASTA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQUIVO = os.path.join(_PASTA, "progresso.json")

# (XP mínimo, nome da patente)
PATENTES = [(0, "Novato"), (300, "Aprendiz"), (1000, "Explorador"), (2500, "Estudioso"),
            (4500, "Especialista"), (7000, "Sábio"), (10000, "Mestre"), (14000, "Gênio")]

CONQUISTAS = {
    "primeiro_passo": ("Primeiro passo", "Conclua qualquer nível"),
    "nota_maxima": ("Nota máxima", "Conclua um nível com 3 estrelas"),
    "em_chamas": ("Em chamas!", "Acerte 5 seguidas"),
    "sem_ajuda": ("Sem ajuda", "Conclua um nível sem usar dicas"),
    "explorador": ("Explorador", "Conclua um nível em cada matéria"),
}
for _m in catalogo.MATERIAS:
    CONQUISTAS["mestre_" + _m["id"]] = (f"Mestre em {_m['nome']}",
                                        f"Vença o nível final dos 3 jogos de {_m['nome']}")
CONQUISTAS["colecionador"] = ("Colecionador", "Junte 30 estrelas")
CONQUISTAS["lenda"] = ("Lenda da escola", "Junte 100 estrelas")


def carregar():
    try:
        with open(ARQUIVO, encoding="utf-8") as f:
            dados = json.load(f)
    except (OSError, ValueError):
        dados = {}
    dados.setdefault("jogadores", {})
    dados.setdefault("ultimo", "")
    return dados


def salvar(dados):
    try:
        with open(ARQUIVO, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
    except OSError:
        pass  # sem permissão de escrita: o jogo continua funcionando


def perfil(dados, nome):
    return dados["jogadores"].setdefault(nome, {"xp": 0, "estrelas": {}, "conquistas": [], "partidas": 0})


def estrelas(p, jogo_id, nivel):
    return p["estrelas"].get(f"{jogo_id}:{nivel}", 0)


def nivel_liberado(p, jogo_id, nivel):
    return nivel == 1 or estrelas(p, jogo_id, nivel - 1) > 0


def estrelas_jogo(p, jogo):
    n = len(jogo["niveis"])
    return sum(estrelas(p, jogo["id"], i) for i in range(1, n + 1)), 3 * n


def estrelas_materia(p, materia):
    feitas = maximo = 0
    for j in materia["jogos"]:
        a, b = estrelas_jogo(p, j)
        feitas += a
        maximo += b
    return feitas, maximo


def total_estrelas(p):
    return sum(p["estrelas"].values())


def patente(p):
    nome = PATENTES[0][1]
    for minimo, n in PATENTES:
        if p["xp"] >= minimo:
            nome = n
    return nome


def proxima_patente(p):
    """(nome, xp_da_atual, xp_da_proxima) ou None se já é a última."""
    for i, (minimo, nome) in enumerate(PATENTES):
        if p["xp"] < minimo:
            return nome, PATENTES[i - 1][0], minimo
    return None


def registrar_partida(dados, nome, jogo, nivel, venceu, n_estrelas, pontos, stats):
    """Atualiza o perfil e devolve (novas_conquistas, nova_patente_ou_None)."""
    p = perfil(dados, nome)
    antes = patente(p)
    p["xp"] += pontos
    p["partidas"] += 1
    if venceu:
        chave = f"{jogo['id']}:{nivel}"
        p["estrelas"][chave] = max(n_estrelas, p["estrelas"].get(chave, 0))

    ganhou = set()
    if venceu:
        ganhou.add("primeiro_passo")
        if n_estrelas == 3:
            ganhou.add("nota_maxima")
        if stats.get("dicas", 0) == 0 and jogo["mecanica"] in catalogo.MECANICAS_COM_DICA:
            ganhou.add("sem_ajuda")
    if stats.get("maior_combo", 0) >= 5:
        ganhou.add("em_chamas")
    if all(estrelas_materia(p, m)[0] > 0 for m in catalogo.MATERIAS):
        ganhou.add("explorador")
    for m in catalogo.MATERIAS:
        if all(estrelas(p, j["id"], len(j["niveis"])) > 0 for j in m["jogos"]):
            ganhou.add("mestre_" + m["id"])
    if total_estrelas(p) >= 30:
        ganhou.add("colecionador")
    if total_estrelas(p) >= 100:
        ganhou.add("lenda")

    novas = []
    for chave in CONQUISTAS:
        if chave in ganhou and chave not in p["conquistas"]:
            p["conquistas"].append(chave)
            novas.append(CONQUISTAS[chave])
    depois = patente(p)
    return novas, (depois if depois != antes else None)


def ranking(dados, limite=10):
    lista = list(dados["jogadores"].items())
    lista.sort(key=lambda item: item[1]["xp"], reverse=True)
    return lista[:limite]
