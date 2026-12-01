@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Arena do Saber - Gerar executavel
set PY=
where py >nul 2>nul && set PY=py
if "%PY%"=="" ( where python >nul 2>nul && set PY=python )
if "%PY%"=="" (
  echo [ERRO] Python nao encontrado. Rode primeiro o 1_INSTALAR.bat
  pause
  exit /b 1
)
echo Instalando o PyInstaller...
%PY% -m pip install pyinstaller
echo.
echo Gerando o executavel (leva de 1 a 3 minutos)...
%PY% -m PyInstaller --noconfirm --onefile --windowed --name ArenaDoSaber main.py
if errorlevel 1 (
  echo [ERRO] Falha ao gerar o executavel.
  pause
  exit /b 1
)
if not exist "PARA_A_ESCOLA" mkdir "PARA_A_ESCOLA"
copy /Y "dist\ArenaDoSaber.exe" "PARA_A_ESCOLA\ArenaDoSaber.exe" >nul
echo.
echo ==============================================
echo  PRONTO! O arquivo ArenaDoSaber.exe esta na
echo  pasta PARA_A_ESCOLA. Copie-o para um pendrive.
echo ==============================================
explorer "PARA_A_ESCOLA"
pause
