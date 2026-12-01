# -*- coding: utf-8 -*-
"""
conteudo/matematica.py — Geradores de conteúdo de Matemática (9º ano).

Aqui nada é fixo: as afirmações e os pares são SORTEADOS a cada partida,
sempre calculados pelo próprio programa (por isso nunca estão errados).
As afirmações falsas imitam erros comuns dos alunos.
"""
import random
from fractions import Fraction

_SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def sup(n):
    """Expoente: sup(3) -> '³', sup(-2) -> '⁻²'."""
    return str(n).translate(_SUP)


def num(x):
    """Formata número no padrão brasileiro: 4500 -> '4.500'; 0.25 -> '0,25'."""
    if isinstance(x, Fraction):
        x = x.numerator / x.denominator if x.denominator != 1 else x.numerator
    if isinstance(x, float) and x.is_integer():
        x = int(x)
    if isinstance(x, int):
        return f"{x:,}".replace(",", ".")
    s = f"{x:.6f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")


def _vf(verdadeira, texto_v, texto_f, explicacao):
    return (texto_v, True, explicacao) if verdadeira else (texto_f, False, explicacao)


def _par(n):
    return f"({n})" if n < 0 else str(n)


# ---------------------------------------------------------------------------
# Cálculo Relâmpago: afirmações de verdadeiro ou falso
# ---------------------------------------------------------------------------
def _multiplicacao():
    a, b = random.randint(3, 12), random.randint(3, 12)
    errado = a * b + random.choice((-a, a, -2, 2, -1, 1))
    return _vf(random.random() < 0.5, f"{a} × {b} = {a * b}", f"{a} × {b} = {errado}",
               f"{a} × {b} = {a * b}.")


def _divisao():
    b, q = random.randint(3, 12), random.randint(3, 12)
    a = b * q
    return _vf(random.random() < 0.5, f"{a} ÷ {b} = {q}", f"{a} ÷ {b} = {q + random.choice((-1, 1, 2))}",
               f"{a} ÷ {b} = {q}, porque {b} × {q} = {a}.")


def _potencia():
    base, exp = random.choice([(2, 3), (2, 4), (2, 5), (3, 2), (3, 3), (4, 2), (4, 3), (5, 2), (5, 3), (10, 3), (6, 2)])
    r = base ** exp
    errado = base * exp if base * exp != r else r + base
    fatores = " × ".join([str(base)] * exp)
    return _vf(random.random() < 0.5, f"{base}{sup(exp)} = {num(r)}", f"{base}{sup(exp)} = {num(errado)}",
               f"{base}{sup(exp)} = {fatores} = {num(r)}. Cuidado: potência não é base × expoente!")


