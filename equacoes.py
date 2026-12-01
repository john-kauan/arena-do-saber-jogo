# -*- coding: utf-8 -*-
"""
equacoes.py — Gerador de equações aleatórias.

Ideia central: a equação é montada "de trás para frente".
Primeiro sorteamos a RESPOSTA (sempre um número inteiro) e depois
construímos a equação a partir dela. Assim nunca aparece uma conta
com resultado quebrado.

As alternativas erradas não são aleatórias: elas imitam ERROS COMUNS
dos alunos (trocar o sinal, esquecer de dividir, dar só uma raiz...).
"""
import random
from dataclasses import dataclass


@dataclass
class Questao:
    enunciado: str        # ex.: "3x - 4 = 11"
    alternativas: list    # 4 textos, ex.: ["x = 5", "x = 7", ...]
    indice_correto: int   # posição da alternativa certa
    passos: list          # resolução passo a passo (mostrada no feedback)
    dica: str             # estratégia (mostrada quando o aluno pede dica)
    tipo: str             # "linear" (1º grau) ou "quadratica" (2º grau)
    raizes: tuple         # resposta numérica (usada nos testes)


# ---------------------------------------------------------------------------
# Formatação de expressões
# ---------------------------------------------------------------------------
def termo(c, var="x", primeiro=False):
    """Formata um termo: termo(-1,'x') -> '-x'; termo(3,'x') -> ' + 3x'."""
    if c == 0:
        return ""
    corpo = var if (var and abs(c) == 1) else f"{abs(c)}{var}"
    if primeiro:
        return ("-" if c < 0 else "") + corpo
    return (" - " if c < 0 else " + ") + corpo


def expressao(*termos):
    """expressao((3,'x²'), (-2,'x'), (1,'')) -> '3x² - 2x + 1'."""
    partes = []
    for c, v in termos:
        if c != 0:
            partes.append(termo(c, v, primeiro=not partes))
    return "".join(partes) or "0"


def par(n):
    """Coloca número negativo entre parênteses: -3 -> '(-3)'."""
    return f"({n})" if n < 0 else str(n)


def div_exata(a, b):
    """Divisão só quando o resultado é inteiro (senão None)."""
    if b != 0 and a % b == 0:
        return a // b
    return None


def fmt_linear(x):
    return f"x = {x}"


def normalizar(raizes):
    return tuple(sorted(set(raizes)))


def fmt_raizes(raizes):
    r = normalizar(raizes)
    if len(r) == 1:
        return f"x = {r[0]}"
    return f"x = {r[0]} ou x = {r[1]}"


# ---------------------------------------------------------------------------
# Montagem das 4 alternativas
# ---------------------------------------------------------------------------
def _montar_alternativas(correta, erros_comuns, extras, formatar):
    """Junta a resposta certa com 3 erradas (priorizando erros comuns)."""
    erros = [e for e in erros_comuns if e is not None]
    random.shuffle(erros)
    random.shuffle(extras)
    escolhidas, vistas = [], {correta}
    for e in erros + extras:
        if e not in vistas:
            vistas.add(e)
            escolhidas.append(e)
        if len(escolhidas) == 3:
            break
    opcoes = [correta] + escolhidas
    random.shuffle(opcoes)
    return [formatar(o) for o in opcoes], opcoes.index(correta)


def _questao_linear(enunciado, x, passos, dica, erros):
    extras = [x + d for d in (-3, -2, -1, 1, 2, 3)] + [-x, 2 * x]
    alts, idx = _montar_alternativas(x, erros, extras, fmt_linear)
    return Questao(enunciado, alts, idx, passos, dica, "linear", (x,))


def _questao_quadratica(enunciado, raizes, passos, dica, erros):
    correta = normalizar(raizes)
    erros = [normalizar(e) for e in erros if e is not None]
    extras = []
    for _ in range(30):
        extras.append(normalizar([v + random.choice((-2, -1, 1, 2)) for v in correta]))
    alts, idx = _montar_alternativas(correta, erros, extras, fmt_raizes)
    return Questao(enunciado, alts, idx, passos, dica, "quadratica", correta)


