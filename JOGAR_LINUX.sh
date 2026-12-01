#!/bin/bash
# Arena do Saber — abre o jogo no Linux
cd "$(dirname "$(readlink -f "$0")")" || exit 1

if ! python3 -c "import pygame" >/dev/null 2>&1; then
    MSG="O pygame não está instalado neste computador. Rode primeiro o arquivo INSTALAR_LINUX.sh."
    if command -v zenity >/dev/null 2>&1; then
        zenity --error --title="Arena do Saber" --text="$MSG" 2>/dev/null
    else
        echo "$MSG"; read -r -p "Pressione Enter..."
    fi
    exit 1
fi

exec python3 main.py
