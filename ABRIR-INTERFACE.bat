@echo off
title Arisfodeles - Character switch
cd /d "%~dp0"
set AIOHTTP_NOSENDFILE=1

rem --- Python ---
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY if exist "C:\IAS LOCAL\Comfyui Portable\ComfyUI_windows_portable\python_embeded\python.exe" set PY="C:\IAS LOCAL\Comfyui Portable\ComfyUI_windows_portable\python_embeded\python.exe"
if not defined PY (
  echo [ERRO] Python nao encontrado. Instale de https://www.python.org/downloads/ marcando "Add python.exe to PATH".
  pause
  exit /b 1
)

rem --- ComfyUI (porta 8188), se ainda nao estiver no ar ---
curl -s -o nul http://127.0.0.1:8188/ 2>nul
if errorlevel 1 (
  echo Iniciando ComfyUI...
  if exist "%USERPROFILE%\ComfyUI\venv\Scripts\python.exe" (
    start "ComfyUI" /min cmd /c "cd /d "%USERPROFILE%\ComfyUI" && venv\Scripts\python.exe main.py --port 8188"
  ) else if exist "%USERPROFILE%\ComfyUI\main.py" (
    start "ComfyUI" /min cmd /c "cd /d "%USERPROFILE%\ComfyUI" && %PY% main.py --port 8188"
  ) else if exist "C:\IAS LOCAL\Comfyui Portable\ComfyUI_windows_portable\run_nvidia_gpu.bat" (
    start "ComfyUI" /min cmd /c "cd /d "C:\IAS LOCAL\Comfyui Portable\ComfyUI_windows_portable" && run_nvidia_gpu.bat"
  ) else (
    echo [AVISO] ComfyUI nao encontrado. Abra a interface e use a aba Requisitos para instalar tudo.
  )
)

rem --- Interface (porta 3010) ---
echo Arisfodeles - Character switch em http://127.0.0.1:3010
echo Deixe esta janela aberta enquanto usa. Para encerrar: Ctrl+C ou feche a janela.
start "" http://127.0.0.1:3010
%PY% servidor.py
pause
