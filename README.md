# Arena do Saber

Jogo educativo para **revisar o conteúdo do 9º ano do ensino fundamental**. São 15 jogos em 5 matérias. Toda vez que o aluno erra, o jogo mostra a explicação da resposta certa. Os acertos viram pontos, medalhas e posição no ranking da turma.

O jogo funciona **sem internet** e roda em computadores com **Windows** ou **Linux**, inclusive projetado em telas interativas.

---

## O jogo

### Matérias e jogos

| Matéria | Jogos |
|---|---|
| Matemática | Campo Minado das Equações · Cálculo Relâmpago · Memória Numérica |
| Português | Escalada das Palavras · Palavra Secreta · Certo ou Errado? |
| História | Máquina do Tempo · Detetive da História · Memória Histórica |
| Geografia | Volta ao Mundo · Memória das Capitais · Geo Relâmpago |
| Ciências | Missão Foguete · Memória da Tabela Periódica · Palavra Secreta Científica |

### Tipos de jogo

| Tipo | Como se joga | Onde aparece |
|---|---|---|
| Campo minado | Escolha um quadrado vizinho e resolva a equação para desarmar a bomba e avançar | Campo Minado das Equações |
| Trilha | Responda perguntas de múltipla escolha para avançar no percurso | Escalada das Palavras, Detetive da História, Volta ao Mundo, Missão Foguete |
| Relâmpago | Responda VERDADEIRO ou FALSO e atinja a meta de acertos antes de o tempo acabar | Cálculo Relâmpago, Certo ou Errado?, Geo Relâmpago |
| Memória | Vire duas cartas por vez e encontre os pares (as cartas azuis combinam com as laranjas) | Memória Numérica, Memória Histórica, Memória das Capitais, Memória da Tabela Periódica |
| Palavra secreta | Leia a dica e descubra a palavra letra por letra antes de o pavio queimar | Palavra Secreta, Palavra Secreta Científica |
| Linha do tempo | Coloque os fatos em ordem, do mais antigo ao mais recente | Máquina do Tempo |

### Como jogar

1. Abra o jogo e clique em **Jogar**. O botão **Como jogar** explica as regras dentro do próprio jogo.
2. Digite o seu nome. Use sempre o mesmo nome: é com ele que o progresso fica salvo.
3. Escolha a **matéria**, depois o **jogo** e o **nível**. Cada nível concluído libera o próximo.
4. Responda as perguntas. Ao errar, leia a explicação que aparece na tela.
5. No fim do nível, veja as estrelas e os pontos que você ganhou.

**Controles:** mouse para jogar · teclas **1 a 4** respondem · **Enter** continua · **Esc** volta · **F11** deixa em tela cheia.

### Pontos e recompensas

- **Vidas:** 3 por nível. Cada erro custa uma vida e mostra a explicação.
- **Combo:** 3 acertos seguidos dão pontos em dobro.
- **Escudo:** 5 acertos seguidos dão um escudo, que protege do próximo erro.
- **Dicas:** eliminar 2 alternativas erradas ou revelar uma letra, ao custo de 5 pontos.
- **Estrelas:** de 1 a 3 por nível, conforme o desempenho.
- **XP e patentes:** os pontos acumulados sobem o jogador de patente, de Novato a Gênio (8 patentes).
- **Medalhas:** 12 conquistas, como acertar 5 seguidas ou terminar um nível com 3 estrelas.
- **Ranking:** mostra a classificação de todos que jogaram naquele computador.

### De onde vêm as perguntas

- **Matemática:** o jogo cria as contas sozinho a cada partida e calcula a resposta, então ela nunca sai errada. As alternativas erradas imitam erros comuns, como trocar o sinal ou esquecer de dividir.
- **Português, História, Geografia e Ciências:** bancos de perguntas que ficam na pasta `conteudo/`, cada uma com a resposta certa, as erradas e a explicação. O jogo sorteia as perguntas sem repetir até o banco acabar e embaralha as alternativas.

O progresso fica salvo no arquivo `progresso.json`, criado na pasta do jogo. Nenhum dado é enviado pela internet.

---

## Como rodar no Windows

