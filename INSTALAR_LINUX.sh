#!/bin/bash
# Arena do Saber — instalação no Linux Mint / Ubuntu (uma vez por computador)
# Precisa de internet e da senha de administrador do computador.

cd "$(dirname "$(readlink -f "$0")")" || exit 1
PASTA="$(pwd)"

echo "=============================================="
echo "  Arena do Saber — instalação no Linux"
echo "=============================================="
echo

tem_pygame() { python3 -c "import pygame" >/dev/null 2>&1; }

# 1. Python 3 (o Linux Mint já vem com ele)
if ! command -v python3 >/dev/null 2>&1; then
    echo "Instalando o Python 3..."
    sudo apt update && sudo apt install -y python3
fi

# 2. Pygame
if tem_pygame; then
    echo "O pygame já está instalado."
else
    echo "Instalando o pygame pelo gerenciador do sistema (pode pedir a senha)..."
    sudo apt update && sudo apt install -y python3-pygame
    if ! tem_pygame; then
        echo "Tentando pelo pip..."
        sudo apt install -y python3-pip
        python3 -m pip install --user pygame-ce \
            || python3 -m pip install --user --break-system-packages pygame-ce
    fi
fi

if ! tem_pygame; then
    echo
    echo "ERRO: não foi possível instalar o pygame."
    echo "Verifique a internet e a senha de administrador e rode este arquivo de novo."
    read -r -p "Pressione Enter para fechar..."
    exit 1
fi

chmod +x "$PASTA/JOGAR_LINUX.sh" "$PASTA/INSTALAR_LINUX.sh"

# 3. Atalho na área de trabalho e no menu
ATALHO="[Desktop Entry]
Type=Application
Name=Arena do Saber
Comment=Jogos educativos para o 9º ano
Exec=bash \"$PASTA/JOGAR_LINUX.sh\"
Path=$PASTA
Icon=applications-games
Terminal=false
Categories=Game;Education;"

AREA="$(xdg-user-dir DESKTOP 2>/dev/null)"
[ -d "$AREA" ] || AREA="$HOME/Desktop"
[ -d "$AREA" ] || AREA="$HOME/Área de Trabalho"
if [ -d "$AREA" ]; then
    echo "$ATALHO" > "$AREA/ArenaDoSaber.desktop"
    chmod +x "$AREA/ArenaDoSaber.desktop"
    gio set "$AREA/ArenaDoSaber.desktop" metadata::trusted true >/dev/null 2>&1
fi
mkdir -p "$HOME/.local/share/applications"
echo "$ATALHO" > "$HOME/.local/share/applications/ArenaDoSaber.desktop"

echo
echo "Pronto! Para jogar, dê dois cliques em \"Arena do Saber\" na área de trabalho"
echo "ou procure \"Arena do Saber\" no menu do sistema."
read -r -p "Pressione Enter para abrir o jogo agora..."
bash "$PASTA/JOGAR_LINUX.sh" &
sleep 1
