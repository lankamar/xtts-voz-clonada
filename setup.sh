#!/bin/bash
# setup.sh — Instalación de LANKAMAR TTS (XTTS v2) en Linux, Mac o WSL.
# Requisito: Python 3.11. Uso: ./setup.sh        (CPU)
#                              ./setup.sh cuda   (GPU NVIDIA con CUDA 11.8)
set -e
PY=python3.11
command -v $PY >/dev/null || { echo "ERROR: falta Python 3.11 (sudo apt install python3.11 python3.11-venv)"; exit 1; }

echo "[1/3] Creando entorno virtual venv/..."
$PY -m venv venv
source venv/bin/activate
pip install --upgrade pip --quiet

echo "[2/3] Instalando PyTorch 2.5.1 (la versión que exige coqui-tts 0.25.3)..."
if [ "$1" = "cuda" ]; then IDX=https://download.pytorch.org/whl/cu118; else IDX=https://download.pytorch.org/whl/cpu; fi
pip install torch==2.5.1 torchaudio==2.5.1 --index-url "$IDX" --quiet

echo "[3/3] Instalando el resto de las dependencias..."
pip install -r requirements.txt --quiet
mkdir -p server/speakers

echo
echo "Listo. Próximos pasos:"
echo "  1. Copiá tus muestras de voz a server/speakers/ (muestra_01.wav ... muestra_04.wav, o muestra.wav)."
echo "     Usá solo tu propia voz o la de alguien que te haya dado permiso."
echo "  2. ./start_server.sh  y abrí http://127.0.0.1:5001"
echo "  La primera vez se descarga el modelo XTTS v2 (~2 GB)."
