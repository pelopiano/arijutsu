@echo off
chcp 65001 >nul
title @arisfodeles - interface local do SCAIL-2
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo.
  echo [ERRO] Python nao foi encontrado neste computador.
  echo Instale o Python em https://www.python.org/downloads/
  echo marcando a opcao "Add python.exe to PATH", depois abra este arquivo de novo.
  echo.
  pause
  exit /b 1
)

echo Iniciando o @arisfodeles em http://127.0.0.1:3010
echo Lembre de abrir o ComfyUI antes de gerar (porta 8188).
echo Deixe esta janela aberta enquanto usa. Para encerrar: Ctrl+C ou feche a janela.
echo.

start "" http://127.0.0.1:3010
python servidor.py

echo.
echo O @arisfodeles foi encerrado.
pause