# ---------------------------------------------------------------------------
# Geradores por fase
# ---------------------------------------------------------------------------
def _fase1():
    """x + a = b  ou  x - a = b (só números positivos)."""
    if random.random() < 0.5:
        x = random.randint(1, 20)
        a = random.randint(1, 15)
        b = x + a
        enun = f"x + {a} = {b}"
        passos = [f"x = {b} - {a}     (o +{a} muda de lado e vira -{a})", f"x = {x}"]
        erros = [b + a, b, a]
    else:
        a = random.randint(1, 12)
        x = random.randint(a, a + 15)
        b = x - a
        enun = f"x - {a} = {b}"
        passos = [f"x = {b} + {a}     (o -{a} muda de lado e vira +{a})", f"x = {x}"]
        erros = [b - a, b, a]
    dica = "Passe o número para o outro lado do sinal de = trocando o sinal dele."
    return _questao_linear(enun, x, passos, dica, erros)


def _passos_ax_b(a, b, c, x):
    """Passos para resolver ax + b = c."""
    sinal = "-" if b > 0 else "+"
    return [
        f"{expressao((a, 'x'))} = {c} {sinal} {abs(b)}     (o {b:+d} muda de lado)",
        f"{expressao((a, 'x'))} = {c - b}",
        f"x = {c - b} / {par(a)}",
        f"x = {x}",
    ]


def _fase2():
    """ax + b = c com coeficiente positivo."""
    a = random.randint(2, 9)
    x = random.randint(1, 12)
    b = random.randint(1, 20) * random.choice((1, -1))
    c = a * x + b
    enun = f"{expressao((a, 'x'), (b, ''))} = {c}"
    dica = "Primeiro passe o número solto para o outro lado; depois divida pelo número que multiplica o x."
    erros = [div_exata(c + b, a), c - b, div_exata(c, a), -x]
    return _questao_linear(enun, x, _passos_ax_b(a, b, c, x), dica, erros)


def _fase3():
    """ax + b = c com números negativos."""
    a = random.randint(2, 9) * random.choice((1, -1))
    x = random.choice([v for v in range(-10, 11) if v != 0])
    b = random.choice([v for v in range(-20, 21) if v != 0])
    c = a * x + b
    enun = f"{expressao((a, 'x'), (b, ''))} = {c}"
    dica = "Passe o número solto para o outro lado e divida pelo coeficiente do x. Cuidado com os sinais!"
    erros = [-x, div_exata(c + b, a), c - b, div_exata(c, a)]
    return _questao_linear(enun, x, _passos_ax_b(a, b, c, x), dica, erros)


def _fase4():
    """ax + b = cx + d (x nos dois lados)."""
    a, c = random.sample(range(2, 10), 2)
    x = random.choice([v for v in range(-10, 11) if v != 0])
    b = random.choice([v for v in range(-15, 16) if v != 0])
    d = (a - c) * x + b
    enun = f"{expressao((a, 'x'), (b, ''))} = {expressao((c, 'x'), (d, ''))}"
    sinal = "-" if b > 0 else "+"
    passos = [
        f"{a}x - {c}x = {d} {sinal} {abs(b)}     (x de um lado, números do outro)",
        f"{expressao((a - c, 'x'))} = {d - b}",
        f"x = {d - b} / {par(a - c)}",
        f"x = {x}",
    ]
    if a - c == 1:  # "x = 7 / 1" é desnecessário
        passos = [passos[0], passos[1]]
    dica = "Junte todos os termos com x de um lado e todos os números do outro (trocando o sinal de quem muda de lado)."
    erros = [div_exata(d + b, a - c), div_exata(d - b, a + c), -x, div_exata(d - b, a)]
    return _questao_linear(enun, x, passos, dica, erros)