def _raiz():
    r = random.randint(2, 15)
    errado = random.choice([v for v in (r + 1, r - 1, r * r // 2) if v != r])
    return _vf(random.random() < 0.5, f"√{r * r} = {r}", f"√{r * r} = {errado}",
               f"√{r * r} = {r}, porque {r}² = {r * r}.")


def _negativo_quadrado():
    a = random.randint(2, 9)
    caso = random.random()
    if caso < 0.5:  # (-a)²
        return _vf(random.random() < 0.5, f"({-a})² = {a * a}", f"({-a})² = {-a * a}",
                   f"({-a})² = ({-a}) × ({-a}) = +{a * a}. Menos vezes menos dá mais.")
    return _vf(random.random() < 0.5, f"-{a}² = {-a * a}", f"-{a}² = {a * a}",
               f"Sem parênteses, só o {a} é elevado ao quadrado: -{a}² = -({a}²) = {-a * a}.")


def _porcentagem():
    p = random.choice((10, 20, 25, 50, 75))
    v = random.choice((40, 60, 80, 120, 200, 240, 400))
    r = v * p // 100
    errado = random.choice([r + 10, r - 5 if r > 5 else r + 5, v * p // 10])
    return _vf(random.random() < 0.5, f"{p}% de {v} = {r}", f"{p}% de {v} = {errado}",
               f"{p}% de {v} = {p}/100 × {v} = {r}.")


def _soma_inteiros():
    a = random.randint(-15, -2)
    b = random.randint(2, 15)
    r = a + b
    errado = random.choice([-r, a - b]) if -r != r else a - b
    return _vf(random.random() < 0.5, f"{a} + {b} = {r}", f"{a} + {b} = {errado}",
               f"{a} + {b} = {r}. Sinais diferentes: subtrai e fica com o sinal do maior em módulo.")


def _expoente_negativo():
    base, exp = random.choice([(2, 2), (2, 3), (3, 2), (5, 2), (10, 2), (10, 3), (4, 2)])
    r = base ** exp
    errado = random.choice([f"-{r}", f"{-base * exp}"])
    return _vf(random.random() < 0.5, f"{base}{sup(-exp)} = 1/{r}", f"{base}{sup(-exp)} = {errado}",
               f"Expoente negativo inverte a base: {base}{sup(-exp)} = 1/{base}{sup(exp)} = 1/{r}.")


def _produto_potencias():
    b = random.choice((2, 3, 5, 7))
    m, n = random.choice([(m, n) for m in range(2, 7) for n in range(2, 7) if (m, n) != (2, 2)])
    return _vf(random.random() < 0.5, f"{b}{sup(m)} · {b}{sup(n)} = {b}{sup(m + n)}",
               f"{b}{sup(m)} · {b}{sup(n)} = {b}{sup(m * n)}",
               f"Multiplicação de mesma base: conserva a base e SOMA os expoentes ({m} + {n} = {m + n}).")


def _potencia_de_potencia():
    b = random.choice((2, 3, 5))
    m, n = random.randint(2, 4), random.randint(2, 4)
    errado = m + n if m + n != m * n else m * n + 1
    return _vf(random.random() < 0.5, f"({b}{sup(m)}){sup(n)} = {b}{sup(m * n)}",
               f"({b}{sup(m)}){sup(n)} = {b}{sup(errado)}",
               f"Potência de potência: MULTIPLICA os expoentes ({m} × {n} = {m * n}).")


def _notacao_cientifica():
    mant = random.choice((1.5, 2.5, 3.2, 4.5, 6.8, 7.1, 9.3))
    exp = random.randint(2, 4)
    valor = round(mant * 10 ** exp)
    errado = random.choice([valor // 10, valor * 10])
    return _vf(random.random() < 0.5, f"{num(mant)} × 10{sup(exp)} = {num(valor)}",
               f"{num(mant)} × 10{sup(exp)} = {num(errado)}",
               f"Multiplicar por 10{sup(exp)} desloca a vírgula {exp} casas para a direita: {num(valor)}.")


def _expoente_zero():
    b = random.randint(2, 50)
    return _vf(random.random() < 0.5, f"{b}⁰ = 1", f"{b}⁰ = 0",
               "Todo número diferente de zero elevado a zero é igual a 1.")


def _raiz_aproximada():
    n = random.randint(3, 11)
    x = random.randint(n * n + 1, (n + 1) ** 2 - 1)
    errado = random.choice((n - 1, n + 1))
    return _vf(random.random() < 0.5, f"√{x} está entre {n} e {n + 1}", f"√{x} está entre {errado} e {errado + 1}",
               f"{n}² = {n * n} e {n + 1}² = {(n + 1) ** 2}. Como {x} está entre eles, √{x} fica entre {n} e {n + 1}.")


def _solucao_equacao():
    a, x = random.randint(2, 7), random.randint(-6, 9)
    b = random.randint(-10, 10)
    c = a * x + b
    sinal = "+" if b >= 0 else "-"
    eq = f"{a}x {sinal} {abs(b)} = {c}"
    errado = x + random.choice((-2, -1, 1, 2))
    return _vf(random.random() < 0.5, f"x = {x} é solução de {eq}", f"x = {errado} é solução de {eq}",
               f"Substituindo x = {x}: {a}·{_par(x)} {sinal} {abs(b)} = {c}. Só x = {x} satisfaz a equação.")


_GERADORES_VF = {
    1: [_multiplicacao, _divisao, _potencia, _multiplicacao, _potencia, _expoente_zero],
    2: [_raiz, _negativo_quadrado, _porcentagem, _soma_inteiros, _raiz, _porcentagem],
    3: [_expoente_negativo, _produto_potencias, _potencia_de_potencia, _notacao_cientifica,
        _raiz_aproximada, _solucao_equacao],
}


def relampago(nivel, quantidade=60):
    """Lista de afirmações (frase, verdadeira?, explicação) sorteadas na hora."""
    itens, vistos = [], set()
    while len(itens) < quantidade:
        item = random.choice(_GERADORES_VF[nivel])()
        if item[0] not in vistos:
            vistos.add(item[0])
            itens.append(item)
    return itens


# ---------------------------------------------------------------------------
# Memória Numérica: pares (expressão, valor, valor numérico p/ evitar repetição)
# ---------------------------------------------------------------------------
def memoria(nivel):
    pares = []
    if nivel == 1:
        for b, e in [(2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (3, 2), (3, 3), (3, 4), (4, 3), (5, 2),
                     (5, 3), (6, 2), (7, 2), (9, 2), (10, 2), (10, 3), (11, 2), (12, 2)]:
            pares.append((f"{b}{sup(e)}", num(b ** e), b ** e))
    elif nivel == 2:
        for r in range(2, 16):
            pares.append((f"√{r * r}", str(r), r))
        for a, e in [(-2, 3), (-3, 2), (-1, 5), (-5, 2), (-4, 3), (-2, 4)]:
            pares.append((f"({a}){sup(e)}", num(a ** e), a ** e))
    else:
        for f in ["1/2", "1/4", "3/4", "1/5", "2/5", "3/5", "4/5", "1/10", "3/10", "9/10", "1/8"]:
            v = Fraction(f)
            pct = v * 100
            pares.append((f, (num(pct) + "%"), v))
        for m, e in [(3, 2), (2.5, 3), (1.2, 4), (5, -2), (4, -1), (7, -3)]:
            v = Fraction(str(m)) * Fraction(10) ** e
            pares.append((f"{num(m)} × 10{sup(e)}", num(float(v)), v))
    return pares
