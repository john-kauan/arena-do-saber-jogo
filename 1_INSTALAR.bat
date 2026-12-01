@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Arena do Saber - Instalacao
echo ==============================================
echo   ARENA DO SABER - Instalando o Pygame
echo ==============================================
echo.
set PY=
where py >nul 2>nul && set PY=py
if "%PY%"=="" ( where python >nul 2>nul && set PY=python )
if "%PY%"=="" (
  echo [ERRO] O Python nao foi encontrado neste computador.
  echo Instale pelo site python.org e MARQUE a opcao "Add python.exe to PATH".
  echo Depois, rode este arquivo de novo.
  pause
  exit /b 1
)
echo Python encontrado:
%PY% --version
echo.
%PY% -m pip install --upgrade pip
%PY% -m pip install pygame-ce
if errorlevel 1 (
  echo.
  echo [ERRO] Nao foi possivel instalar o pygame-ce. Verifique a internet.
  echo Se o erro continuar, instale o Python 3.13 pelo python.org.
  pause
  exit /b 1
)
echo.
echo Tudo pronto! Agora de dois cliques em 2_JOGAR.bat
pause
