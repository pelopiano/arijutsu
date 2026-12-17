@echo off
title Arisfodeles - Character switch
cd /d "%~dp0"
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY if exist "C:\IAS LOCAL\Comfyui Portable\ComfyUI_windows_portable\python_embeded\python.exe" set PY="C:\IAS LOCAL\Comfyui Portable\ComfyUI_windows_portable\python_embeded\python.exe"
if not defined PY (
  echo [ERRO] Python nao encontrado. Instale de https://www.python.org/downloads/ marcando "Add python.exe to PATH".
  pause
  exit /b 1
)
echo Arisfodeles - Character switch em http://127.0.0.1:3010
echo Lembre de abrir o ComfyUI antes de gerar (porta 8188).
echo Deixe esta janela aberta enquanto usa. Para encerrar: Ctrl+C ou feche a janela.
start "" http://127.0.0.1:3010
%PY% servidor.py
pause