### Passo 1: instalar o Python (só uma vez)

1. Acesse [python.org/downloads](https://www.python.org/downloads/) e clique em **Download Python**.
2. Abra o instalador baixado.
3. Na primeira tela, **marque a caixa "Add python.exe to PATH"**. Sem isso, o jogo não encontra o Python.
4. Clique em **Install Now** e espere terminar.

### Passo 2: baixar o jogo

1. Nesta página do GitHub, clique no botão verde **Code** e depois em **Download ZIP**.
2. Na pasta Downloads, clique com o botão direito no arquivo baixado e escolha **Extrair tudo**.

### Passo 3: instalar o que o jogo precisa (só uma vez)

1. Abra a pasta extraída.
2. Dê dois cliques em **`1_INSTALAR.bat`**. É preciso estar conectado à internet.
3. Espere aparecer "Tudo pronto!" e pressione qualquer tecla.

Se aparecer "O Windows protegeu o computador", clique em **Mais informações** e depois em **Executar assim mesmo**.

### Passo 4: jogar

Dê dois cliques em **`2_JOGAR.bat`**.

### Opcional: criar um .exe para levar a outros computadores

Com o .exe, o jogo roda em computadores que não têm Python instalado.

1. Dê dois cliques em **`3_GERAR_EXE.bat`** e espere de 1 a 3 minutos.
2. A pasta **`PARA_A_ESCOLA`** abre sozinha com o arquivo **`ArenaDoSaber.exe`**.
3. Copie o `ArenaDoSaber.exe` para um pendrive.
4. Em cada computador, cole o arquivo na Área de Trabalho ou em Documentos e dê dois cliques.

Se o antivírus bloquear o .exe, é um falso alarme comum em programas desse tipo: libere o arquivo no antivírus.

### Pelo terminal (alternativa)

Na pasta do jogo, abra o terminal (cmd ou PowerShell) e rode:

```
py -m pip install -r requirements.txt
py main.py
```

---

## Como rodar no Linux (Linux Mint / Ubuntu)

### Passo 1: baixar o jogo

1. Nesta página do GitHub, clique no botão verde **Code** e depois em **Download ZIP**.
2. Na pasta Downloads, clique com o botão direito no arquivo e escolha **Extrair aqui**.

### Passo 2: abrir o terminal na pasta do jogo

1. Pressione **Ctrl + Alt + T** para abrir o terminal.
2. Digite `cd ` (com um espaço no final), arraste a pasta do jogo para dentro do terminal e pressione **Enter**.

### Passo 3: instalar (só uma vez)

Digite o comando abaixo e pressione **Enter**:

```bash
bash INSTALAR_LINUX.sh
```

- Se pedir a senha, digite a senha do computador e pressione Enter. Ela não aparece na tela enquanto você digita; isso é normal.
- É preciso estar conectado à internet.
- No fim, o instalador cria um atalho **Arena do Saber** na área de trabalho e no menu do sistema.

### Passo 4: jogar

Dê dois cliques no atalho **Arena do Saber** na área de trabalho, ou procure "Arena do Saber" no menu.

Se o atalho não abrir, rode no terminal, dentro da pasta do jogo:

```bash
bash JOGAR_LINUX.sh
```

### Pelo terminal (alternativa)

```bash
python3 -m pip install --user -r requirements.txt
python3 main.py
```

---

## Problemas comuns

| Problema | Solução |
|---|---|
| Windows: "Python não foi encontrado" | Reinstale o Python marcando **"Add python.exe to PATH"** e rode o `1_INSTALAR.bat` de novo |
| Windows: "No module named pygame" | Rode o `1_INSTALAR.bat` |
| Linux: "pygame não está instalado" | Rode `bash INSTALAR_LINUX.sh` |
| Linux: "Permissão negada" ao abrir o script | Use `bash` antes do nome do arquivo, como nos comandos acima |
| O progresso não é salvo | Coloque o jogo numa pasta onde o usuário possa gravar arquivos, como Área de Trabalho ou Documentos |

---

## Requisitos

- Python 3.10 ou mais recente
- [pygame-ce](https://pyga.me/), instalado pelos scripts acima
- Internet apenas na instalação
