# -*- coding: utf-8 -*-
"""
catalogo.py — Lista de matérias e jogos da plataforma.

Para criar um jogo novo reaproveitando uma mecânica existente, basta copiar
um bloco de jogo abaixo, mudar o 'id', o título e a fonte de 'dados'.

Mecânicas disponíveis:
  campo      -> Campo Minado (equações geradas)
  trilha     -> Trilha de perguntas de múltipla escolha (temas: montanha, mundo, foguete, historia)
  relampago  -> Verdadeiro ou Falso contra o relógio
  memoria    -> Jogo da memória (pares)
  forca      -> Palavra Secreta (descobrir a palavra letra por letra)
  linha      -> Linha do Tempo (ordenar fatos)
"""
from motor.ui import AZUL, VERDE, LARANJA, ROXO, ROSA, CIANO, VERMELHO
from conteudo import matematica, portugues, historia, geografia, ciencias
from conteudo.niveis_campo import NIVEIS as NIVEIS_CAMPO


def _niveis(*itens):
    return [dict(nome=n, descricao=d) for n, d in itens]


MATERIAS = [
    dict(id="mat", nome="Matemática", cor=AZUL, jogos=[
        dict(id="mat_campo", titulo="Campo Minado das Equações", mecanica="campo",
             descricao="Atravesse o campo minado resolvendo equações do 1º e do 2º grau.",
             niveis=[dict(nome=n["patente"], descricao=f"{n['descricao']} (ex.: {n['exemplo']})")
                     for n in NIVEIS_CAMPO]),
        dict(id="mat_relampago", titulo="Cálculo Relâmpago", mecanica="relampago",
             descricao="Verdadeiro ou falso contra o relógio: potências, raízes, porcentagens e mais.",
             niveis=_niveis(("Aquecimento", "Tabuada, divisão e potências"),
                            ("Turbo", "Raízes, números negativos e porcentagem"),
                            ("Supersônico", "Propriedades das potências, notação científica e equações")),
             dados=matematica.relampago),
        dict(id="mat_memoria", titulo="Memória Numérica", mecanica="memoria",
             descricao="Encontre os pares: cada expressão com o seu resultado.",
             niveis=_niveis(("Potências", "Potência e resultado (ex.: 2⁵ e 32)"),
                            ("Raízes e negativos", "Raízes quadradas e potências de negativos"),
                            ("Frações e notação", "Fração ↔ porcentagem e notação científica")),
             dados=matematica.memoria),
    ]),
    dict(id="port", nome="Português", cor=ROSA, jogos=[
        dict(id="port_escalada", titulo="Escalada das Palavras", mecanica="trilha", tema="montanha",
             descricao="Suba a montanha respondendo questões de gramática.",
             niveis=_niveis(("Base da montanha", "Acentuação, crase e ortografia"),
                            ("Meio da subida", "Classes de palavras, concordância e regência"),
                            ("Pico", "Período composto e figuras de linguagem")),
             dados=lambda n: portugues.MC[n]),
        dict(id="port_forca", titulo="Palavra Secreta", mecanica="forca",
             descricao="Descubra o termo da gramática pela dica, antes que o pavio acabe!",
             niveis=_niveis(("Classes de palavras", "Substantivo, verbo, advérbio..."),
                            ("Termos da oração", "Sujeito, predicado, aposto..."),
                            ("Figuras e textos", "Metáfora, ironia, crônica...")),
             dados=lambda n: portugues.FORCA[n]),
        dict(id="port_certo", titulo="Certo ou Errado?", mecanica="relampago",
             descricao="A frase segue a norma-padrão? Responda rápido!",
             niveis=_niveis(("Ortografia", "Acentuação e escrita das palavras"),
                            ("Concordância e regência", "Crase, concordância e regência"),
                            ("Orações e figuras", "Período composto e figuras de linguagem")),
             dados=lambda n: portugues.VF[n]),
    ]),
    dict(id="hist", nome="História", cor=LARANJA, jogos=[
        dict(id="hist_linha", titulo="Máquina do Tempo", mecanica="linha",
             descricao="Coloque os acontecimentos na ordem certa, do mais antigo ao mais recente.",
             niveis=_niveis(("Décadas", "4 fatos bem distantes no tempo"),
                            ("Anos", "5 fatos mais próximos entre si"),
                            ("Precisão", "6 fatos com poucos anos de diferença")),
             dados=lambda n: historia.EVENTOS),
        dict(id="hist_detetive", titulo="Detetive da História", mecanica="trilha", tema="historia",
             descricao="Siga as pistas pelo mapa do tesouro respondendo sobre o século XX.",
             niveis=_niveis(("Brasil República", "De 1889 ao fim da Era Vargas"),
                            ("Guerras mundiais", "1ª e 2ª Guerras e totalitarismos"),
                            ("Guerra Fria e Brasil", "Ditadura militar e redemocratização")),
             dados=lambda n: historia.MC[n]),
        dict(id="hist_memoria", titulo="Memória Histórica", mecanica="memoria",
             descricao="Ligue cada personagem ou data ao seu acontecimento.",
             niveis=_niveis(("Personagens do Brasil", "Quem fez o quê na história do Brasil"),
                            ("Personagens do mundo", "Líderes e figuras do século XX"),
                            ("Datas", "Cada ano com o seu acontecimento")),
             dados=lambda n: historia.PARES[n]),
    ]),
    dict(id="geo", nome="Geografia", cor=VERDE, jogos=[
        dict(id="geo_volta", titulo="Volta ao Mundo", mecanica="trilha", tema="mundo",
             descricao="Viaje de avião por várias cidades acertando as perguntas.",
             niveis=_niveis(("Mundo globalizado", "Globalização, blocos e IDH"),
                            ("Europa e Ásia", "Países, relevo, clima e economia"),
                            ("África, Oceania e polos", "Desertos, rios, povos e Antártida")),
             dados=lambda n: geografia.MC[n]),
        dict(id="geo_capitais", titulo="Memória das Capitais", mecanica="memoria",
             descricao="Encontre o par de cada país com a sua capital.",
             niveis=_niveis(("Américas", "Países do continente americano"),
                            ("Europa", "Países europeus"),
                            ("Ásia, África e Oceania", "Outros continentes")),
             dados=lambda n: geografia.CAPITAIS[n]),
        dict(id="geo_relampago", titulo="Geo Relâmpago", mecanica="relampago",
             descricao="Verdadeiro ou falso sobre o planeta, contra o relógio.",
             niveis=_niveis(("Conceitos", "Coordenadas, movimentos e globalização"),
                            ("Europa e Ásia", "Afirmações sobre os dois continentes"),
                            ("África e Oceania", "Afirmações sobre África, Oceania e polos")),
             dados=lambda n: geografia.VF[n]),
    ]),
    dict(id="cien", nome="Ciências", cor=CIANO, jogos=[
        dict(id="cien_foguete", titulo="Missão Foguete", mecanica="trilha", tema="foguete",
             descricao="Cada resposta certa leva o foguete mais perto da Lua.",
             niveis=_niveis(("Química", "Átomos, misturas e reações"),
                            ("Física", "Movimento, forças, energia e ondas"),
                            ("Vida e Universo", "Genética, evolução e astronomia")),
             dados=lambda n: ciencias.MC[n]),
        dict(id="cien_tabela", titulo="Memória da Tabela Periódica", mecanica="memoria",
             descricao="Ligue cada símbolo ou fórmula ao seu nome.",
             niveis=_niveis(("Elementos comuns", "H, O, C, N, Fe..."),
                            ("Símbolos difíceis", "Na, K, Au, Ag, Pb..."),
                            ("Fórmulas", "H₂O, CO₂, NaCl, CH₄...")),
             dados=lambda n: ciencias.PARES[n]),
        dict(id="cien_forca", titulo="Palavra Secreta Científica", mecanica="forca",
             descricao="Descubra o termo científico pela dica antes que o pavio acabe!",
             niveis=_niveis(("Química", "Partículas, estados e separação de misturas"),
                            ("Física", "Movimento, energia e ondas"),
                            ("Biologia e Universo", "Genética, evolução e astronomia")),
             dados=lambda n: ciencias.FORCA[n]),
    ]),
]

MECANICAS_COM_DICA = {"campo", "trilha", "forca"}


def todos_jogos():
    for m in MATERIAS:
        for j in m["jogos"]:
            yield m, j


def materia_de(jogo):
    for m, j in todos_jogos():
        if j["id"] == jogo["id"]:
            return m
    raise KeyError(jogo["id"])
