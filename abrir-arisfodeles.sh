#!/bin/bash
# Abre o @arisfodeles: sobe o ComfyUI (8188) e a interface (3010), abre o navegador.
# Ctrl+C encerra os dois.
set -u

PASTA="$(cd "$(dirname "$0")" && pwd)"
COMFY="$HOME/ComfyUI"
PORTA_INTERFACE=3010
PORTA_COMFY=8188

if [ ! -d "$COMFY" ]; then
  echo "ComfyUI nao encontrado em $COMFY"
  echo "Abra a interface e use a aba Requisitos para instalar tudo."
fi

export AIOHTTP_NOSENDFILE=1

PIDS=""
limpar() {
  echo ""
  echo "Encerrando..."
  for p in $PIDS; do kill "$p" 2>/dev/null; done
  wait 2>/dev/null
  exit 0
}
trap limpar INT TERM

# ComfyUI (se existir e ainda nao estiver no ar)
if [ -d "$COMFY" ] && ! curl -s -o /dev/null "http://127.0.0.1:$PORTA_COMFY/"; then
  echo "Iniciando ComfyUI..."
  if [ -x "$COMFY/venv/bin/python" ]; then
    PY="$COMFY/venv/bin/python"
  else
    PY="python3"
  fi
  (cd "$COMFY" && "$PY" main.py --port "$PORTA_COMFY") &
  PIDS="$PIDS $!"
fi

# Interface
echo "Iniciando interface @arisfodeles..."
(cd "$PASTA" && ARISFODELES_PORT="$PORTA_INTERFACE" python3 servidor.py) &
PIDS="$PIDS $!"

# Espera a interface responder e abre o navegador
for i in $(seq 1 60); do
  if curl -s -o /dev/null "http://127.0.0.1:$PORTA_INTERFACE/"; then
    break
  fi
  sleep 1
done

xdg-open "http://127.0.0.1:$PORTA_INTERFACE/" >/dev/null 2>&1 &
echo "@arisfodeles no ar: http://127.0.0.1:$PORTA_INTERFACE/  (Ctrl+C encerra)"

wait