def _fase5():
    """2º grau incompleta: x² = k, ax² = k ou ax² + bx = 0."""
    tipo = random.choice(("quadrado", "coeficiente", "evidencia"))
    if tipo == "quadrado":
        r = random.randint(2, 12)
        k = r * r
        enun = f"x² = {k}" if random.random() < 0.5 else f"x² - {k} = 0"
        raizes = (-r, r)
        passos = [f"x² = {k}", f"x = ± √{k}", f"x = ± {r}", fmt_raizes(raizes)]
        dica = "Tire a raiz quadrada dos dois lados. Lembre: existe uma raiz positiva E uma negativa!"
        erros = [(r,), (-r,), (-(r + 1), r + 1), (-(r - 1), r - 1)]
    elif tipo == "coeficiente":
        a = random.randint(2, 5)
        r = random.randint(1, 8)
        k = a * r * r
        enun = f"{a}x² = {k}"
        raizes = (-r, r)
        passos = [f"x² = {k} / {a}", f"x² = {r * r}", f"x = ± √{r * r}", fmt_raizes(raizes)]
        dica = "Divida pelo número que multiplica o x²; depois tire a raiz quadrada (positiva e negativa)."
        erros = [(r,), (-r * r, r * r), (-(r + 1), r + 1), (-r,)]
    else:
        a = random.randint(1, 4)
        r = random.choice([v for v in range(-9, 10) if v != 0])
        b = -a * r
        enun = f"{expressao((a, 'x²'), (b, 'x'))} = 0"
        dentro = expressao((a, "x"), (b, ""))
        raizes = (0, r)
        passos = [
            f"x · ({dentro}) = 0     (x em evidência)",
            f"x = 0   ou   {dentro} = 0",
            f"{expressao((a, 'x'))} = {-b}   →   x = {r}",
            fmt_raizes(raizes),
        ]
        dica = "Coloque o x em evidência: x · (...) = 0. Uma das raízes é sempre zero!"
        erros = [(r,), (0, -r), (-r,), (0, b)]
    return _questao_quadratica(enun, raizes, passos, dica, erros)


def _fase6():
    """2º grau completa ax² + bx + c = 0 com raízes inteiras (Bhaskara)."""
    a = random.choice((1, 1, 1, 2))
    limite = 9 if a == 1 else 5
    while True:
        r1 = random.randint(-limite, limite)
        r2 = random.randint(-limite, limite)
        if r1 != r2 and r1 != 0 and r2 != 0 and r1 + r2 != 0:
            break
    b = -a * (r1 + r2)
    c = a * r1 * r2
    delta = b * b - 4 * a * c
    raiz_delta = a * abs(r1 - r2)
    enun = f"{expressao((a, 'x²'), (b, 'x'), (c, ''))} = 0"
    passos = [
        f"a = {a},   b = {b},   c = {c}",
        f"Δ = b² - 4·a·c = {par(b)}² - 4·{a}·{par(c)} = {delta}",
        f"√Δ = √{delta} = {raiz_delta}",
        f"x = (-b ± √Δ) / 2a = ({-b} ± {raiz_delta}) / {2 * a}",
        fmt_raizes((r1, r2)),
    ]
    dica = "Use Bhaskara: calcule Δ = b² - 4ac e depois x = (-b ± √Δ) / 2a."
    erros = [(-r1, -r2), (r1,), (r2,), (r1, -r2), (-r1, r2)]
    return _questao_quadratica(enun, (r1, r2), passos, dica, erros)


GERADORES = {1: _fase1, 2: _fase2, 3: _fase3, 4: _fase4, 5: _fase5, 6: _fase6}


def gerar_questao(nivel):
    """Gera uma questão aleatória para a fase informada (1 a 7)."""
    if nivel == 7:  # fase final: mistura das fases 3 a 6
        nivel = random.choice((3, 4, 5, 6))
    return GERADORES[nivel]()
