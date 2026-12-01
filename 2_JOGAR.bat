@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PY=
where py >nul 2>nul && set PY=py
if "%PY%"=="" ( where python >nul 2>nul && set PY=python )
if "%PY%"=="" (
  echo [ERRO] Python nao encontrado. Rode primeiro o 1_INSTALAR.bat
  pause
  exit /b 1
)
%PY% main.py
if errorlevel 1 (
  echo.
  echo O jogo fechou com erro. Se aparecer "No module named pygame", rode o 1_INSTALAR.bat
  pause
)
